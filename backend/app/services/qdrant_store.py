import uuid
from typing import Any, Dict, List, Optional

from qdrant_client import QdrantClient, models

from app.config import get_settings
from app.services.embeddings import embedding_service

COLLECTION_KNOWLEDGE = "medical_knowledge"
COLLECTION_QUESTIONS = "question_bank"
COLLECTION_SPOTTERS = "visual_spotters"
COLLECTION_OSCE = "osce_viva_stations"
COLLECTION_EPISODIC_MEMORY = "student_episodic_memory"


def deterministic_uuid(key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, key))


class QdrantStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Optional[QdrantClient] = None

    @property
    def client(self) -> QdrantClient:
        if self._client is None:
            if self.settings.qdrant_mode == "local":
                self._client = QdrantClient(path=self.settings.qdrant_local_path)
            else:
                self._client = QdrantClient(
                    url=self.settings.qdrant_url,
                    api_key=self.settings.qdrant_api_key or None,
                    timeout=15.0,
                    check_compatibility=False,
                )
        return self._client

    def ensure_collections(self) -> None:
        dim = self.settings.dense_vector_dim
        existing = {c.name for c in self.client.get_collections().collections}

        hybrid_collections = [COLLECTION_KNOWLEDGE, COLLECTION_QUESTIONS, COLLECTION_SPOTTERS]
        for name in hybrid_collections:
            if name not in existing:
                self.client.create_collection(
                    collection_name=name,
                    vectors_config={
                        "dense": models.VectorParams(size=dim, distance=models.Distance.COSINE),
                    },
                    sparse_vectors_config={
                        "sparse": models.SparseVectorParams(),
                    },
                )

        for name in (COLLECTION_OSCE, COLLECTION_EPISODIC_MEMORY):
            if name not in existing:
                self.client.create_collection(
                    collection_name=name,
                    vectors_config={
                        "dense": models.VectorParams(size=dim, distance=models.Distance.COSINE),
                    },
                )

        # Create keyword payload indexes for fast isolated filtering across the 3 exam tracks
        index_specs = {
            COLLECTION_KNOWLEDGE: ["exam_tracks", "sub_tracks", "subject", "source_authority", "owner_id", "doc_id"],
            COLLECTION_QUESTIONS: ["exam_tracks", "sub_tracks", "subject", "question_type", "faculty"],
            COLLECTION_SPOTTERS: ["exam_tracks", "sub_tracks", "subject", "modality"],
            COLLECTION_OSCE: ["exam_tracks", "sub_tracks", "subject", "station_type"],
            COLLECTION_EPISODIC_MEMORY: ["owner_id", "exam_track", "agent_id", "tag"],
        }
        for coll, fields in index_specs.items():
            for field in fields:
                try:
                    self.client.create_payload_index(
                        collection_name=coll,
                        field_name=field,
                        field_schema=models.PayloadSchemaType.KEYWORD,
                    )
                except Exception:
                    # Embedded mode or already indexed
                    pass

    def get_collection_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for name in (COLLECTION_KNOWLEDGE, COLLECTION_QUESTIONS, COLLECTION_SPOTTERS, COLLECTION_OSCE):
            try:
                info = self.client.get_collection(name)
                counts[name] = info.points_count or 0
            except Exception:
                counts[name] = 0
        return counts

    def upsert_hybrid_points(self, collection_name: str, items: List[Dict[str, Any]], text_field: str = "content") -> int:
        if not items:
            return 0
        points: List[models.PointStruct] = []
        for item in items:
            raw_id = item.get("id") or str(uuid.uuid4())
            point_id = deterministic_uuid(f"{collection_name}:{raw_id}")
            text = item.get("embed_text") or item.get(text_field) or ""
            dense_vec, (sp_idx, sp_val) = embedding_service.embed_hybrid(text)
            payload = {k: v for k, v in item.items() if k != "embed_text"}
            payload["item_id"] = raw_id
            points.append(
                models.PointStruct(
                    id=point_id,
                    vector={
                        "dense": dense_vec,
                        "sparse": models.SparseVector(indices=sp_idx, values=sp_val),
                    },
                    payload=payload,
                )
            )
        self.client.upsert(collection_name=collection_name, points=points, wait=True)
        return len(points)

    def upsert_dense_points(self, collection_name: str, items: List[Dict[str, Any]], text_field: str = "embed_text") -> int:
        if not items:
            return 0
        points: List[models.PointStruct] = []
        for item in items:
            raw_id = item.get("id") or str(uuid.uuid4())
            point_id = deterministic_uuid(f"{collection_name}:{raw_id}")
            text = item.get(text_field) or item.get("title") or ""
            dense_vec = embedding_service.embed_dense(text)
            payload = {k: v for k, v in item.items() if k != "embed_text"}
            payload["item_id"] = raw_id
            points.append(
                models.PointStruct(
                    id=point_id,
                    vector={"dense": dense_vec},
                    payload=payload,
                )
            )
        self.client.upsert(collection_name=collection_name, points=points, wait=True)
        return len(points)

    def build_filter(
        self,
        exam_track: Optional[str] = None,
        sub_track: Optional[str] = None,
        subject: Optional[str] = None,
        owner_ids: Optional[List[str]] = None,
        extra_match: Optional[Dict[str, Any]] = None,
    ) -> Optional[models.Filter]:
        must: List[models.Condition] = []
        if exam_track:
            must.append(models.FieldCondition(key="exam_tracks", match=models.MatchValue(value=exam_track)))
        if sub_track:
            must.append(models.FieldCondition(key="sub_tracks", match=models.MatchValue(value=sub_track)))
        if subject and subject.lower() != "all":
            must.append(models.FieldCondition(key="subject", match=models.MatchValue(value=subject)))
        if owner_ids:
            must.append(models.FieldCondition(key="owner_id", match=models.MatchAny(any=owner_ids)))
        if extra_match:
            for k, v in extra_match.items():
                if v is not None and v != "" and str(v).lower() != "all":
                    must.append(models.FieldCondition(key=k, match=models.MatchValue(value=v)))
        return models.Filter(must=must) if must else None

    def hybrid_search(
        self,
        collection_name: str,
        query_text: str,
        limit: int = 8,
        exam_track: Optional[str] = None,
        sub_track: Optional[str] = None,
        subject: Optional[str] = None,
        owner_ids: Optional[List[str]] = None,
        extra_match: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        dense_vec, (sp_idx, sp_val) = embedding_service.embed_hybrid(query_text)
        q_filter = self.build_filter(
            exam_track=exam_track,
            sub_track=sub_track,
            subject=subject,
            owner_ids=owner_ids,
            extra_match=extra_match,
        )
        prefetch_limit = max(limit * 3, 15)
        result = self.client.query_points(
            collection_name=collection_name,
            prefetch=[
                models.Prefetch(
                    query=dense_vec,
                    using="dense",
                    filter=q_filter,
                    limit=prefetch_limit,
                ),
                models.Prefetch(
                    query=models.SparseVector(indices=sp_idx, values=sp_val),
                    using="sparse",
                    filter=q_filter,
                    limit=prefetch_limit,
                ),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            with_payload=True,
        )
        hits: List[Dict[str, Any]] = []
        for pt in result.points:
            payload = dict(pt.payload or {})
            payload["_score"] = float(pt.score or 0.0)
            payload["_point_id"] = str(pt.id)
            hits.append(payload)
        return hits

    def scroll_items(
        self,
        collection_name: str,
        exam_track: Optional[str] = None,
        sub_track: Optional[str] = None,
        subject: Optional[str] = None,
        owner_ids: Optional[List[str]] = None,
        extra_match: Optional[Dict[str, Any]] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        q_filter = self.build_filter(
            exam_track=exam_track,
            sub_track=sub_track,
            subject=subject,
            owner_ids=owner_ids,
            extra_match=extra_match,
        )
        points, _ = self.client.scroll(
            collection_name=collection_name,
            scroll_filter=q_filter,
            limit=limit,
            with_payload=True,
            with_vectors=False,
        )
        return [dict(pt.payload or {}) for pt in points]

    def get_by_item_id(self, collection_name: str, item_id: str) -> Optional[Dict[str, Any]]:
        point_id = deterministic_uuid(f"{collection_name}:{item_id}")
        pts = self.client.retrieve(
            collection_name=collection_name,
            ids=[point_id],
            with_payload=True,
            with_vectors=False,
        )
        if not pts:
            return None
        return dict(pts[0].payload or {})

    def delete_by_doc_id(self, doc_id: str) -> None:
        self.client.delete(
            collection_name=COLLECTION_KNOWLEDGE,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[models.FieldCondition(key="doc_id", match=models.MatchValue(value=doc_id))]
                )
            ),
            wait=True,
        )

    def upsert_episodic_memory(
        self,
        memory_id: str,
        owner_id: str,
        exam_track: str,
        agent_id: str,
        tag: str,
        content: str,
        created_at: str,
    ) -> None:
        self.upsert_dense_points(
            COLLECTION_EPISODIC_MEMORY,
            [
                {
                    "id": memory_id,
                    "owner_id": owner_id,
                    "exam_track": exam_track,
                    "agent_id": agent_id,
                    "tag": tag,
                    "content": content,
                    "created_at": created_at,
                    "embed_text": f"{exam_track} | {agent_id} | {tag} | {content}",
                }
            ],
        )

    def recall_episodic_memory(
        self,
        owner_id: str,
        exam_track: str,
        query_text: str,
        limit: int = 6,
    ) -> List[Dict[str, Any]]:
        try:
            dense_vec = embedding_service.embed_dense(query_text)
            q_filter = models.Filter(
                must=[
                    models.FieldCondition(key="owner_id", match=models.MatchValue(value=owner_id)),
                    models.FieldCondition(key="exam_track", match=models.MatchValue(value=exam_track)),
                ]
            )
            result = self.client.query_points(
                collection_name=COLLECTION_EPISODIC_MEMORY,
                query=dense_vec,
                using="dense",
                query_filter=q_filter,
                limit=limit,
                with_payload=True,
            )
            return [dict(pt.payload or {}) for pt in result.points]
        except Exception:
            return []


qdrant_store = QdrantStore()
