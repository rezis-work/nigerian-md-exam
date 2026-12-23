"""
Corrective Hybrid Nigerian Medical RAG Workflow built with LangChain + LangGraph
with Smart Sol (gpt-6.2-sol-healthcare) / Luna (gpt-6-luna-healthcare) Routing,
Multi-Turn Memory, and Live Token Streaming.
"""
import re
from typing import Any, Dict, Generator, List, Optional, Tuple, TypedDict

from langgraph.graph import END, START, StateGraph

from app.services.langchain_components import (
    get_langchain_qdrant_store,
    invoke_lcel_text,
    select_model_for_task,
    stream_lcel_text,
)
from app.services.qdrant_store import COLLECTION_KNOWLEDGE, qdrant_store
from app.taxonomy import SOURCE_AUTHORITY_WEIGHTS, get_track

AUTHORITY_LABELS = {
    "fmoh_nstg": "FMOH Nigeria Standard Treatment Guidelines",
    "ncdc": "NCDC National Protocol",
    "who_imci": "WHO / Nigeria IMCI & Maternal Protocol",
    "mdcn_ethics": "MDCN Red Book & Ethics",
    "west_african_text": "West African Clinical Reference",
    "curated_note": "Curated Curriculum Note",
    "user_upload": "Personal Uploaded Note",
}

MEDICAL_ACRONYM_EXPANSIONS = {
    "sam": "Severe Acute Malnutrition kwashiorkor F-75 ReSoMal",
    "tld": "Tenofovir Lamivudine Dolutegravir HIV ART",
    "act": "Artemisinin-based Combination Therapy Artemether-Lumefantrine malaria",
    "mgso4": "Magnesium Sulfate Pritchard regimen eclampsia",
    "dka": "Diabetic Ketoacidosis ketogenesis Winter formula",
    "phc": "Primary Health Care Alma-Ata Nigeria",
    "scd": "Sickle Cell Disease HbSS vaso-occlusive crisis",
    "tip": "Typhoid Ileal Perforation peritonitis",
    "idsr": "Integrated Disease Surveillance Notification Officer DSNO Lassa",
    "stemi": "ST-Elevation Myocardial Infarction ECG",
    "g6pd": "Glucose-6-phosphate dehydrogenase NADPH Heinz bodies",
}


class MedicalRagState(TypedDict, total=False):
    question: str
    rewritten_query: str
    history: List[Dict[str, str]]
    exam_track: str
    sub_track: Optional[str]
    subject: Optional[str]
    user_id: str
    include_personal: bool
    limit: int
    preferred_tier: str  # "auto" | "sol" | "luna"
    selected_tier: str
    selected_model: str
    routing_reason: str
    broadened: bool
    raw_docs: List[Dict[str, Any]]
    ranked_docs: List[Dict[str, Any]]
    citations: List[Dict[str, Any]]
    nigeria_guideline_alerts: List[str]
    answer: str
    safety_notes: List[str]
    follow_up_suggestions: List[str]
    provider: str
    graph_trace: List[str]


def _append_trace(state: MedicalRagState, step: str) -> List[str]:
    return [*state.get("graph_trace", []), step]


def classify_and_rewrite(state: MedicalRagState) -> MedicalRagState:
    q = state["question"].strip()
    history = state.get("history") or []

    # Incorporate prior user topic for short follow-up questions ("what about in pregnancy?", "give me a mnemonic")
    context_prefix = ""
    if history and len(q.split()) <= 10:
        prior_users = [m.get("content", "") for m in history if m.get("role") == "user"]
        if prior_users:
            context_prefix = prior_users[-1][:140] + " — "

    combined_for_lookup = f"{context_prefix}{q}"
    tokens = re.findall(r"[a-zA-Z0-9]+", combined_for_lookup.lower())
    expansions: List[str] = []
    for tok in tokens:
        if tok in MEDICAL_ACRONYM_EXPANSIONS:
            expansions.append(MEDICAL_ACRONYM_EXPANSIONS[tok])

    rewritten = combined_for_lookup
    if expansions:
        rewritten = f"{combined_for_lookup} ({' ; '.join(dict.fromkeys(expansions))})"

    tier, model_name, reason = select_model_for_task(
        task_type="rag_chat",
        exam_track=state["exam_track"],
        sub_track=state.get("sub_track"),
        preferred_tier=state.get("preferred_tier", "auto"),
        question=combined_for_lookup,
    )

    return {
        "rewritten_query": rewritten,
        "selected_tier": tier,
        "selected_model": model_name,
        "routing_reason": reason,
        "broadened": False,
        "graph_trace": _append_trace(state, f"classify_and_route({tier.upper()})"),
    }


