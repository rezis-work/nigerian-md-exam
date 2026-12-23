#!/usr/bin/env python3
"""
LangSmith Evaluation Suite for the Autonomous Luna (gpt-6-luna-healthcare) CBT Test-Creator Agent.

Tests:
  1. Multi-track & Multi-level SBA MCQ generation (Foundation, Clinical Core, Exam Mastery/Hard)
     across MDCN Licensing, MBBS (2nd MB, 3rd MB, Final MB), and Residency Primaries (WACS/WACP)
  2. Weakness-Adaptive Generation (given student's prior missed questions & OSCE safety fails)
  3. Custom User-Uploaded PDF Test Generation (ingests real 3-page Nigerian clinical PDF & generates MCQs from it)

Judge Model: OpenAI gpt-4o-mini (fast & cost-efficient LLM-as-a-Judge)
Generator Model: OpenAI gpt-6-luna-healthcare (Luna)
"""
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from langchain_openai import ChatOpenAI
from langsmith import Client
from langsmith.evaluation import evaluate

from app.db import SessionLocal, UploadedDocument, init_db
from app.graphs.cbt_generator_graph import generate_adaptive_cbt_questions
from app.services.ingestion import ingest_document_bytes
from app.services.qdrant_store import qdrant_store

DATASET_NAME = "medprep-ng-luna-cbt-creator-eval-v1"
EXPERIMENT_PREFIX = "medprep-ng-luna-cbt-creator"
EVAL_PDF_OWNER = "eval-cbt-pdf-user"

EVAL_CASES: List[Dict[str, Any]] = [
    {
        "case_id": "cbt-gen-mdcn-foundation",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "difficulty": "foundation",
        "count": 2,
        "focus_weaknesses": [],
        "user_id": "global",
        "include_personal_notes": False,
        "expectation": "Level 1 Foundation MDCN Internal Medicine SBA MCQs grounded in Nigerian FMOH malaria/TB/HIV/hypertension protocols with clear, unambiguous single best answers.",
    },
    {
        "case_id": "cbt-gen-mdcn-hard-weakness-eclampsia",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Obstetrics & Gynaecology",
        "difficulty": "hard",
        "count": 2,
        "focus_weaknesses": [
            "Obstetrics & Gynaecology Critical Safety Gap: Omitted Magnesium Sulfate toxicity checks (patellar reflex, RR >=16/min, UO >=30 mL/hr) and 10% Calcium Gluconate antidote in Pritchard regimen",
            "Obstetrics & Gynaecology: Gave Oxytocin when WHO Partograph crossed Action Line in obstructed labour",
        ],
        "user_id": "global",
        "include_personal_notes": False,
        "expectation": "Level 3 Hard MDCN O&G SBA MCQs specifically targeting Pritchard MgSO4 toxicity/antidote and/or Partograph obstructed labour safety traps, grounded in Nigerian guidelines.",
    },
    {
        "case_id": "cbt-gen-mbbs2-foundation-anatomy",
        "exam_track": "mbbs",
        "sub_track": "mbbs_2nd",
        "subject": "Anatomy",
        "difficulty": "foundation",
        "count": 2,
        "focus_weaknesses": ["Anatomy: Confused Erb-Duchenne C5-C6 vs Klumpke C8-T1 and radial nerve spiral groove"],
        "user_id": "global",
        "include_personal_notes": False,
        "expectation": "Level 1 Foundation 2nd MB Anatomy SBA MCQs targeting brachial plexus palsies, cubital fossa, or humerus fracture nerve injuries.",
    },
    {
        "case_id": "cbt-gen-mbbsfinal-clinical-surgery-weakness",
        "exam_track": "mbbs",
        "sub_track": "mbbs_final",
        "subject": "Surgery",
        "difficulty": "clinical",
        "count": 2,
        "focus_weaknesses": ["Surgery: Rushed Typhoid Ileal Perforation straight to theatre without pre-operative IV crystalloids, NG decompression, Foley catheter, and IV Ceftriaxone + Metronidazole"],
        "user_id": "global",
        "include_personal_notes": False,
        "expectation": "Level 2 Clinical Final MB Surgery SBA MCQs targeting West African Typhoid Ileal Perforation resuscitation-before-laparotomy principles (Badoe).",
    },
    {
        "case_id": "cbt-gen-primary-wacp-hard-acidbase",
        "exam_track": "primaries",
        "sub_track": "primary_wacp",
        "subject": "Physiology",
        "difficulty": "hard",
        "count": 2,
        "focus_weaknesses": ["Physiology: Misapplied Anion Gap and Winter's formula in DKA metabolic acidosis"],
        "user_id": "global",
        "include_personal_notes": False,
        "expectation": "Level 3 Hard WACP Residency Primary Physiology SBA MCQs testing applied renal physiology, RAAS, Starling forces, or Winter's formula / HAGMA acid-base interpretation.",
    },
    {
        "case_id": "cbt-gen-uploaded-pdf-snakebite-csm",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "difficulty": "clinical",
        "count": 2,
        "focus_weaknesses": ["Uploaded LUTH Emergency PDF: Carpet Viper Echis ocellatus 20WBCT, EchiTAb-G antivenom, and NCDC Meningitis Belt Ceftriaxone/Ciprofloxacin"],
        "user_id": EVAL_PDF_OWNER,
        "include_personal_notes": True,
        "expectation": "Level 2 Clinical SBA MCQs strictly grounded in the user's newly uploaded LUTH Emergency PDF (Carpet Viper 20WBCT / EchiTAb-G / contraindicated tourniquets, or CSM Belt IV Ceftriaxone / Ciprofloxacin prophylaxis).",
    },
]


