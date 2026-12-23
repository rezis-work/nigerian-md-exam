import re
from typing import Any, Dict, List

from app.graphs.assessment_graph import meq_grade_graph, spotter_grade_graph
from app.graphs.osce_graph import osce_grade_graph, osce_turn_graph


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def generate_osce_reply(
    station: Dict[str, Any],
    transcript: List[Dict[str, str]],
    candidate_message: str,
    user_id: str = "global",
) -> str:
    out = osce_turn_graph.invoke(
        {
            "station": station,
            "transcript": transcript,
            "candidate_message": candidate_message,
            "user_id": user_id,
        }
    )
    return out.get("ai_reply", "Please continue, doctor.")


def grade_osce_session(
    station: Dict[str, Any],
    transcript: List[Dict[str, str]],
    user_id: str,
) -> Dict[str, Any]:
    out = osce_grade_graph.invoke(
        {
            "station": station,
            "transcript": transcript,
            "user_id": user_id,
        }
    )
    return out["scorecard"]


def grade_meq_submission(
    case: Dict[str, Any],
    answers: Dict[str, str],
    user_id: str,
) -> Dict[str, Any]:
    out = meq_grade_graph.invoke(
        {
            "case": case,
            "answers": answers,
            "user_id": user_id,
        }
    )
    return out["final_result"]


def grade_spotter_answer(spotter: Dict[str, Any], student_answer: str) -> Dict[str, Any]:
    out = spotter_grade_graph.invoke(
        {
            "spotter": spotter,
            "student_answer": student_answer,
        }
    )
    return out["result"]