def _run_langchain_hybrid_search(
    query: str,
    exam_track: str,
    owner_ids: List[str],
    subject: Optional[str],
    limit: int,
) -> List[Dict[str, Any]]:
    store = get_langchain_qdrant_store(COLLECTION_KNOWLEDGE, content_payload_key="content", hybrid=True)
    q_filter = qdrant_store.build_filter(
        exam_track=exam_track,
        subject=subject,
        owner_ids=owner_ids,
    )
    docs_with_scores = store.similarity_search_with_score(
        query=query,
        k=max(limit * 2, 8),
        filter=q_filter,
    )
    results: List[Dict[str, Any]] = []
    for doc, score in docs_with_scores:
        meta = dict(doc.metadata or {})
        meta["content"] = doc.page_content
        meta["_score"] = float(score or 0.0)
        results.append(meta)
    return results


def hybrid_retrieve(state: MedicalRagState) -> MedicalRagState:
    owner_ids = ["global", state["user_id"]] if state.get("include_personal", True) else ["global"]
    raw_docs = _run_langchain_hybrid_search(
        query=state.get("rewritten_query") or state["question"],
        exam_track=state["exam_track"],
        owner_ids=owner_ids,
        subject=state.get("subject"),
        limit=state.get("limit", 5),
    )
    return {
        "raw_docs": raw_docs,
        "graph_trace": _append_trace(state, "hybrid_retrieve(langchain_qdrant)"),
    }


def broaden_retrieve(state: MedicalRagState) -> MedicalRagState:
    owner_ids = ["global", state["user_id"]] if state.get("include_personal", True) else ["global"]
    raw_docs = _run_langchain_hybrid_search(
        query=state.get("rewritten_query") or state["question"],
        exam_track=state["exam_track"],
        owner_ids=owner_ids,
        subject=None,
        limit=state.get("limit", 5),
    )
    return {
        "raw_docs": raw_docs,
        "broadened": True,
        "graph_trace": _append_trace(state, "broaden_retrieve(track_wide)"),
    }


def grade_and_rerank_nigeria(state: MedicalRagState) -> MedicalRagState:
    sub_track = state.get("sub_track")
    limit = state.get("limit", 5)
    ranked: List[Dict[str, Any]] = []

    for doc in state.get("raw_docs", []):
        base_score = float(doc.get("_score", 0.0))
        authority = doc.get("source_authority", "curated_note")
        weight = float(doc.get("nigeria_priority_score") or SOURCE_AUTHORITY_WEIGHTS.get(authority, 1.0))
        if sub_track and sub_track in (doc.get("sub_tracks") or []):
            weight *= 1.12
        doc["weighted_score"] = round(base_score * weight, 5)
        doc["authority_label"] = AUTHORITY_LABELS.get(authority, authority)
        ranked.append(doc)

    ranked.sort(key=lambda x: x["weighted_score"], reverse=True)
    top_docs = ranked[:limit]

    citations: List[Dict[str, Any]] = []
    alerts: List[str] = []
    for idx, h in enumerate(top_docs, start=1):
        content = h.get("content", "")
        citations.append(
            {
                "index": idx,
                "title": h.get("title", "Clinical Reference"),
                "subject": h.get("subject", "General"),
                "source_authority": h.get("source_authority", "curated_note"),
                "authority_label": h.get("authority_label", "Reference"),
                "source_citation": h.get("source_citation") or h.get("filename") or h.get("title"),
                "owner_id": h.get("owner_id", "global"),
                "snippet": content[:260] + ("..." if len(content) > 260 else ""),
                "score": h.get("weighted_score", 0.0),
            }
        )
        note = (h.get("nigeria_vs_international_note") or "").strip()
        if note and note not in alerts:
            alerts.append(note)

    return {
        "ranked_docs": top_docs,
        "citations": citations,
        "nigeria_guideline_alerts": alerts,
        "graph_trace": _append_trace(state, "grade_and_rerank_nigeria"),
    }


