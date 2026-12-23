import json
import re
from typing import Any, Dict, Generator, List, Optional, Tuple

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_qdrant.sparse_embeddings import SparseEmbeddings, SparseVector

from app.config import get_settings
from app.services.embeddings import compute_sparse_vector, _local_dense_embedding
from app.services.qdrant_store import qdrant_store

COMPLEX_CLINICAL_SIGNALS = (
    "differential", "compare", "contrast", "mechanism", "pathophysiology",
    "regimen", "dosage", "calculate", "winter", "anion gap", "interaction",
    "contraindicated", "management", "protocol", "toxicity", "antidote",
    "emergency", "complication", "trimester", "co-infection", "partograph",
    "eclampsia", "sepsis", "shock", "resuscitation", "staging", "classify",
)


def select_model_for_task(
    task_type: str,
    exam_track: str = "mdcn",
    sub_track: Optional[str] = None,
    preferred_tier: str = "auto",
    question: str = "",
) -> Tuple[str, str, str]:
    """
    Intelligently route between OpenAI Sol (deep clinical reasoning) and Luna (fast/high-throughput)
    based on task complexity, exam level, and user preference.
    Returns: (tier: "sol" | "luna" | "local_rag", model_name, routing_reason)
    """
    settings = get_settings()
    provider = settings.resolved_ai_provider
    if provider == "local_rag":
        return "local_rag", "local_rag", "Local Qdrant RAG fallback"

    if provider == "gemini":
        return "sol", settings.gemini_chat_model, "Gemini configured"

    sol_model = settings.openai_sol_model
    luna_model = settings.openai_luna_model

    if preferred_tier == "sol":
        return "sol", sol_model, "User selected Deep Reasoning (Sol)"
    if preferred_tier == "luna":
        return "luna", luna_model, "User selected Fast Mode (Luna)"

    # High-stakes grading, safety auditing, viva probing & MEQ evaluation -> SOL
    if task_type in ("osce_safety_audit", "osce_rubric_grade", "meq_grade", "examiner_viva"):
        return "sol", sol_model, f"High-stakes clinical evaluation ({task_type}) -> Sol"

    # Real-time low-latency interactive patient turns -> LUNA
    if task_type in ("osce_patient_turn", "query_rewrite"):
        return "luna", luna_model, f"Real-time low-latency dialogue ({task_type}) -> Luna"

    # RAG Chat & MCQ Explanation: dynamic routing based on exam level + question complexity
    q_low = (question or "").lower()
    word_count = len(q_low.split())
    has_complex_signal = any(sig in q_low for sig in COMPLEX_CLINICAL_SIGNALS)

    if exam_track == "primaries":
        # Postgraduate Residency Primaries (WACS/WACP/NPMCN) require deep applied basic sciences
        if has_complex_signal or word_count >= 12:
            return "sol", sol_model, "Postgraduate Residency Primary deep reasoning -> Sol"
        return "luna", luna_model, "Quick Residency Primary recall -> Luna"

    if exam_track == "mdcn" or sub_track == "mbbs_final":
        # Licensing / Final MB clinical management & safety traps -> Sol; quick lookups -> Luna
        if has_complex_signal or word_count >= 14:
            return "sol", sol_model, "Clinical management & Nigerian guideline synthesis -> Sol"
        return "luna", luna_model, "Fast clinical lookup -> Luna"

    # 2nd MB / 3rd MB: Luna for quick definitions/mnemonics, Sol for complex mechanisms/compare
    if has_complex_signal and word_count >= 12:
        return "sol", sol_model, "Complex basic-science mechanism/comparison -> Sol"
    return "luna", luna_model, "Fast 2nd/3rd MB concept recall -> Luna"


