#!/usr/bin/env python3
"""
Pre-populate rich multi-level Nigerian SBA MCQ coverage across MDCN, MBBS (2nd/3rd/Final),
and Residency Primaries using the Luna (gpt-6-luna-healthcare) Test-Creator Agent.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.graphs.cbt_generator_graph import generate_adaptive_cbt_questions
from app.services.qdrant_store import COLLECTION_QUESTIONS, qdrant_store

BATCHES = [
    # MDCN Licensing across all 3 levels
    ("mdcn", "mdcn_medical", "foundation", 5),
    ("mdcn", "mdcn_medical", "clinical", 5),
    ("mdcn", "mdcn_medical", "hard", 5),
    # MBBS 2nd MB, 3rd MB, Final MB across levels
    ("mbbs", "mbbs_2nd", "foundation", 5),
    ("mbbs", "mbbs_3rd", "clinical", 5),
    ("mbbs", "mbbs_final", "hard", 5),
    # Residency Primaries (WACS, WACP, NPMCN) across levels
    ("primaries", "primary_wacs", "clinical", 5),
    ("primaries", "primary_wacp", "hard", 5),
    ("primaries", "primary_npmcn", "foundation", 5),
]


def main() -> None:
    qdrant_store.ensure_collections()
    total_added = 0
    for track, sub, diff, count in BATCHES:
        res = generate_adaptive_cbt_questions(
            db=None,
            user=None,
            exam_track=track,
            sub_track=sub,
            difficulty=diff,
            count=count,
            include_personal_notes=False,
            persist=True,
        )
        added = res["persisted_count"]
        total_added += added
        print(f"[Luna Bank Expand] {track}/{sub} ({diff}): generated={len(res['questions'])}, saved={added}, model={res['model_used']}")

    counts = qdrant_store.get_collection_counts()
    print(f"Done! Added {total_added} new Luna SBA MCQs. Total question_bank points: {counts.get(COLLECTION_QUESTIONS)}")


if __name__ == "__main__":
    main()