def check_retrieval_quality(state: MedicalRagState) -> str:
    has_docs = len(state.get("ranked_docs", [])) > 0
    has_narrow_subject = bool(state.get("subject")) and str(state.get("subject")).lower() != "all"
    if not has_docs and has_narrow_subject and not state.get("broadened", False):
        return "broaden_retrieve"
    return "synthesize_cited_answer"


def _build_synthesis_prompts(state: MedicalRagState) -> Tuple[str, str]:
    track_meta = get_track(state["exam_track"])
    docs = state.get("ranked_docs", [])
    citations = state.get("citations", [])
    history = state.get("history") or []

    context_blocks = []
    for idx, (doc, cite) in enumerate(zip(docs, citations), start=1):
        note = (doc.get("nigeria_vs_international_note") or "").strip()
        context_blocks.append(
            f"[{idx}] {cite['title']} ({cite['authority_label']} | Subject: {cite['subject']})\n"
            f"{doc.get('content', '')}\n"
            + (f"Nigeria vs. International Note: {note}\n" if note else "")
        )

    history_str = ""
    if history:
        recent = history[-6:]
        history_str = (
            "\nRecent Conversation Context:\n"
            + "\n".join(f"{m.get('role', 'user').upper()}: {m.get('content', '')[:350]}" for m in recent)
            + "\n"
        )

    system_prompt = (
        f"You are **MedPrep NG**, a specialist Nigerian medical exam tutor preparing candidates for the **{track_meta['name']}**.\n"
        "Strict Grounding & Clinical Completeness Rules:\n"
        "1. Answer STRICTLY from the Retrieved Qdrant Knowledge Context below — NEVER fabricate doses, protocols, or facts from outside memory.\n"
        "2. If the student asks about a specific uploaded handout, lecture note, or clinical topic that is NOT present in the Retrieved Context below, clearly state that this document or protocol is not found in their study library (do NOT answer from pretraining memory).\n"
        "3. Lead with a crisp **Direct Clinical Answer** (1–2 sentences), then include ALL specific drugs, exact doses, contraindications, triggers, and diagnostic confirmation steps present in the retrieved context, citing inline with `[1]`, `[2]`.\n"
        "4. Strictly prioritize Nigerian Federal Ministry of Health (FMOH), NCDC, WHO/IMCI, and MDCN protocols over conflicting Western guidelines.\n"
        "5. Use clean Markdown: short `###` section headings, concise bullet points, bold drug names & doses, compact Markdown tables where helpful, and end with one **Exam Clincher** bullet."
    )
    user_prompt = (
        f"{history_str}\nCurrent Student Question:\n{state['question']}\n\n"
        "Retrieved Qdrant Knowledge Context:\n" + "\n---\n".join(context_blocks)
    )
    return system_prompt, user_prompt


def _compute_safety_and_followups(state: MedicalRagState, answer_text: str) -> Tuple[List[str], List[str]]:
    text = (answer_text or "").lower()
    notes: List[str] = []

    if "eclampsia" in text and "magnesium" in text and "calcium gluconate" not in text:
        notes.append("Safety Reminder: Always keep 10 mL of 10% Calcium Gluconate IV ready as MgSO4 antidote.")
    if "severe acute malnutrition" in text or "kwashiorkor" in text:
        notes.append("Safety Reminder: Avoid routine IV fluids (unless in shock), frusemide, and Phase-1 iron in SAM.")
    if "rifampicin" in text and "dolutegravir" in text:
        notes.append("Safety Reminder: Double Dolutegravir to 50 mg twice daily when co-prescribed with Rifampicin.")

    top_subject = (state.get("citations") or [{}])[0].get("subject", "this topic")
    followups = [
        f"Quiz me with 2 high-yield {state['exam_track'].upper()} exam traps on {top_subject}",
        "Give me a crisp bedside mnemonic & exact dosing summary table",
        "How does Nigeria's FMOH guideline differ from UK/US guidelines here?",
    ]
    return notes, followups


