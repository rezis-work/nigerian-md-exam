#!/usr/bin/env python3
"""
Generate 36 verified Luna (gpt-6-luna-healthcare) SBA MCQs across the 6 newly added
subjects so EVERY SINGLE subject across MDCN (Medical & Dental), MBBS (2nd/3rd/Final),
and Residency Primaries (WACS/WACP/NPMCN) has rich MCQ coverage, then snapshot into
data/seed/question_bank.json.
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
    ("mbbs", "mbbs_3rd", "Chemical Pathology", "clinical", 6, ["Obstructive vs Hepatocellular LFT ALP GGT, High Anion Gap Acidosis MUDPILES & Winter's formula, Short Synacthen vs Dexamethasone Suppression, HbA1c unreliability in Sickle Cell Disease, SAAG >=1.1 portal hypertension, Tumour markers AFP/CA-125/PSA"]),
    ("mbbs", "mbbs_3rd", "Haematology", "clinical", 6, ["Iron deficiency vs ACD vs Thalassaemia Mentzer index, Sickle Cell Hb Electrophoresis pH 8.4, G6PD camphor bite cells Heinz bodies, TTP pentad avoid platelets -> plasmapheresis, Haemophilia A isolated aPTT, DIC & Acute Haemolytic Transfusion Reaction"]),
    ("mbbs", "mbbs_3rd", "Morbid Anatomy", "clinical", 6, ["Barrett's metaplasia, Caseating TB granuloma Langhans giant cells, Virchow's triad & Lines of Zahn, MI free wall rupture days 4-7, Forensic rigor mortis & RIF putrefaction, Entrance vs Exit gunshot wound"]),
    ("mdcn", "mdcn_medical", "Basic Medical Sciences", "clinical", 6, ["Spiral groove Radial nerve wrist drop, Diaphragm openings T8 T10 T12, Circle of Willis PComA blown pupil CN III, Oxy-Hb right shift, Rifampicin CYP450 doubling Dolutegravir, Organophosphate Sniper atropine + pralidoxime"]),
    ("mdcn", "mdcn_dental", "Restorative Dentistry", "clinical", 6, ["G.V. Black Class I-VI cavities, Glass Ionomer Cement chemical adhesion & fluoride ART, Reversible vs Irreversible pulpitis & RCT rubber dam NaOCl, ANUG Metronidazole, Chronic periodontitis attachment loss, Kennedy Class I-IV partially edentulous"]),
    ("mdcn", "mdcn_dental", "Child Dental Health", "clinical", 6, ["Primary vs Permanent eruption chronology 6-year molar, Early Childhood Caries spares mandibular incisors, Pulpotomy vs Pulpectomy primary molar, Avulsed permanent tooth crown/milk replant vs NEVER replant primary tooth, Angle's Class II Div 1/2 & III, Cleft Lip Rule of 10s & optimal water fluoride 0.7-1.0 ppm"]),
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
        print(f"[Gap Fill] {track}/{sub} | {subj} ({diff}): generated={len(res['questions'])}, saved={saved}", flush=True)

    # Snapshot all clean global SBA MCQs into data/seed/question_bank.json
    seed_path = Path(__file__).resolve().parents[2] / "data" / "seed" / "question_bank.json"
    existing = json.loads(seed_path.read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in existing}

    all_pts = qdrant_store.scroll_items(COLLECTION_QUESTIONS, limit=500)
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
