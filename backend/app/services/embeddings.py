import hashlib
import math
import re
from collections import Counter
from typing import Dict, List, Tuple

from app.config import get_settings

TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9\-\+\/]*")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "been", "being", "into", "onto", "over", "under",
    "about", "above", "below", "between", "through", "during", "before", "after",
    "what", "which", "who", "whom", "whose", "where", "when", "why", "how",
    "can", "could", "should", "would", "may", "might", "must", "shall", "will",
    "not", "but", "all", "any", "both", "each", "few", "more", "most", "other",
    "some", "such", "only", "own", "same", "than", "too", "very", "just", "also",
}
SPARSE_VOCAB_SIZE = 262144  # 2^18


def tokenize(text: str) -> List[str]:
    tokens = [m.group(0).lower() for m in TOKEN_RE.finditer(text or "")]
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def compute_sparse_vector(text: str) -> Tuple[List[int], List[float]]:
    """Compute a BM25-like sublinear TF sparse vector (indices, values) for Qdrant."""
    tokens = tokenize(text)
    if not tokens:
        return [1], [1.0]

    # Include unigrams and clinical bigrams (e.g., "severe malaria", "magnesium sulfate")
    terms: List[str] = list(tokens)
    for i in range(len(tokens) - 1):
        terms.append(f"{tokens[i]}_{tokens[i + 1]}")

    counts = Counter(terms)
    bucket_weights: Dict[int, float] = {}
    for term, freq in counts.items():
        digest = hashlib.blake2b(term.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest, "little") % SPARSE_VOCAB_SIZE
        # Sublinear TF weighting; boost exact clinical acronyms/numbers slightly
        weight = 1.0 + math.log(freq)
        if "_" in term:
            weight *= 1.15
        if any(ch.isdigit() for ch in term):
            weight *= 1.1
        bucket_weights[idx] = bucket_weights.get(idx, 0.0) + weight

    # L2 normalize
    norm = math.sqrt(sum(v * v for v in bucket_weights.values())) or 1.0
    sorted_items = sorted(bucket_weights.items())
    indices = [k for k, _ in sorted_items]
    values = [round(v / norm, 6) for _, v in sorted_items]
    return indices, values


def _local_dense_embedding(text: str, dim: int = 768) -> List[float]:
    """
    Deterministic signed random-projection dense embedding over words, bigrams,
    and character 3/4-grams so medical stems (e.g. 'artemether'/'artemisinin',
    'preeclampsia'/'eclampsia', 'nephrotic'/'nephritis') share cosine similarity
    even without external API keys.
    """
    vec = [0.0] * dim
    tokens = tokenize(text)
    if not tokens:
        vec[0] = 1.0
        return vec

    features: Counter[str] = Counter()
    for tok in tokens:
        features[f"w:{tok}"] += 2.0
        if len(tok) >= 4:
            padded = f"<{tok}>"
            for n in (3, 4):
                for i in range(len(padded) - n + 1):
                    features[f"c:{padded[i:i+n]}"] += 0.45
    for i in range(len(tokens) - 1):
        features[f"b:{tokens[i]}_{tokens[i+1]}"] += 1.6

    for feat, weight in features.items():
        h = hashlib.blake2b(feat.encode("utf-8"), digest_size=16).digest()
        # Project each feature into 3 buckets for denser collision resistance
        for offset in (0, 4, 8):
            raw = int.from_bytes(h[offset : offset + 4], "little")
            idx = raw % dim
            sign = 1.0 if ((raw >> 31) & 1) == 0 else -1.0
            vec[idx] += sign * weight

    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


class EmbeddingService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def embed_dense(self, text: str) -> List[float]:
        provider = self.settings.resolved_ai_provider
        dim = self.settings.dense_vector_dim
        clean_text = (text or "").strip()
        if not clean_text:
            return _local_dense_embedding("empty", dim)

        if provider == "gemini" and self.settings.google_api_key:
            try:
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=self.settings.google_api_key)
                resp = client.models.embed_content(
                    model=self.settings.gemini_embed_model,
                    contents=clean_text[:8000],
                    config=types.EmbedContentConfig(output_dimensionality=dim),
                )
                values = list(resp.embeddings[0].values)
                if len(values) == dim:
                    return values
            except Exception:
                pass

        if provider == "openai" and self.settings.openai_api_key:
            try:
                from openai import OpenAI

                client = OpenAI(api_key=self.settings.openai_api_key)
                resp = client.embeddings.create(
                    model=self.settings.openai_embed_model,
                    input=clean_text[:8000],
                    dimensions=dim,
                )
                values = list(resp.data[0].embedding)
                if len(values) == dim:
                    return values
            except Exception:
                pass

        return _local_dense_embedding(clean_text, dim)

    def embed_hybrid(self, text: str) -> Tuple[List[float], Tuple[List[int], List[float]]]:
        return self.embed_dense(text), compute_sparse_vector(text)


embedding_service = EmbeddingService()
