from typing import Any, Dict, Generator, List, Optional

from app.graphs.assessment_graph import mcq_explain_graph
from app.graphs.rag_graph import rag_graph, stream_rag_events


def answer_with_rag(
    question: str,
    exam_track: str,
    user_id: str,
    sub_track: Optional[str] = None,
    subject: Optional[str] = None,
    include_personal: bool = True,
    history: Optional[List[Dict[str, str]]] = None,
    model_tier: str = "auto",
) -> Dict[str, Any]:
    out = rag_graph.invoke(
        {
            "question": question,
            "exam_track": exam_track,
            "sub_track": sub_track,
            "subject": subject,
            "user_id": user_id,
            "include_personal": include_personal,
            "history": history or [],
            "preferred_tier": model_tier,
            "limit": 5,
        }
    )
    return {
        "answer": out.get("answer", ""),
        "citations": out.get("citations", []),
        "retrieved_contexts": [
            {
                "index": idx,
                "title": d.get("title", ""),
                "source_authority": d.get("source_authority", ""),
                "owner_id": d.get("owner_id", "global"),
                "content": d.get("content", ""),
                "nigeria_vs_international_note": d.get("nigeria_vs_international_note", ""),
            }
            for idx, d in enumerate(out.get("ranked_docs", []), start=1)
        ],
        "nigeria_guideline_alerts": out.get("nigeria_guideline_alerts", []),
        "safety_notes": out.get("safety_notes", []),
        "follow_up_suggestions": out.get("follow_up_suggestions", []),
        "rewritten_query": out.get("rewritten_query", question),
        "selected_tier": out.get("selected_tier", "luna"),
        "selected_model": out.get("selected_model", out.get("provider", "local_rag")),
        "routing_reason": out.get("routing_reason", ""),
        "provider": out.get("provider", "local_rag"),
        "orchestrator": "langchain+langgraph",
        "graph_trace": out.get("graph_trace", []),
    }


def stream_answer_with_rag(
    question: str,
    exam_track: str,
    user_id: str,
    sub_track: Optional[str] = None,
    subject: Optional[str] = None,
    include_personal: bool = True,
    history: Optional[List[Dict[str, str]]] = None,
    model_tier: str = "auto",
) -> Generator[Dict[str, Any], None, None]:
    return stream_rag_events(
        {
            "question": question,
            "exam_track": exam_track,
            "sub_track": sub_track,
            "subject": subject,
            "user_id": user_id,
            "include_personal": include_personal,
            "history": history or [],
            "preferred_tier": model_tier,
            "limit": 5,
        }
    )


def explain_mcq_with_rag(question: Dict[str, Any], chosen_index: Optional[int], user_id: str) -> Dict[str, Any]:
    out = mcq_explain_graph.invoke(
        {
            "question": question,
            "chosen_index": chosen_index,
            "user_id": user_id,
        }
    )
    return {
        "explanation": out.get("explanation", ""),
        "citations": out.get("citations", []),
        "nigeria_guideline_alerts": out.get("nigeria_guideline_alerts", []),
        "model_used": out.get("model_used", "local_rag"),
        "orchestrator": "langchain+langgraph",
        "graph_trace": out.get("graph_trace", []),
    }
