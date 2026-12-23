#!/usr/bin/env python3
"""
CLI Bulk Ingestion Utility for Nigerian Medical Exam Qdrant RAG Platform.

Examples:
  # Re-seed starter Nigerian guidelines, MCQs, spotters, OSCE stations, and MEQs
  python scripts/ingest.py --seed --force

  # Ingest a real FMOH / NCDC PDF or lecture note into Qdrant
  python scripts/ingest.py --file ../data/NSTG_2022.pdf --title "Nigeria Standard Treatment Guidelines" \
      --tracks mdcn,mbbs --subject "Internal Medicine" --authority fmoh_nstg
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal, init_db
from app.services.ingestion import ingest_document_bytes, seed_from_directory
from app.services.qdrant_store import qdrant_store


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest Nigerian medical exam materials into Qdrant")
    parser.add_argument("--seed", action="store_true", help="Ingest starter seed dataset from data/seed/")
    parser.add_argument("--force", action="store_true", help="Force re-upsert even if collections are non-empty")
    parser.add_argument("--file", type=str, help="Path to a PDF, Markdown, or TXT file to ingest")
    parser.add_argument("--title", type=str, default="", help="Document title")
    parser.add_argument("--tracks", type=str, default="mdcn,mbbs,primaries", help="Comma-separated exam tracks")
    parser.add_argument("--subject", type=str, default="Internal Medicine", help="Subject tag")
    parser.add_argument(
        "--authority",
        type=str,
        default="fmoh_nstg",
        choices=["fmoh_nstg", "ncdc", "who_imci", "mdcn_ethics", "west_african_text", "curated_note", "user_upload"],
    )
    parser.add_argument("--owner", type=str, default="global", help="Owner ID ('global' for all users)")
    args = parser.parse_args()

    init_db()
    qdrant_store.ensure_collections()

    if args.seed:
        seed_dir = Path(__file__).resolve().parents[2] / "data" / "seed"
        inserted = seed_from_directory(seed_dir, force=args.force)
        print(f"Seed complete: {inserted}")
        print(f"Collection counts: {qdrant_store.get_collection_counts()}")

    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Error: file not found: {path}")
            sys.exit(1)
        data = path.read_bytes()
        tracks = [t.strip() for t in args.tracks.split(",") if t.strip()]
        with SessionLocal() as db:
            doc = ingest_document_bytes(
                db=db,
                owner_id=args.owner,
                title=args.title or path.stem,
                filename=path.name,
                data=data,
                exam_tracks=tracks,
                subject=args.subject,
                source_authority=args.authority,
            )
            print(f"Ingested '{doc.title}' ({doc.chunk_count} chunks) -> doc_id={doc.id}")
            print(f"Collection counts: {qdrant_store.get_collection_counts()}")


if __name__ == "__main__":
    main()
