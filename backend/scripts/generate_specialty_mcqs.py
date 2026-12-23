#!/usr/bin/env python3
"""
Generate 48 verified Luna (gpt-6-luna-healthcare) SBA MCQs across the 8 newly standalone
clinical & dental specialty subjects, cross-tag them cleanly across MDCN, MBBS Final,
and WACS Primaries where applicable, snapshot into data/seed/question_bank.json, and
run a complete 0-gap syllabus coverage verification against backend/app/taxonomy.py.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.graphs.cbt_generator_graph import generate_adaptive_cbt_questions
from app.services.ingestion import seed_from_directory
from app.services.qdrant_store import COLLECTION_QUESTIONS, qdrant_store
from app.taxonomy import TRACKS

# (primary_track, primary_sub, subject, difficulty, count, extra_tracks, extra_sub_tracks, focus)
BATCHES = [
    (
        "mdcn", "mdcn_medical", "Dermatology", "clinical", 6,
        ["mdcn", "mbbs"], ["mdcn_medical", "mbbs_final"],
        ["SJS/TEN Cotrimoxazole Nikolsky sign & urgent ophthalmology, Leprosy PB vs MB MDT & Type 1/Type 2 ENL reactions, Pemphigus vulgaris Desmoglein vs Bullous pemphigoid, Tinea capitis systemic Griseofulvin/Terbinafine, Pityriasis versicolor spaghetti and meatballs, Scabies Permethrin & Onchocerciasis Ivermectin"]
    ),
    (
        "mdcn", "mdcn_medical", "Anaesthesia & Critical Care", "clinical", 6,
        ["mdcn", "mbbs", "primaries"], ["mdcn_medical", "mbbs_final", "primary_wacs"],
        ["ASA I-V grading & pre-op NPO fasting rules, Modified Mallampati & Rapid Sequence Induction capnography, Suxamethonium hyperkalaemia/burns contraindications, Local Anaesthetic Toxicity Bupivacaine IV 20% Intralipid, Malignant Hyperthermia EtCO2 rise & IV Dantrolene, Spinal PDPH & Septic shock Noradrenaline / ARDS 6 mL/kg"]
    ),
    (
        "mdcn", "mdcn_medical", "Radiology & Imaging", "clinical", 6,
        ["mdcn", "mbbs"], ["mdcn_medical", "mbbs_final"],
        ["CXR cardiomegaly CTR >0.5 & pulmonary oedema Kerley B / bat-wing, Erect CXR free subdiaphragmatic air pneumoperitoneum, SBO central valvulae conniventes vs LBO peripheral haustra & sigmoid volvulus coffee-bean, Non-contrast CT Head EDH biconvex vs SDH crescent, eFAST Morison's pouch & ultrasound intussusception target sign, Contrast nephropathy Metformin & MRI contraindications"]
    ),
    (
        "mdcn", "mdcn_dental", "Preventive Dentistry & Periodontology", "clinical", 6,
        ["mdcn"], ["mdcn_dental"],
        ["Red Complex subgingival biofilm & Gingivitis vs Periodontitis CAL/bone loss, ANUG Vincent's punched-out papillae Metronidazole & Noma prevention, Drug-induced gingival overgrowth Phenytoin/Cyclosporine/Nifedipine, Optimal water fluoridation 0.7-1.0 ppm & acute fluoride toxicity 5 mg/kg, DMFT vs OHI-S vs CPITN WHO probe, Erythroplakia highest malignant potential & biopsy >2 weeks ulcer"]
    ),
    (
        "mdcn", "mdcn_medical", "Psychiatry", "clinical", 6,
        ["mdcn", "mbbs"], ["mdcn_medical", "mbbs_final"],
        ["Major depressive disorder SSRI first-line & suicide risk SAD PERSONS, Bipolar mania Lithium toxicity & narrow therapeutic index, Schizophrenia Schneider first-rank symptoms & Clozapine agranulocytosis, Neuroleptic Malignant Syndrome lead-pipe rigidity CK Bromocriptine/Dantrolene vs Serotonin Syndrome clonus, Wernicke encephalopathy Thiamine before Glucose, Delirium acute fluctuating vs Dementia chronic"]
    ),
    (
        "mdcn", "mdcn_medical", "Ophthalmology & ENT", "clinical", 6,
        ["mdcn", "mbbs"], ["mdcn_medical", "mbbs_final"],
        ["Acute angle-closure glaucoma painful red eye hazy cornea mid-dilated pupil IV Acetazolamide, Anterior uveitis vs Bacterial keratitis vs Conjunctivitis, Central Retinal Artery Occlusion cherry-red spot, Anterior Little's area Kiesselbach plexus epistaxis vs posterior Woodruff, Quinsy peritonsillar abscess uvula deviation & Ludwig's angina airway, Acute otitis media vs Malignant otitis externa Pseudomonas in diabetics"]
    ),
    (
        "mdcn", "mdcn_medical", "Orthopaedics & Trauma", "clinical", 6,
        ["mdcn", "mbbs", "primaries"], ["mdcn_medical", "mbbs_final", "primary_wacs"],
        ["Gustilo-Anderson open fracture antibiotic & tetanus + debridement, Acute compartment syndrome pain out of proportion on passive stretch urgent fasciotomy, Colles vs Smith vs Monteggia vs Galeazzi forearm fracture eponyms, Posterior hip dislocation sciatic nerve injury vs Anterior shoulder axillary nerve, Acute haematogenous osteomyelitis Staphylococcus aureus & Salmonella in Sickle Cell Disease, Fat embolism syndrome petechial rash confusion hypoxia"]
    ),
    (
        "mdcn", "mdcn_medical", "Medical Ethics & Jurisprudence", "clinical", 6,
        ["mdcn", "mbbs"], ["mdcn_medical", "mdcn_dental", "mbbs_final"],
        ["Four pillars Autonomy Beneficence Non-Maleficence Justice, Valid Informed Consent adult Jehovah's Witness refusal vs Supreme Court Esabunor v Faweya child transfusion, Compulsory Treatment of Gunshot Victims Act 2017 treat first without police report, Medical Negligence 4 Ds Bolam test Res Ipsa Loquitur & Vicarious Liability, MDCN Investigative Panel & MDPDT High Court status, Coroner's cases mandatory referral & Nigerian therapeutic abortion law"]
    ),
]


def main() -> None:
    seed_dir = Path(__file__).resolve().parents[2] / "data" / "seed"
    qdrant_store.ensure_collections()
    print("[1/3] Force-seeding updated monographs into local Qdrant...", flush=True)
    seeded = seed_from_directory(seed_dir, force=True)
    print(f"      Local Qdrant seeded: {seeded}", flush=True)

    print("[2/3] Generating 48 specialty SBA MCQs with Luna...", flush=True)
    total_added = 0
    extra_tags_by_subj = {}
    for track, sub, subj, diff, cnt, xtracks, xsubs, focus in BATCHES:
        extra_tags_by_subj[subj] = (xtracks, xsubs)
        res = generate_adaptive_cbt_questions(
            db=None,
            user=None,
            exam_track=track,
            sub_track=sub,
            subject=subj,
            difficulty=diff,
            count=cnt,
            focus_weaknesses=focus,
            include_personal_notes=False,
            persist=True,
        )
        saved = res.get("persisted_count", 0)
        total_added += saved
        print(f"      [Luna] {subj:38s}: generated={len(res['questions'])}, saved={saved}", flush=True)

    print("[3/3] Snapshotting all global SBA MCQs & verifying 100% syllabus coverage...", flush=True)
    seed_path = seed_dir / "question_bank.json"
    existing = json.loads(seed_path.read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in existing}

    all_pts = qdrant_store.scroll_items(COLLECTION_QUESTIONS, limit=1000)
    merged_new = 0
    for p in all_pts:
        if p.get("question_type") != "sba_mcq":
            continue
        if p.get("owner_id", "global") not in ("global", "", None):
            continue
        qid = p.get("id") or p.get("item_id")
        if not qid or len(p.get("options") or []) != 5:
            continue
        subj = p.get("subject", "")
        if qid not in by_id:
            clean = {k: v for k, v in p.items() if k not in ("embed_text", "_score", "_point_id")}
            clean["id"] = qid
            clean["owner_id"] = "global"
            if subj in extra_tags_by_subj:
                xt, xs = extra_tags_by_subj[subj]
                clean["exam_tracks"] = sorted(set(clean.get("exam_tracks", []) + xt))
                clean["sub_tracks"] = sorted(set(clean.get("sub_tracks", []) + xs))
            by_id[qid] = clean
            merged_new += 1

    merged = list(by_id.values())
    seed_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"      Done! Added {total_added} new Luna MCQs -> question_bank.json now has {len(merged)} total SBA MCQs (+{merged_new} snapshotted).")

    # Re-seed local Qdrant so cross-tagged tracks are reflected locally too
    final_seed = seed_from_directory(seed_dir, force=True)
    print(f"      Final local Qdrant sync: {final_seed}", flush=True)

    # Full 0-gap audit against TRACKS in taxonomy.py
    docs = json.loads((seed_dir / "knowledge_guidelines.json").read_text(encoding="utf-8"))
    gaps = []
    print("\n=== FULL SYLLABUS COVERAGE AUDIT (ALL 3 TRACKS x 8 SUB-TRACKS) ===")
    for t_id, t_cfg in TRACKS.items():
        for st in t_cfg["sub_tracks"]:
            st_id = st["id"]
            print(f"\n[{t_id} / {st_id}] ({len(st['subjects'])} subjects):")
            for subj in st["subjects"]:
                d_cnt = sum(1 for d in docs if d["subject"] == subj and t_id in d.get("exam_tracks", []))
                q_cnt = sum(1 for q in merged if q["subject"] == subj and t_id in q.get("exam_tracks", []))
                mark = "OK" if (d_cnt > 0 and q_cnt > 0) else "GAP!"
                print(f"  - {subj:38s}: {d_cnt:2d} monographs | {q_cnt:2d} MCQs  [{mark}]")
                if d_cnt == 0 or q_cnt == 0:
                    gaps.append((t_id, st_id, subj, d_cnt, q_cnt))

    print(f"\nZERO-COVERAGE GAPS: {gaps}")
    if gaps:
        sys.exit(1)


if __name__ == "__main__":
    main()
