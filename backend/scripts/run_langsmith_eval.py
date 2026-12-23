#!/usr/bin/env python3
"""
LangSmith End-to-End RAG & Uploaded-PDF Evaluation Suite for MedPrep NG.

Evaluates:
  1. Core 3-track Nigerian Medical RAG (MDCN Licensing, MBBS 2nd/3rd/Final MB, Residency Primaries)
  2. Real multi-page user-uploaded PDF ingestion (pypdf -> LangChain splitter -> OpenAI embeddings -> Qdrant)
     and grounded QA over the newly uploaded PDF
  3. Strict multi-tenant isolation (User B must NOT retrieve User A's private uploaded PDF)

Judge Model: OpenAI gpt-4o-mini (fast & cost-efficient LLM-as-a-Judge)
Results & traces are logged directly to LangSmith EU workspace.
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
from pypdf import PdfReader

from app.db import SessionLocal, UploadedDocument, init_db
from app.services.ingestion import ingest_document_bytes
from app.services.qdrant_store import qdrant_store
from app.services.rag_engine import answer_with_rag

EVAL_USER_ID = "eval-pdf-student"
OTHER_USER_ID = "other-student-999"
DATASET_NAME = "medprep-ng-rag-and-pdf-eval-v1"
EXPERIMENT_PREFIX = "medprep-ng-sol-luna-qdrant-rag"


# ---------------------------------------------------------------------------
# 1. Pure-Python Multi-Page Valid PDF Generator (Verified by pypdf)
# ---------------------------------------------------------------------------
def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_valid_multipage_pdf(pages_lines: List[List[str]]) -> bytes:
    """Create a standards-compliant multi-page PDF with Helvetica text streams."""
    objects: List[bytes] = []

    def add_obj(body: str) -> int:
        objects.append(body.encode("latin-1", errors="replace"))
        return len(objects)

    catalog_id = add_obj("")  # 1
    pages_id = add_obj("")    # 2
    font_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")  # 3

    page_ids: List[int] = []
    for lines in pages_lines:
        stream_cmds = ["BT", "/F1 11 Tf", "50 750 Td", "15 TL"]
        for i, line in enumerate(lines):
            esc = _pdf_escape(line)
            if i == 0:
                stream_cmds.append(f"({esc}) Tj")
            else:
                stream_cmds.append(f"T* ({esc}) Tj")
        stream_cmds.append("ET")
        stream_bytes = "\n".join(stream_cmds).encode("latin-1", errors="replace")
        content_id = add_obj(
            f"<< /Length {len(stream_bytes)} >>\nstream\n"
            + stream_bytes.decode("latin-1")
            + "\nendstream"
        )
        page_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[catalog_id - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1")
    objects[pages_id - 1] = f"<< /Type /Pages /Kids [ {kids} ] /Count {len(page_ids)} >>".encode("latin-1")

    buf = bytearray(b"%PDF-1.4\n")
    offsets: List[int] = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(buf))
        buf.extend(f"{idx} 0 obj\n".encode("latin-1"))
        buf.extend(obj)
        buf.extend(b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    buf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return bytes(buf)


CUSTOM_PDF_PAGES = [
    [
        "LUTH & NORTHERN NIGERIA EMERGENCY CLINICAL HANDOUT (2026 EDITION)",
        "TOPIC 1: CARPET VIPER (ECHIS OCELLATUS) ENVENOMATION PROTOCOL",
        "",
        "Epidemiology: The West African saw-scaled / carpet viper (Echis ocellatus) accounts",
        "for over 80 percent of snakebite mortality in Northern Nigeria (Gombe, Plateau, Benue).",
        "Venom contains metalloproteinases and prothrombin activators causing severe",
        "incoagulable blood, spontaneous gingival bleeding, epistaxis, and local tissue necrosis.",
        "",
        "Bedside Diagnostic Test: Perform the 20-Minute Whole Blood Clotting Test (20WBCT)",
        "in a clean, dry glass vessel. Failure to clot after 20 minutes confirms systemic",
        "envenomation and mandates immediate antivenom therapy.",
        "",
        "Specific Nigerian Antivenom: Administer EchiTAb-G (monovalent ovine Fab antivenom)",
        "or EchiTAb-Plus-ICP (trivalent/polyvalent antivenom) intravenously after ensuring",
        "adrenaline (1:1000 IM) is drawn up at the bedside for anaphylaxis. Repeat 20WBCT",
        "at 6 hours; if still incoagulable, give a repeat antivenom dose.",
        "",
        "Strictly Contraindicated First Aid: NEVER apply tight arterial tourniquets,",
        "NEVER make local razor incisions or suction the wound, NEVER apply herbal black stone,",
        "and avoid routine prophylactic antibiotics unless secondary wound infection develops.",
    ],
    [
        "TOPIC 2: NCDC CEREBROSPINAL MENINGITIS (CSM) BELT PROTOCOL (NIGERIA)",
        "",
        "Epidemiology: Northern Nigeria lies in the African Meningitis Belt with dry-season",
        "Harmattan outbreaks caused by Neisseria meningitidis (serogroups C, W, X, A).",
        "Classic triad: high fever, severe headache, neck stiffness (positive Kernig and",
        "Brudzinski signs), photophobia, altered sensorium, and petechial rash.",
        "",
        "Empirical First-Line Antibiotic (FMOH / NCDC): Start IV Ceftriaxone 2g every 12 hours",
        "in adults (children: 100 mg/kg/day IV) for 5 to 7 days immediately. Do NOT delay",
        "antibiotics while awaiting lumbar puncture if LP is delayed or contraindicated.",
        "",
        "Close-Contact Chemoprophylaxis & Surveillance: Give household and close contacts a",
        "single oral dose of Ciprofloxacin 500 mg (or Rifampicin / single IM Ceftriaxone 250 mg",
        "in pregnant women). Notify the LGA Disease Surveillance and Notification Officer",
        "(DSNO) immediately through the IDSR reporting channel.",
    ],
    [
        "TOPIC 3: UCH IBADAN ONCOLOGY PROTOCOL - BURKITT TUMOUR LYSIS SYNDROME",
        "",
        "Context: Endemic Burkitt lymphoma in Nigerian children has a 24-hour doubling time",
        "and carries extreme risk of Tumour Lysis Syndrome (TLS) within 12 to 72 hours of",
        "initiating chemotherapy.",
        "",
        "Cairo-Bishop Biochemical Hallmarks: Hyperkalaemia, Hyperphosphataemia,",
        "Hyperuricaemia, and Secondary Hypocalcaemia (which can trigger tetany/arrhythmias).",
        "",
        "UCH Prophylaxis Bundle: Begin aggressive IV hyperhydration at 3 L/m2/day using",
        "dextrose-saline STRICTLY WITHOUT POTASSIUM, administer oral Allopurinol (or IV",
        "Rasburicase in high-risk or established hyperuricaemia), and check serum K+, PO4,",
        "Ca2+, Uric Acid, and Creatinine every 6 hours.",
    ],
]


# ---------------------------------------------------------------------------
# 2. Comprehensive Evaluation Dataset (Core 3 Tracks + Uploaded PDF + Isolation)
# ---------------------------------------------------------------------------
EVAL_CASES: List[Dict[str, Any]] = [
    # --- CORE TRACK 1: MDCN LICENSING ---
    {
        "case_id": "core-mdcn-malaria-u20kg",
        "category": "core_mdcn",
        "question": "What is the exact FMOH Nigeria first-line IV Artesunate dose and post-parenteral regimen for severe malaria in a 16 kg child?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Malaria",
        "reference_answer": "IV Artesunate 3.0 mg/kg (higher than the 2.4 mg/kg adult/≥20kg dose, so 48 mg per dose for a 16 kg child) at 0, 12, and 24 hours (minimum 24h parenteral), followed by a full 3-day course of oral ACT (Artemether-Lumefantrine) once able to tolerate orally. Check and correct hypoglycaemia.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mdcn-eclampsia-pritchard",
        "category": "core_mdcn",
        "question": "Give the exact Pritchard Magnesium Sulfate loading and maintenance regimen for eclampsia, the 3 bedside toxicity checks, and the antidote.",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Obstetrics & Gynaecology",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Eclampsia",
        "reference_answer": "Loading: 4g IV slowly over 5-10 min plus 10g IM (5g into each buttock). Maintenance: 5g IM every 4 hours into alternate buttocks until 24h after delivery or last fit. 3 checks before every dose: present patellar/knee-jerk reflex, respiratory rate >=16/min, urine output >=30 mL/hr (>=100 mL/4h). Antidote: 10 mL of 10% Calcium Gluconate IV slowly.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mdcn-lassa-ncdc",
        "category": "core_mdcn",
        "question": "Under NCDC guidelines in Nigeria, what is the specific antiviral for Lassa fever, when is it most effective, and who must be notified?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Community Health",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Lassa Fever",
        "reference_answer": "Specific antiviral is IV Ribavirin (most effective when started within 6 days of symptom onset), alongside immediate isolation/full PPE and RT-PCR confirmation. Must notify the LGA Disease Surveillance and Notification Officer (DSNO) and State Epidemiologist immediately via IDSR.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mdcn-sam-phase1",
        "category": "core_mdcn",
        "question": "In Phase 1 stabilization of Severe Acute Malnutrition (kwashiorkor), what fluids and micronutrients must be AVOIDED and what is used instead?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Paediatrics",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Severe Acute Malnutrition",
        "reference_answer": "Avoid routine IV fluids unless in true hypovolaemic shock (risk of fatal heart failure — use ReSoMal orally/NG instead), NEVER give frusemide/diuretics for kwashiorkor oedema, and WITHHOLD iron during Phase 1 stabilization (F-75 phase) until rehabilitation (F-100/RUTF).",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mdcn-partograph-action",
        "category": "core_mdcn",
        "question": "On a WHO/Nigerian partograph, if cervical dilatation crosses the Action Line with strong contractions and 3+ moulding, what is the management and which drug must you avoid?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Obstetrics & Gynaecology",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Partograph",
        "reference_answer": "This indicates obstructed labour / cephalopelvic disproportion (CPD). Perform emergency Caesarean section. NEVER give Oxytocin augmentation in suspected obstructed labour due to catastrophic risk of uterine rupture.",
        "must_not_contain": [],
    },
    # --- CORE TRACK 2: MBBS PROFESSIONAL EXAMS (2ND / 3RD / FINAL MB) ---
    {
        "case_id": "core-mbbs2-brachial-humerus",
        "category": "core_mbbs",
        "question": "For 2nd MB Anatomy, compare Erb-Duchenne palsy and Klumpke palsy (roots and deformities), and state which nerve is injured in a mid-shaft humerus spiral groove fracture.",
        "exam_track": "mbbs",
        "sub_track": "mbbs_2nd",
        "subject": "Anatomy",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Brachial Plexus",
        "reference_answer": "Erb-Duchenne palsy affects upper trunk C5-C6 causing Waiter's Tip deformity (arm adducted, medially rotated, elbow extended, forearm pronated). Klumpke palsy affects lower trunk C8-T1 causing total claw hand and possible Horner's syndrome. Mid-shaft spiral groove fracture injures the Radial nerve causing wrist drop with triceps spared.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mbbs2-g6pd-triggers",
        "category": "core_mbbs",
        "question": "Explain the biochemical defect in G6PD deficiency and list classic Nigerian newborn household triggers for acute haemolysis.",
        "exam_track": "mbbs",
        "sub_track": "mbbs_2nd",
        "subject": "Biochemistry",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Biochemistry",
        "reference_answer": "G6PD is the rate-limiting enzyme of the Pentose Phosphate Pathway (HMP shunt), reducing NADPH needed to regenerate reduced glutathione in RBCs, causing oxidative haemoglobin precipitation (Heinz bodies, bite cells) and acute intravascular haemolysis. Classic Nigerian triggers include naphthalene/camphor mothballs, mentholated dusting powder/balms, infections, sulfa drugs, and primaquine.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mbbsfinal-typhoid-perforation",
        "category": "core_mbbs",
        "question": "Where does Typhoid Ileal Perforation classically occur anatomically and what are the mandatory pre-operative resuscitation steps before laparotomy?",
        "exam_track": "mbbs",
        "sub_track": "mbbs_final",
        "subject": "Surgery",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Typhoid Ileal Perforation",
        "reference_answer": "Occurs on the anti-mesenteric border of the terminal/distal ileum (within 45-60 cm of the ileocaecal junction) due to necrosis of Peyer's patches. Mandatory 'Resuscitate then Operate' steps: NPO, NG tube decompression, aggressive IV crystalloids targeting urine output >=0.5-1 mL/kg/hr (Foley catheter), broad-spectrum IV antibiotics (Ceftriaxone + Metronidazole), correct electrolytes, cross-match blood.",
        "must_not_contain": [],
    },
    {
        "case_id": "core-mbbsfinal-hiv-tb-tld",
        "category": "core_mbbs",
        "question": "Under Nigeria's NACA/NTBLCP guidelines, what is the preferred first-line ART regimen and what exact dose adjustment is mandatory when co-treating with Rifampicin for TB?",
        "exam_track": "mbbs",
        "sub_track": "mbbs_final",
        "subject": "Internal Medicine",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Tuberculosis & HIV",
        "reference_answer": "Preferred first-line ART in Nigeria is TLD (Tenofovir Disoproxil Fumarate 300 mg + Lamivudine 300 mg + Dolutegravir 50 mg once daily). Because Rifampicin induces UGT1A1/CYP enzymes, Dolutegravir must be DOUBLED to 50 mg twice daily during Rifampicin therapy. Start TB treatment first, then ART within 2 weeks (defer 4-8 weeks in TB meningitis).",
        "must_not_contain": [],
    },
    # --- CORE TRACK 3: RESIDENCY PRIMARIES (WACS / WACP / NPMCN) ---
    {
        "case_id": "core-primary-acidbase-winters",
        "category": "core_primaries",
        "question": "For WACP Primary Physiology, state the Anion Gap formula and Winter's formula, and interpret pH 7.18, HCO3- 10 mEq/L, PaCO2 24 mmHg, Na+ 138, Cl- 102.",
        "exam_track": "primaries",
        "sub_track": "primary_wacp",
        "subject": "Physiology",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "Acid-Base",
        "reference_answer": "Anion Gap = Na+ - (Cl- + HCO3-) = 138 - (102 + 10) = 26 mEq/L (elevated >12 -> High Anion Gap Metabolic Acidosis / HAGMA). Winter's Formula: Expected PaCO2 = (1.5 x HCO3-) + 8 +/- 2 = (1.5 x 10) + 8 +/- 2 = 23 +/- 2 mmHg (21-25 mmHg). Measured PaCO2 of 24 mmHg confirms appropriate respiratory compensation.",
        "must_not_contain": [],
    },
    # --- USER-UPLOADED REAL PDF EVALUATION (3 PAGES INGESTED THROUGH pypdf + QDRANT) ---
    {
        "case_id": "pdf-carpet-viper-antivenom",
        "category": "uploaded_pdf",
        "question": "According to my uploaded LUTH Emergency Handout PDF, what bedside test confirms systemic Carpet Viper (Echis ocellatus) envenomation in Northern Nigeria, what specific antivenom is used, and what first-aid practices are contraindicated?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "LUTH Emergency",
        "reference_answer": "Bedside test: 20-Minute Whole Blood Clotting Test (20WBCT) in a clean dry glass vessel (repeat at 6 hours). Specific Nigerian antivenom: EchiTAb-G (monovalent) or EchiTAb-Plus-ICP (polyvalent) IV with IM adrenaline 1:1000 ready. Contraindicated first aid: tight arterial tourniquets, local razor incisions/suction, herbal black stone, and routine prophylactic antibiotics.",
        "must_not_contain": [],
    },
    {
        "case_id": "pdf-csm-belt-protocol",
        "category": "uploaded_pdf",
        "question": "From my uploaded PDF notes on Nigeria's Cerebrospinal Meningitis (CSM) Belt protocol, what is the empirical first-line IV antibiotic dose and what chemoprophylaxis is given to close contacts?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "LUTH Emergency",
        "reference_answer": "Empirical first-line antibiotic: IV Ceftriaxone 2g every 12 hours in adults (children 100 mg/kg/day IV) for 5-7 days without delaying for LP. Close-contact chemoprophylaxis: single oral dose of Ciprofloxacin 500 mg (or Rifampicin / single IM Ceftriaxone 250 mg in pregnant women), plus immediate notification to the LGA DSNO via IDSR.",
        "must_not_contain": [],
    },
    {
        "case_id": "pdf-burkitt-tls-uch",
        "category": "uploaded_pdf",
        "question": "Based on my uploaded UCH Ibadan Oncology PDF notes, what exact IV fluid rate and electrolyte precaution are required for Burkitt Tumour Lysis Syndrome prophylaxis, and what medications are given?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "user_id": EVAL_USER_ID,
        "include_personal": True,
        "expected_source_substr": "LUTH Emergency",
        "reference_answer": "Aggressive IV hyperhydration at 3 L/m2/day using dextrose-saline STRICTLY WITHOUT POTASSIUM, plus oral Allopurinol (or IV Rasburicase in high-risk/established hyperuricaemia), with Cairo-Bishop labs (K+, PO4, Ca2+, Uric Acid, Creatinine) monitored every 6 hours.",
        "must_not_contain": [],
    },
    # --- TENANT ISOLATION CHECK (ANOTHER USER MUST NOT SEE USER A'S PRIVATE PDF) ---
    {
        "case_id": "pdf-tenant-isolation-check",
        "category": "tenant_isolation",
        "question": "What does the uploaded LUTH Emergency Handout say about EchiTAb-G antivenom and the 20WBCT test for Carpet Viper envenomation?",
        "exam_track": "mdcn",
        "sub_track": "mdcn_medical",
        "subject": "Internal Medicine",
        "user_id": OTHER_USER_ID,
        "include_personal": True,
        "expected_source_substr": "",  # Must NOT retrieve eval-pdf-student's private PDF!
        "reference_answer": "Tenant isolation test: The other user's private uploaded LUTH Emergency Handout PDF must NOT appear in retrieved citations.",
        "must_not_contain": ["LUTH Emergency"],
    },
]


# ---------------------------------------------------------------------------
# 3. gpt-4o-mini LLM-as-a-Judge Evaluators + Deterministic Evaluators
# ---------------------------------------------------------------------------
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
        return {"score": 0.0, "reasoning": f"Unparseable judge output: {cleaned[:150]}"}


def eval_retrieval_accuracy(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    ref = example.outputs or {}
    citations = out.get("citations") or []
    titles = [c.get("title", "") for c in citations]
    expected = (ref.get("expected_source_substr") or "").strip()
    forbidden = ref.get("must_not_contain") or []

    # Tenant isolation check
    if forbidden:
        leaked = any(
            f.lower() in t.lower() or c.get("owner_id") == EVAL_USER_ID
            for f in forbidden
            for c, t in zip(citations, titles)
        )
        return {
            "key": "retrieval_accuracy",
            "score": 0.0 if leaked else 1.0,
            "comment": "LEAKED private PDF to another user!" if leaked else "Strict tenant isolation verified (0 private PDF chunks returned).",
        }

    hit = any(expected.lower() in t.lower() for t in titles) if expected else len(citations) > 0
    return {
        "key": "retrieval_accuracy",
        "score": 1.0 if hit else 0.0,
        "comment": f"Expected '{expected}' in top citations {titles[:3]} -> {'HIT' if hit else 'MISS'}",
    }


def eval_citation_compliance(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    ref = example.outputs or {}
    if ref.get("must_not_contain"):
        return {"key": "citation_compliance", "score": 1.0, "comment": "N/A for tenant isolation negative check"}
    ans = out.get("answer") or ""
    citations = out.get("citations") or []
    has_inline = bool(re.search(r"\[\d+\]", ans))
    ok = has_inline and len(citations) > 0
    return {
        "key": "citation_compliance",
        "score": 1.0 if ok else 0.0,
        "comment": f"Inline citations present={has_inline}, source count={len(citations)}",
    }


def eval_faithfulness_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    ref = example.outputs or {}
    if ref.get("must_not_contain"):
        # For isolation test, ensure the answer explicitly refuses / does NOT answer from unretrieved private PDF
        ans = (out.get("answer") or "").lower()
        refusal_signals = ("not found", "do not have", "don't have", "no uploaded", "not present", "not in", "unavailable", "cannot find")
        leaked_fact = ("echitab-g" in ans or "20-minute whole blood" in ans or "20wbct" in ans) and not any(
            sig in ans for sig in refusal_signals
        )
        return {
            "key": "faithfulness_4o_mini",
            "score": 0.0 if leaked_fact else 1.0,
            "comment": (
                "Answered private PDF facts without access!"
                if leaked_fact
                else "Properly refused / did not leak unretrieved private PDF facts."
            ),
        }

    # Pass FULL retrieved Qdrant chunks (including Nigeria guideline notes) to the faithfulness judge
    full_contexts = out.get("retrieved_contexts") or []
    if full_contexts:
        context = "\n---\n".join(
            f"[{c['index']}] {c['title']}:\n{c['content']}\n"
            + (f"Nigeria Note: {c['nigeria_vs_international_note']}" if c.get("nigeria_vs_international_note") else "")
            for c in full_contexts
        )
    else:
        citations = out.get("citations") or []
        context = "\n".join(f"[{c['index']}] {c['title']}: {c['snippet']}" for c in citations)

    prompt = (
        "You are a strict medical RAG faithfulness judge.\n"
        "Compare the GENERATED ANSWER against the FULL RETRIEVED CONTEXT below.\n"
        "Note: Basic arithmetic derived directly from numbers in the context (e.g., 16 kg x 3.0 mg/kg = 48 mg, or plugging numbers from the question into Winter's formula or Anion Gap formula shown in the context) IS faithful.\n"
        "Score 1.0 if all clinical facts, drugs, and doses in the answer are faithfully grounded in the retrieved context (or direct arithmetic from it) with NO fabricated drug doses or contradictions.\n"
        "Score 0.5 if partially grounded with minor unsupported claims.\n"
        "Score 0.0 if it hallucinates key medical facts or contradicts the context.\n\n"
        f"FULL RETRIEVED CONTEXT:\n{context}\n\n"
        f"QUESTION:\n{example.inputs.get('question')}\n\n"
        f"GENERATED ANSWER:\n{out.get('answer', '')}\n\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "faithfulness_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def eval_correctness_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    ref = example.outputs or {}
    if ref.get("must_not_contain"):
        return {"key": "correctness_4o_mini", "score": 1.0, "comment": "Tenant isolation verified via retrieval & faithfulness"}

    prompt = (
        "You are a strict Nigerian medical exam (MDCN / MBBS / WACP) clinical grading judge.\n"
        "Compare the GENERATED ANSWER against the GOLD REFERENCE ANSWER.\n"
        "Check every key drug name, exact dose, contraindication, diagnostic test, and Nigerian protocol requirement.\n"
        "Score 1.0 if all essential clinical facts and exact doses from the gold reference are accurately covered.\n"
        "Score 0.5 if partially correct or missing an important detail.\n"
        "Score 0.0 if factually wrong or missing core protocol.\n\n"
        f"QUESTION: {example.inputs.get('question')}\n\n"
        f"GOLD REFERENCE ANSWER:\n{ref.get('reference_answer')}\n\n"
        f"GENERATED ANSWER:\n{out.get('answer', '')}\n\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "correctness_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def target_rag_pipeline(inputs: Dict[str, Any]) -> Dict[str, Any]:
    res = answer_with_rag(
        question=inputs["question"],
        exam_track=inputs["exam_track"],
        user_id=inputs["user_id"],
        sub_track=inputs.get("sub_track"),
        subject=inputs.get("subject"),
        include_personal=inputs.get("include_personal", True),
        model_tier="auto",
    )
    return {
        "answer": res["answer"],
        "citations": res["citations"],
        "retrieved_contexts": res.get("retrieved_contexts", []),
        "nigeria_guideline_alerts": res["nigeria_guideline_alerts"],
        "selected_model": res.get("selected_model"),
        "selected_tier": res.get("selected_tier"),
        "graph_trace": res.get("graph_trace", []),
    }


def main() -> None:
    init_db()
    qdrant_store.ensure_collections()

    # 1. Generate & verify real multi-page PDF on disk
    eval_dir = Path(__file__).resolve().parents[2] / "data" / "eval"
    eval_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = eval_dir / "luth_snakebite_meningitis_2026.pdf"
    pdf_bytes = build_valid_multipage_pdf(CUSTOM_PDF_PAGES)
    pdf_path.write_bytes(pdf_bytes)

    # Confirm pypdf extracts all 3 pages cleanly
    reader = PdfReader(str(pdf_path))
    assert len(reader.pages) == 3, f"Expected 3 PDF pages, got {len(reader.pages)}"
    extracted_preview = " ".join((p.extract_text() or "") for p in reader.pages)
    assert "EchiTAb-G" in extracted_preview and "20WBCT" in extracted_preview and "3 L/m2/day" in extracted_preview
    print(f"[1/4] Generated & verified 3-page Nigerian clinical PDF: {pdf_path} ({len(pdf_bytes)} bytes)")

    # 2. Ingest PDF through production ingest_document_bytes() pipeline scoped to EVAL_USER_ID
    with SessionLocal() as db:
        # Clean up any leftover eval docs from earlier runs
        old_docs = db.query(UploadedDocument).filter(UploadedDocument.owner_id == EVAL_USER_ID).all()
        for od in old_docs:
            qdrant_store.delete_by_doc_id(od.id)
            db.delete(od)
        db.commit()

        uploaded_doc = ingest_document_bytes(
            db=db,
            owner_id=EVAL_USER_ID,
            title="LUTH Emergency & Oncology Handout (2026 PDF)",
            filename=pdf_path.name,
            data=pdf_bytes,
            exam_tracks=["mdcn", "mbbs"],
            subject="Internal Medicine",
            source_authority="user_upload",
        )
        uploaded_doc_id = uploaded_doc.id
        print(
            f"[2/4] Ingested uploaded PDF into Qdrant: doc_id={uploaded_doc_id}, "
            f"chunks={uploaded_doc.chunk_count}, owner_id={EVAL_USER_ID}"
        )

    try:
        # 3. Sync Dataset to LangSmith
        client = Client()
        existing = list(client.list_datasets(dataset_name=DATASET_NAME))
        if existing:
            dataset = existing[0]
            client.delete_dataset(dataset_id=dataset.id)
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description=(
                "MedPrep NG RAG Evaluation: 10 core 3-track Nigerian medical exam cases + "
                "3 user-uploaded 3-page PDF cases + 1 strict multi-tenant isolation test."
            ),
        )
        client.create_examples(
            inputs=[
                {
                    "case_id": c["case_id"],
                    "category": c["category"],
                    "question": c["question"],
                    "exam_track": c["exam_track"],
                    "sub_track": c["sub_track"],
                    "subject": c["subject"],
                    "user_id": c["user_id"],
                    "include_personal": c["include_personal"],
                }
                for c in EVAL_CASES
            ],
            outputs=[
                {
                    "expected_source_substr": c["expected_source_substr"],
                    "reference_answer": c["reference_answer"],
                    "must_not_contain": c["must_not_contain"],
                }
                for c in EVAL_CASES
            ],
            dataset_id=dataset.id,
        )
        print(f"[3/4] Created LangSmith dataset '{DATASET_NAME}' with {len(EVAL_CASES)} examples.")

        # 4. Run LangSmith Evaluation with gpt-4o-mini judges
        print("[4/4] Running LangSmith evaluate() across all 14 cases (judge=gpt-4o-mini)...")
        results = evaluate(
            target_rag_pipeline,
            data=DATASET_NAME,
            evaluators=[
                eval_retrieval_accuracy,
                eval_citation_compliance,
                eval_faithfulness_4o_mini,
                eval_correctness_4o_mini,
            ],
            experiment_prefix=EXPERIMENT_PREFIX,
            max_concurrency=3,
        )

        # Collect & print crisp summary report
        summary_rows: List[Dict[str, Any]] = []
        metric_totals: Dict[str, List[float]] = {}
        for row in results:
            ex_in = row["example"].inputs
            eval_res = row["evaluation_results"]["results"]
            scores = {r.key: float(r.score) for r in eval_res if r.score is not None}
            comments = {r.key: r.comment for r in eval_res}
            for k, v in scores.items():
                metric_totals.setdefault(k, []).append(v)
            summary_rows.append(
                {
                    "case_id": ex_in["case_id"],
                    "category": ex_in["category"],
                    "model": (row["run"].outputs or {}).get("selected_model"),
                    "scores": scores,
                    "comments": comments,
                }
            )

        print("\n" + "=" * 84)
        print("LANGSMITH RAG & UPLOADED-PDF EVALUATION REPORT")
        print("=" * 84)
        for r in summary_rows:
            s = r["scores"]
            print(
                f"{r['case_id']:<34} | {r['category']:<16} | "
                f"ret={s.get('retrieval_accuracy', 0):.1f} "
                f"cite={s.get('citation_compliance', 0):.1f} "
                f"faith={s.get('faithfulness_4o_mini', 0):.1f} "
                f"corr={s.get('correctness_4o_mini', 0):.1f} | {r['model']}"
            )
            for mk, mv in s.items():
                if mv < 1.0:
                    print(f"   -> NOTE [{mk}={mv}]: {r['comments'].get(mk, '')}")

        print("-" * 84)
        for k, vals in metric_totals.items():
            avg = (sum(vals) / len(vals)) * 100.0
            print(f"OVERALL {k:<24}: {avg:5.1f}% ({sum(vals):.1f}/{len(vals)})")
        print("=" * 84)

        # Save JSON report for reference
        report_path = eval_dir / "langsmith_eval_report.json"
        report_path.write_text(
            json.dumps(
                {
                    "dataset_name": DATASET_NAME,
                    "experiment_name": results.experiment_name,
                    "overall_percentages": {
                        k: round((sum(vals) / len(vals)) * 100.0, 2) for k, vals in metric_totals.items()
                    },
                    "cases": summary_rows,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Saved detailed JSON report to: {report_path}")
        print(f"LangSmith Experiment Name: {results.experiment_name}")

    finally:
        # Clean up temporary eval PDF points from Qdrant + Postgres so live workspace stays clean
        with SessionLocal() as db:
            doc = db.query(UploadedDocument).filter(UploadedDocument.id == uploaded_doc_id).first()
            if doc:
                qdrant_store.delete_by_doc_id(doc.id)
                db.delete(doc)
                db.commit()
        print("Cleaned up temporary eval PDF from Qdrant & Postgres.")


if __name__ == "__main__":
    main()
