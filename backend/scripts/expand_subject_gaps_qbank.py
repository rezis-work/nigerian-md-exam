#!/usr/bin/env python3
"""
Fill every subject across MDCN, MBBS & Primaries with rich Luna (gpt-6-luna-healthcare)
SBA MCQs grounded in our newly expanded 52-monograph encyclopedia, then snapshot all
global MCQs into data/seed/question_bank.json so both local & Fly production ship with
110+ balanced multi-level exam questions!
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.graphs.cbt_generator_graph import generate_adaptive_cbt_questions
from app.services.qdrant_store import COLLECTION_QUESTIONS, qdrant_store

BATCHES = [
    # (exam_track, sub_track, subject, difficulty, count, focus_topics)
    ("mdcn", "mdcn_medical", "Surgery", "foundation", 5, ["ATLS Tension Pneumothorax, Parkland Burns formula, Colles fracture, Acute Appendicitis, BPH & Urethral trauma"]),
    ("mdcn", "mdcn_medical", "Surgery", "hard", 5, ["Compartment syndrome fasciotomy, Sigmoid volvulus coffee-bean, Post-thyroidectomy haematoma/hypocalcaemia, Acute angle-closure glaucoma, Salmonella osteomyelitis in SCD"]),
    ("mdcn", "mdcn_medical", "Obstetrics & Gynaecology", "clinical", 5, ["Placenta Praevia NO DVE, Abruptio Placentae, Primary PPH 4 Ts & WOMAN TXA avoid Ergometrine in HTN, Complete Hydatidiform Mole snowstorm, Vesicovaginal fistula VVF"]),
    ("mdcn", "mdcn_medical", "Obstetrics & Gynaecology", "foundation", 5, ["WHO MEC contraindications to COCP in breastfeeding, IPTp-SP 2nd trimester, HIV PMTCT, PID regimen, Ectopic pregnancy"]),
    ("mdcn", "mdcn_medical", "Paediatrics", "clinical", 5, ["Neonatal Resuscitation Golden Minute 21% O2, Kernicterus G6PD camphor, WHO IMCI fast breathing cutoffs & Plans B/C + Zinc, Nigerian NPI immunization schedule, Intussusception & Pyloric stenosis"]),
    ("mdcn", "mdcn_medical", "Community Health", "clinical", 5, ["2x2 Sensitivity Specificity PPV NPV prevalence effect, Cohort RR vs Case-Control OR, NCDC IDSR immediate notifiable diseases, Cholera rice-water rehydration, Outbreak investigation steps"]),
    ("mbbs", "mbbs_2nd", "Anatomy", "clinical", 5, ["Diaphragm openings T8 T10 T12, Inguinal canal MALT walls, Circle of Willis AComA & PComA CN III, Cavernous sinus CN VI, Common Peroneal nerve foot drop"]),
    ("mbbs", "mbbs_2nd", "Physiology", "clinical", 5, ["Oxy-Hb dissociation right/left shift, Obstructive vs Restrictive spirometry, PTH calcium phosphate homeostasis, Coagulation PT vs aPTT, Parietal cell intrinsic factor"]),
    ("mbbs", "mbbs_3rd", "Pathology", "clinical", 5, ["Hypersensitivity Types I II III IV, MI histology rupture window days 4-7, Schistosoma haematobium bladder SCC, Coagulative vs Caseous vs Liquefactive necrosis, Amyloidosis Congo Red"]),
    ("mdcn", "mdcn_dental", "Oral Surgery & Pathology", "clinical", 5, ["Lignocaine max dose plain vs adrenaline, Ludwig angina airway emergency, Dry socket alveolar osteitis, Ameloblastoma soap-bubble, Cancrum Oris Noma"]),
]


def main() -> None:
    qdrant_store.ensure_collections()
    total_added = 0
    for track, sub, subj, diff, cnt, focus in BATCHES:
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
        print(f"[Subject Fill] {track}/{sub} | {subj} ({diff}): generated={len(res['questions'])}, saved={saved}", flush=True)

    # Snapshot all clean global MCQs into data/seed/question_bank.json
    seed_path = Path(__file__).resolve().parents[2] / "data" / "seed" / "question_bank.json"
    existing = json.loads(seed_path.read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in existing}

    all_pts = qdrant_store.scroll_items(COLLECTION_QUESTIONS, limit=400)
    merged_new = 0
    for p in all_pts:
        if p.get("question_type") != "sba_mcq":
            continue
        if p.get("owner_id", "global") not in ("global", "", None):
            continue
        qid = p.get("id") or p.get("item_id")
        if not qid or qid in by_id:
            continue
        if len(p.get("options") or []) != 5:
            continue
        clean = {k: v for k, v in p.items() if k not in ("embed_text", "_score", "_point_id")}
        clean["id"] = qid
        clean["owner_id"] = "global"
        by_id[qid] = clean
        merged_new += 1

    merged = list(by_id.values())
    seed_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Done! Added {total_added} new Luna MCQs; question_bank.json now has {len(merged)} total SBA MCQs (+{merged_new} snapshotted).")


if __name__ == "__main__":
    main()