def synthesize_cited_answer(state: MedicalRagState) -> MedicalRagState:
    track_meta = get_track(state["exam_track"])
    docs = state.get("ranked_docs", [])
    tier = state.get("selected_tier", "luna")
    model_name = state.get("selected_model", "local_rag")

    if not docs:
        return {
            "answer": (
                f"No indexed notes matched your query in the **{track_meta['name']}** knowledge base yet. "
                "Try rephrasing with clinical terms, broadening the subject filter, or uploading your school lecture PDFs."
            ),
            "provider": model_name,
            "graph_trace": _append_trace(state, "synthesize_cited_answer(empty)"),
        }

    system_prompt, user_prompt = _build_synthesis_prompts(state)
    llm_answer = invoke_lcel_text(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        tier=tier,
        model_override=model_name if tier != "local_rag" else None,
    )
    if llm_answer:
        return {
            "answer": llm_answer,
            "provider": model_name,
            "graph_trace": _append_trace(state, f"synthesize_cited_answer({model_name})"),
        }

    top = docs[0]
    lines = [
        f"### High-Yield Synthesis ({track_meta['short_name']})",
        f"Based on **{top.get('title')}** ({top.get('authority_label')}) [1]:",
        "",
        top.get("content", "").strip(),
    ]
    return {
        "answer": "\n".join(lines),
        "provider": "local_rag",
        "graph_trace": _append_trace(state, "synthesize_cited_answer(local_rag)"),
    }


def verify_clinical_safety(state: MedicalRagState) -> MedicalRagState:
    notes, followups = _compute_safety_and_followups(state, state.get("answer", ""))
    return {
        "safety_notes": notes,
        "follow_up_suggestions": followups,
        "graph_trace": _append_trace(state, "verify_clinical_safety"),
    }


def build_rag_graph():
    builder = StateGraph(MedicalRagState)
    builder.add_node("classify_and_rewrite", classify_and_rewrite)
    builder.add_node("hybrid_retrieve", hybrid_retrieve)
    builder.add_node("broaden_retrieve", broaden_retrieve)
    builder.add_node("grade_and_rerank_nigeria", grade_and_rerank_nigeria)
    builder.add_node("synthesize_cited_answer", synthesize_cited_answer)
    builder.add_node("verify_clinical_safety", verify_clinical_safety)

    builder.add_edge(START, "classify_and_rewrite")
    builder.add_edge("classify_and_rewrite", "hybrid_retrieve")
    builder.add_edge("hybrid_retrieve", "grade_and_rerank_nigeria")
    builder.add_conditional_edges(
        "grade_and_rerank_nigeria",
        check_retrieval_quality,
        {
            "broaden_retrieve": "broaden_retrieve",
            "synthesize_cited_answer": "synthesize_cited_answer",
        },
    )
    builder.add_edge("broaden_retrieve", "grade_and_rerank_nigeria")
    builder.add_edge("synthesize_cited_answer", "verify_clinical_safety")
    builder.add_edge("verify_clinical_safety", END)

    return builder.compile()