class MedPrepDenseEmbeddings(Embeddings):
    """LangChain Embeddings backed by OpenAI text-embedding-3-small / Gemini or local 768d fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._provider_embedder: Optional[Embeddings] = None
        provider = self.settings.resolved_ai_provider
        if provider == "openai" and self.settings.openai_api_key:
            try:
                from langchain_openai import OpenAIEmbeddings

                self._provider_embedder = OpenAIEmbeddings(
                    model=self.settings.openai_embed_model,
                    api_key=self.settings.openai_api_key,
                    dimensions=self.settings.dense_vector_dim,
                )
            except Exception:
                self._provider_embedder = None
        elif provider == "gemini" and self.settings.google_api_key:
            try:
                from langchain_google_genai import GoogleGenerativeAIEmbeddings

                self._provider_embedder = GoogleGenerativeAIEmbeddings(
                    model=f"models/{self.settings.gemini_embed_model}"
                    if not self.settings.gemini_embed_model.startswith("models/")
                    else self.settings.gemini_embed_model,
                    google_api_key=self.settings.google_api_key,
                )
            except Exception:
                self._provider_embedder = None

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if self._provider_embedder is not None:
            try:
                vecs = self._provider_embedder.embed_documents(texts)
                if vecs and len(vecs[0]) == self.settings.dense_vector_dim:
                    return vecs
            except Exception:
                pass
        return [_local_dense_embedding(t, self.settings.dense_vector_dim) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        if self._provider_embedder is not None:
            try:
                vec = self._provider_embedder.embed_query(text)
                if len(vec) == self.settings.dense_vector_dim:
                    return vec
            except Exception:
                pass
        return _local_dense_embedding(text, self.settings.dense_vector_dim)


class MedPrepSparseEmbeddings(SparseEmbeddings):
    """LangChain Qdrant SparseEmbeddings encoding medical unigrams & clinical bigrams."""

    def embed_documents(self, texts: List[str]) -> List[SparseVector]:
        out: List[SparseVector] = []
        for t in texts:
            idx, vals = compute_sparse_vector(t)
            out.append(SparseVector(indices=idx, values=vals))
        return out

    def embed_query(self, text: str) -> SparseVector:
        idx, vals = compute_sparse_vector(text)
        return SparseVector(indices=idx, values=vals)


class MedPrepQdrantVectorStore(QdrantVectorStore):
    """
    LangChain QdrantVectorStore subclass supporting top-level Qdrant payload indexes
    (exam_tracks, sub_tracks, subject, owner_id, source_authority) seamlessly.
    """

    @classmethod
    def _document_from_point(
        cls,
        scored_point: Any,
        collection_name: str,
        content_payload_key: str,
        metadata_payload_key: str,
    ) -> Document:
        payload = dict(scored_point.payload or {})
        nested = payload.get(metadata_payload_key)
        if isinstance(nested, dict) and nested:
            metadata = {**payload, **nested}
        else:
            metadata = {k: v for k, v in payload.items() if k != content_payload_key}
        metadata["_id"] = scored_point.id
        metadata["_collection_name"] = collection_name
        return Document(
            page_content=payload.get(content_payload_key, ""),
            metadata=metadata,
        )


dense_embeddings = MedPrepDenseEmbeddings()
sparse_embeddings = MedPrepSparseEmbeddings()


def get_langchain_qdrant_store(
    collection_name: str,
    content_payload_key: str = "content",
    hybrid: bool = True,
) -> MedPrepQdrantVectorStore:
    if hybrid:
        return MedPrepQdrantVectorStore(
            client=qdrant_store.client,
            collection_name=collection_name,
            embedding=dense_embeddings,
            sparse_embedding=sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID,
            vector_name="dense",
            sparse_vector_name="sparse",
            content_payload_key=content_payload_key,
        )
    return MedPrepQdrantVectorStore(
        client=qdrant_store.client,
        collection_name=collection_name,
        embedding=dense_embeddings,
        retrieval_mode=RetrievalMode.DENSE,
        vector_name="dense",
        content_payload_key=content_payload_key,
    )


def get_chat_model(tier: str = "luna", model_override: Optional[str] = None) -> Optional[BaseChatModel]:
    """Return a LangChain BaseChatModel configured for OpenAI Sol/Luna or Gemini."""
    settings = get_settings()
    provider = settings.resolved_ai_provider

    if provider == "openai" and settings.openai_api_key:
        try:
            from langchain_openai import ChatOpenAI

            model_name = model_override or (
                settings.openai_sol_model if tier == "sol" else settings.openai_luna_model
            )
            # GPT-6 Sol/Luna models manage internal reasoning cleanly without overriding temperature
            return ChatOpenAI(
                model=model_name,
                api_key=settings.openai_api_key,
                timeout=45,
            )
        except Exception as exc:
            print(f"[LangChain] OpenAI chat model init fallback: {exc}")

    if provider == "gemini" and settings.google_api_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI

            return ChatGoogleGenerativeAI(
                model=model_override or settings.gemini_chat_model,
                google_api_key=settings.google_api_key,
                temperature=0.2,
            )
        except Exception as exc:
            print(f"[LangChain] Gemini chat model init fallback: {exc}")

    return None


def invoke_lcel_text(
    system_prompt: str,
    user_prompt: str,
    tier: str = "luna",
    model_override: Optional[str] = None,
) -> Optional[str]:
    """Execute a LangChain LCEL chain: ChatPromptTemplate | BaseChatModel | StrOutputParser."""
    llm = get_chat_model(tier=tier, model_override=model_override)
    if llm is None:
        return None
    try:
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "{sys_msg}"),
                ("human", "{human_msg}"),
            ]
        )
        chain = prompt | llm | StrOutputParser()
        result = chain.invoke({"sys_msg": system_prompt, "human_msg": user_prompt})
        return result.strip() if result else None
    except Exception as exc:
        print(f"[LangChain LCEL] Fallback triggered ({tier}): {exc}")
        return None


def stream_lcel_text(
    system_prompt: str,
    user_prompt: str,
    tier: str = "luna",
    model_override: Optional[str] = None,
) -> Generator[str, None, None]:
    """Stream tokens live through LangChain LCEL."""
    llm = get_chat_model(tier=tier, model_override=model_override)
    if llm is None:
        return
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "{sys_msg}"),
            ("human", "{human_msg}"),
        ]
    )
    chain = prompt | llm | StrOutputParser()
    for chunk in chain.stream({"sys_msg": system_prompt, "human_msg": user_prompt}):
        if chunk:
            yield chunk


def invoke_lcel_json(
    system_prompt: str,
    user_prompt: str,
    tier: str = "sol",
    model_override: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    raw = invoke_lcel_text(
        system_prompt=system_prompt + "\nRespond with ONLY valid JSON (no markdown fences).",
        user_prompt=user_prompt,
        tier=tier,
        model_override=model_override,
    )
    if not raw:
        return None
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
    return None
