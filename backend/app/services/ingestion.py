import io
import json
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.db import UploadedDocument
from app.services.qdrant_store import (
    COLLECTION_KNOWLEDGE,
    COLLECTION_OSCE,
    COLLECTION_QUESTIONS,
    COLLECTION_SPOTTERS,
    qdrant_store,
)
from app.services.storage import tigris_storage
from app.taxonomy import SOURCE_AUTHORITY_WEIGHTS

MEDICAL_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=1100,
    chunk_overlap=180,
    separators=["\n\n", "\n", ". ", "; ", " ", ""],
)


def extract_text_from_bytes(filename: str, data: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        pages = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = (page.extract_text() or "").strip()
            if txt:
                pages.append(f"[Page {idx}]\n{txt}")
        return "\n\n".join(pages)
    return data.decode("utf-8", errors="ignore")


def chunk_medical_text(text: str, metadata: Optional[Dict[str, Any]] = None) -> List[Document]:
    """Use LangChain RecursiveCharacterTextSplitter to produce structure-aware medical Documents."""
    normalized = re.sub(r"\r\n?", "\n", text or "").strip()
    if not normalized:
        return []
    base_doc = Document(page_content=normalized, metadata=metadata or {})
    return MEDICAL_SPLITTER.split_documents([base_doc])


def ingest_document_bytes(
    db: Session,
    owner_id: str,
    title: str,
    filename: str,
    data: bytes,
    exam_tracks: List[str],
    sub_tracks: Optional[List[str]] = None,
    subject: str = "General",
    source_authority: str = "user_upload",
    nigeria_vs_international_note: str = "",
) -> UploadedDocument:
    raw_text = extract_text_from_bytes(filename, data)
    lc_docs = chunk_medical_text(raw_text, metadata={"title": title, "subject": subject})
    if not lc_docs:
        raise ValueError("Could not extract readable text from uploaded file.")

    doc_id = f"doc-{uuid.uuid4().hex[:12]}"
    priority = SOURCE_AUTHORITY_WEIGHTS.get(source_authority, 1.05)

    points: List[Dict[str, Any]] = []
    for idx, lc_doc in enumerate(lc_docs):
        chunk = lc_doc.page_content
        points.append(
            {
                "id": f"{doc_id}-chunk-{idx}",
                "doc_id": doc_id,
                "owner_id": owner_id,
                "title": title,
                "filename": filename,
                "chunk_index": idx,
                "exam_tracks": exam_tracks or ["mdcn", "mbbs", "primaries"],
                "sub_tracks": sub_tracks or [],
                "subject": subject,
                "subtopic": title,
                "source_authority": source_authority,
                "nigeria_priority_score": priority,
                "nigeria_vs_international_note": nigeria_vs_international_note,
                "content": chunk,
                "embed_text": f"{title} | {subject} | {chunk}",
            }
        )

    qdrant_store.upsert_hybrid_points(COLLECTION_KNOWLEDGE, points)
    tigris_storage.upload_document(owner_id=owner_id, doc_id=doc_id, filename=filename, data=data)

    record = UploadedDocument(
        id=doc_id,
        owner_id=owner_id,
        title=title,
        filename=filename,
        exam_tracks=exam_tracks,
        subject=subject,
        source_authority=source_authority,
        chunk_count=len(points),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def seed_from_directory(seed_dir: Path, force: bool = False) -> Dict[str, int]:
    """Idempotently load structured Nigerian medical seed data into Qdrant collections via LangChain splitters."""
    qdrant_store.ensure_collections()
    counts = qdrant_store.get_collection_counts()
    inserted = {"knowledge": 0, "questions": 0, "spotters": 0, "osce": 0}

    # 1. Knowledge & Nigerian Guidelines
    knowledge_path = seed_dir / "knowledge_guidelines.json"
    if knowledge_path.exists():
        docs = json.loads(knowledge_path.read_text(encoding="utf-8"))
        if force or counts.get(COLLECTION_KNOWLEDGE, 0) < len(docs):
            prepared: List[Dict[str, Any]] = []
            for d in docs:
                authority = d.get("source_authority", "curated_note")
                priority = SOURCE_AUTHORITY_WEIGHTS.get(authority, 1.05)
                lc_chunks = chunk_medical_text(d["content"], metadata={"doc_id": d["id"]})
                for idx, lc_doc in enumerate(lc_chunks):
                    ch = lc_doc.page_content
                    prepared.append(
                        {
                            "id": f"{d['id']}-c{idx}",
                            "doc_id": d["id"],
                            "owner_id": "global",
                            "title": d["title"],
                            "source_citation": d.get("source_citation", d["title"]),
                            "exam_tracks": d.get("exam_tracks", ["mdcn", "mbbs"]),
                            "sub_tracks": d.get("sub_tracks", []),
                            "subject": d.get("subject", "Internal Medicine"),
                            "subtopic": d.get("subtopic", d["title"]),
                            "source_authority": authority,
                            "nigeria_priority_score": priority,
                            "nigeria_vs_international_note": d.get("nigeria_vs_international_note", ""),
                            "content": ch,
                            "embed_text": f"{d['title']} | {d.get('subject', '')} | {d.get('subtopic', '')} | {ch}",
                        }
                    )
            inserted["knowledge"] = qdrant_store.upsert_hybrid_points(COLLECTION_KNOWLEDGE, prepared)

    # 2. Question Bank (MCQs across all 3 tracks + MEQ cases)
    q_path = seed_dir / "question_bank.json"
    meq_path = seed_dir / "meq_cases.json"
    if q_path.exists() or meq_path.exists():
        q_list = json.loads(q_path.read_text(encoding="utf-8")) if q_path.exists() else []
        m_list = json.loads(meq_path.read_text(encoding="utf-8")) if meq_path.exists() else []
        if force or counts.get(COLLECTION_QUESTIONS, 0) < (len(q_list) + len(m_list)):
            items: List[Dict[str, Any]] = []
            for q in q_list:
                q["question_type"] = q.get("question_type", "sba_mcq")
                opts = " ".join(q.get("options", []))
                q["embed_text"] = f"{q['subject']} | {q['stem']} | {opts} | {q.get('explanation', '')}"
                items.append(q)
            for m in m_list:
                m["question_type"] = "meq"
                parts_text = " ".join(p.get("prompt", "") for p in m.get("parts", []))
                m["embed_text"] = f"{m['subject']} | {m['title']} | {m['vignette']} | {parts_text}"
                items.append(m)
            inserted["questions"] = qdrant_store.upsert_hybrid_points(COLLECTION_QUESTIONS, items)

    # 3. Visual Spotters (MDCN Picture Test + MBBS Steeplechase / Pathology Spotting)
    sp_path = seed_dir / "visual_spotters.json"
    if sp_path.exists():
        spotters = json.loads(sp_path.read_text(encoding="utf-8"))
        if force or counts.get(COLLECTION_SPOTTERS, 0) < len(spotters):
            for s in spotters:
                s["difficulty"] = s.get("difficulty", "clinical")
                s["embed_text"] = (
                    f"{s['subject']} | {s['modality']} | {s['difficulty']} | {s['title']} | "
                    f"{s.get('clinical_stem', '')} | {' '.join(s.get('key_findings', []))} | {s.get('answer', '')}"
                )
            inserted["spotters"] = qdrant_store.upsert_hybrid_points(COLLECTION_SPOTTERS, spotters)

    # 4. OSCE & External Examiner Viva Stations
    osce_path = seed_dir / "osce_stations.json"
    if osce_path.exists():
        stations = json.loads(osce_path.read_text(encoding="utf-8"))
        if force or counts.get(COLLECTION_OSCE, 0) < len(stations):
            for st in stations:
                st["difficulty"] = st.get("difficulty", "clinical")
                st["embed_text"] = (
                    f"{st['subject']} | {st['station_type']} | {st['difficulty']} | {st['title']} | {st.get('candidate_instructions', '')}"
                )
            inserted["osce"] = qdrant_store.upsert_dense_points(COLLECTION_OSCE, stations)

    return inserted