def build_retrieval_only_graph():
    """Sub-graph running retrieval + routing before live SSE token streaming."""
    builder = StateGraph(MedicalRagState)
    builder.add_node("classify_and_rewrite", classify_and_rewrite)
    builder.add_node("hybrid_retrieve", hybrid_retrieve)
    builder.add_node("broaden_retrieve", broaden_retrieve)
    builder.add_node("grade_and_rerank_nigeria", grade_and_rerank_nigeria)

    builder.add_edge(START, "classify_and_rewrite")
    builder.add_edge("classify_and_rewrite", "hybrid_retrieve")
    builder.add_edge("hybrid_retrieve", "grade_and_rerank_nigeria")
    builder.add_conditional_edges(
        "grade_and_rerank_nigeria",
        lambda st: "broaden_retrieve"
        if (
            len(st.get("ranked_docs", [])) == 0
            and bool(st.get("subject"))
            and str(st.get("subject")).lower() != "all"
            and not st.get("broadened", False)
        )
        else "__end__",
        {
            "broaden_retrieve": "broaden_retrieve",
            "__end__": END,
        },
    )
    builder.add_edge("broaden_retrieve", "grade_and_rerank_nigeria")
    return builder.compile()


rag_graph = build_rag_graph()
rag_retrieval_graph = build_retrieval_only_graph()


def stream_rag_events(payload: MedicalRagState) -> Generator[Dict[str, Any], None, None]:
    """
    Execute LangGraph retrieval + Sol/Luna routing, then stream tokens live from
    OpenAI Sol/Luna Healthcare via LangChain LCEL.
    """
    yield {"type": "status", "stage": "Consulting Nigerian clinical guidelines & curriculum..."}
    state: MedicalRagState = rag_retrieval_graph.invoke(payload)

    tier = state.get("selected_tier", "luna")
    model_name = state.get("selected_model", "local_rag")
    docs = state.get("ranked_docs", [])

    yield {
        "type": "meta",
        "selected_tier": tier,
        "selected_model": model_name,
        "routing_reason": state.get("routing_reason", ""),
        "rewritten_query": state.get("rewritten_query", payload["question"]),
        "citations": state.get("citations", []),
        "nigeria_guideline_alerts": state.get("nigeria_guideline_alerts", []),
        "graph_trace": state.get("graph_trace", []),
    }

    if not docs:
        track_meta = get_track(state["exam_track"])
        empty_msg = (
            f"No indexed notes matched your query in the **{track_meta['name']}** study library yet. "
            "Try rephrasing with clinical terms, broadening the subject filter, or uploading your school lecture notes."
        )
        yield {"type": "token", "content": empty_msg}
        yield {
            "type": "done",
            "safety_notes": [],
            "follow_up_suggestions": [],
            "graph_trace": [*state.get("graph_trace", []), "synthesize_cited_answer(empty)"],
            "provider": model_name,
        }
        return

    stage_label = (
        "Reasoning through clinical protocol (Deep Mode)..."
        if tier == "sol"
        else "Drafting concise clinical answer (Quick Mode)..."
    )
    yield {"type": "status", "stage": stage_label}
    system_prompt, user_prompt = _build_synthesis_prompts(state)
    full_chunks: List[str] = []

    if tier != "local_rag":
        try:
            for tok in stream_lcel_text(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                tier=tier,
                model_override=model_name,
            ):
                full_chunks.append(tok)
                yield {"type": "token", "content": tok}
        except Exception as exc:
            print(f"[RAG Stream] Fallback triggered: {exc}")

    if not full_chunks:
        top = docs[0]
        track_meta = get_track(state["exam_track"])
        fallback = f"### High-Yield Synthesis ({track_meta['short_name']})\nBased on **{top.get('title')}** ({top.get('authority_label')}) [1]:\n\n{top.get('content', '').strip()}"
        full_chunks.append(fallback)
        model_name = "local_rag"
        yield {"type": "token", "content": fallback}

    full_text = "".join(full_chunks)
    safety_notes, followups = _compute_safety_and_followups(state, full_text)
    final_trace = [
        *state.get("graph_trace", []),
        f"synthesize_cited_answer({model_name})",
        "verify_clinical_safety",
    ]
    yield {
        "type": "done",
        "safety_notes": safety_notes,
        "follow_up_suggestions": followups,
        "graph_trace": final_trace,
        "provider": model_name,
        "selected_tier": tier,
        "selected_model": model_name,
    }