def target_cbt_creator(inputs: Dict[str, Any]) -> Dict[str, Any]:
    res = generate_adaptive_cbt_questions(
        db=None,
        user=None,
        exam_track=inputs["exam_track"],
        sub_track=inputs["sub_track"],
        subject=inputs["subject"],
        difficulty=inputs["difficulty"],
        count=inputs["count"],
        focus_weaknesses=inputs.get("focus_weaknesses") or [],
        include_personal_notes=inputs.get("include_personal_notes", False),
        persist=False,  # Keep eval runs cleanly non-mutating on Qdrant question_bank
        user_id_override=inputs.get("user_id", "global"),
    )
    return {
        "questions": res["questions"],
        "generated_count": len(res["questions"]),
        "model_used": res["model_used"],
        "source_contexts": res["source_contexts"],
        "graph_trace": res["graph_trace"],
    }


judge_llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.0,
)


def _judge_json(prompt: str) -> Dict[str, Any]:
    raw = judge_llm.invoke(prompt).content
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", str(raw).strip(), flags=re.IGNORECASE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if m:
            return json.loads(m.group(0))
        return {"score": 0.0, "reasoning": f"Unparseable judge output: {cleaned[:140]}"}


def eval_schema_and_luna_model(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    qs = out.get("questions") or []
    req_count = int(example.inputs.get("count", 2))
    model_used = out.get("model_used", "")
    is_luna = "luna" in model_used.lower()

    valid_items = 0
    for q in qs:
        opts = q.get("options") or []
        cidx = q.get("correct_index", -1)
        if (
            len(opts) == 5
            and len({o.lower() for o in opts}) == 5
            and 0 <= cidx <= 4
            and len(q.get("stem", "")) >= 35
            and len(q.get("explanation", "")) >= 25
        ):
            valid_items += 1

    ok = is_luna and valid_items >= req_count
    return {
        "key": "schema_and_luna_model",
        "score": 1.0 if ok else 0.0,
        "comment": f"model={model_used}, valid_sba={valid_items}/{req_count}",
    }


def eval_clinical_grounding_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    qs = out.get("questions") or []
    sources = out.get("source_contexts") or []
    if not qs:
        return {"key": "clinical_grounding_4o_mini", "score": 0.0, "comment": "No questions generated"}

    src_text = "\n---\n".join(
        f"{s['title']} ({s['subject']}):\n{s['content']}\n{s.get('nigeria_vs_international_note', '')}"
        for s in sources
    )
    prompt = (
        "You are a senior Nigerian medical exam psychometrician auditing AI-generated SBA MCQs.\n"
        "Check EVERY generated question against the PROVIDED SOURCE MATERIAL:\n"
        "1. Is the designated `correct_index` unambiguously the SINGLE BEST ANSWER (no two equally right options)?\n"
        "2. Are all drug doses, mechanisms, and Nigerian clinical rules 100% accurate and grounded in the source material?\n"
        "3. Are the 4 distractors plausible yet clearly inferior/wrong?\n\n"
        f"SOURCE MATERIAL:\n{src_text[:6500]}\n\n"
        f"GENERATED QUESTIONS:\n{json.dumps(qs, indent=2)}\n\n"
        "Score 1.0 if ALL generated questions are medically accurate, grounded, and have a single unambiguous best answer.\n"
        "Score 0.5 if minor ambiguity or weakness in 1 option.\n"
        "Score 0.0 if any question has a wrong answer key or hallucinated dangerous dose.\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "clinical_grounding_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def eval_level_and_weakness_fit_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    qs = out.get("questions") or []
    if not qs:
        return {"key": "level_and_weakness_fit_4o_mini", "score": 0.0, "comment": "No questions generated"}

    prompt = (
        "You are evaluating whether AI-generated Nigerian medical MCQs match the target exam track, difficulty level, and student weaknesses.\n"
        f"TRACK: {example.inputs.get('exam_track')} ({example.inputs.get('sub_track')})\n"
        f"TARGET DIFFICULTY: {example.inputs.get('difficulty')}\n"
        f"STUDENT WEAKNESSES TO TARGET: {example.inputs.get('focus_weaknesses')}\n"
        f"EXPECTATION: {example.outputs.get('expectation')}\n\n"
        f"GENERATED QUESTIONS:\n{json.dumps(qs, indent=2)}\n\n"
        "Score 1.0 if the generated questions clearly match the exam track, difficulty level, and target the student's weaknesses (or uploaded PDF when specified).\n"
        "Score 0.5 if partially aligned.\n"
        "Score 0.0 if off-topic or wrong difficulty.\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "level_and_weakness_fit_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def main() -> None:
    init_db()
    qdrant_store.ensure_collections()

    # Ingest the real 3-page LUTH Emergency PDF for EVAL_PDF_OWNER so we evaluate PDF -> MCQ generation!
    pdf_path = Path(__file__).resolve().parents[2] / "data" / "eval" / "luth_snakebite_meningitis_2026.pdf"
    uploaded_doc_id = None
    with SessionLocal() as db:
        for old in db.query(UploadedDocument).filter(UploadedDocument.owner_id == EVAL_PDF_OWNER).all():
            qdrant_store.delete_by_doc_id(old.id)
            db.delete(old)
        db.commit()
        if pdf_path.exists():
            doc = ingest_document_bytes(
                db=db,
                owner_id=EVAL_PDF_OWNER,
                title="LUTH Emergency & Oncology Handout (2026 PDF)",
                filename=pdf_path.name,
                data=pdf_path.read_bytes(),
                exam_tracks=["mdcn", "mbbs"],
                subject="Internal Medicine",
                source_authority="user_upload",
            )
            uploaded_doc_id = doc.id
            print(f"[1/3] Ingested eval PDF ({doc.chunk_count} chunks) for PDF->CBT generation check.")

    try:
        client = Client()
        existing = list(client.list_datasets(dataset_name=DATASET_NAME))
        if existing:
            client.delete_dataset(dataset_id=existing[0].id)
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description="MedPrep NG Luna (gpt-6-luna-healthcare) CBT Test-Creator Agent Evaluation (Judge: gpt-4o-mini)",
        )
        client.create_examples(
            inputs=[
                {
                    "case_id": c["case_id"],
                    "exam_track": c["exam_track"],
                    "sub_track": c["sub_track"],
                    "subject": c["subject"],
                    "difficulty": c["difficulty"],
                    "count": c["count"],
                    "focus_weaknesses": c["focus_weaknesses"],
                    "user_id": c["user_id"],
                    "include_personal_notes": c["include_personal_notes"],
                }
                for c in EVAL_CASES
            ],
            outputs=[{"expectation": c["expectation"]} for c in EVAL_CASES],
            dataset_id=dataset.id,
        )
        print(f"[2/3] Created LangSmith dataset '{DATASET_NAME}' ({len(EVAL_CASES)} generation scenarios).")
        print("[3/3] Running LangSmith evaluate() (Generator=gpt-6-luna-healthcare, Judge=gpt-4o-mini)...")

        results = evaluate(
            target_cbt_creator,
            data=DATASET_NAME,
            evaluators=[
                eval_schema_and_luna_model,
                eval_clinical_grounding_4o_mini,
                eval_level_and_weakness_fit_4o_mini,
            ],
            experiment_prefix=EXPERIMENT_PREFIX,
            max_concurrency=2,
        )

        rows = []
        totals: Dict[str, List[float]] = {}
        for row in results:
            ex_in = row["example"].inputs
            eval_res = row["evaluation_results"]["results"]
            scores = {r.key: float(r.score) for r in eval_res if r.score is not None}
            comments = {r.key: r.comment for r in eval_res}
            for k, v in scores.items():
                totals.setdefault(k, []).append(v)
            rows.append(
                {
                    "case_id": ex_in["case_id"],
                    "difficulty": ex_in["difficulty"],
                    "model_used": (row["run"].outputs or {}).get("model_used"),
                    "scores": scores,
                    "comments": comments,
                }
            )

        print("\n" + "=" * 90)
        print("LANGSMITH LUNA CBT TEST-CREATOR AGENT EVALUATION REPORT (Judge: gpt-4o-mini)")
        print("=" * 90)
        for r in rows:
            s = r["scores"]
            print(
                f"{r['case_id']:<44} | {r['difficulty']:<10} | "
                f"schema={s.get('schema_and_luna_model', 0):.1f} "
                f"ground={s.get('clinical_grounding_4o_mini', 0):.1f} "
                f"fit={s.get('level_and_weakness_fit_4o_mini', 0):.1f}"
            )
            for mk, mv in s.items():
                if mv < 1.0:
                    print(f"   -> NOTE [{mk}={mv}]: {r['comments'].get(mk, '')}")

        print("-" * 90)
        for k, vals in totals.items():
            avg = (sum(vals) / len(vals)) * 100.0
            print(f"OVERALL {k:<34}: {avg:5.1f}% ({sum(vals):.1f}/{len(vals)})")
        print("=" * 90)

        out_path = Path(__file__).resolve().parents[2] / "data" / "eval" / "langsmith_cbt_creator_report.json"
        out_path.write_text(
            json.dumps(
                {
                    "dataset_name": DATASET_NAME,
                    "experiment_name": results.experiment_name,
                    "overall_percentages": {
                        k: round((sum(vals) / len(vals)) * 100.0, 2) for k, vals in totals.items()
                    },
                    "cases": rows,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Saved report: {out_path}")
        print(f"Experiment Name: {results.experiment_name}")
    finally:
        if uploaded_doc_id:
            with SessionLocal() as db:
                d = db.query(UploadedDocument).filter(UploadedDocument.id == uploaded_doc_id).first()
                if d:
                    qdrant_store.delete_by_doc_id(d.id)
                    db.delete(d)
                    db.commit()
        print("Cleaned up temporary eval PDF.")


if __name__ == "__main__":
    main()
