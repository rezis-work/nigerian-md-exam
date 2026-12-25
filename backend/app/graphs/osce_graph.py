"""
Stateful AI OSCE & External Examiner Viva Workflows built with LangChain + LangGraph
with Smart Sol / Luna Model Routing:
  - Standardized Patient live turn  -> Luna (gpt-6-luna-healthcare) for fast conversational feel
  - External Examiner Viva turn     -> Sol  (gpt-6.2-sol-healthcare) for sharp professor probing
  - OSCE Rubric Grading             -> Sol  (gpt-6.2-sol-healthcare)
  - Independent Critical Safety     -> Sol  (gpt-6.2-sol-healthcare)
"""
import re
from typing import Any, Dict, List, TypedDict

from langgraph.graph import END, START, StateGraph

from app.graphs.rag_graph import rag_retrieval_graph
from app.services.langchain_components import (
    invoke_lcel_json,
    invoke_lcel_text,
    select_model_for_task,
)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _keyword_hit(text: str, keywords: List[str]) -> bool:
    hay = _norm(text)
    return any(_norm(kw) in hay for kw in keywords)


def get_station_rubric(station: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize both legacy `rubric_checklist` and compact `checklist` station schemas."""
    if station.get("rubric_checklist"):
        return list(station["rubric_checklist"])
    raw = station.get("checklist") or []
    out: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw):
        out.append(
            {
                "id": item.get("id") or f"c{idx + 1}",
                "domain": item.get("domain") or ("Patient Safety" if item.get("critical_safety") else "Clinical Skills"),
                "criterion": item.get("criterion") or item.get("item") or "",
                "points": int(item.get("points") or item.get("weight") or 2),
                "keywords": item.get("keywords") or [],
                "critical_safety": bool(item.get("critical_safety", False)),
            }
        )
    return out


def get_station_safety_flags(station: Dict[str, Any]) -> List[Dict[str, Any]]:
    if station.get("critical_safety_flags"):
        return list(station["critical_safety_flags"])
    flags: List[Dict[str, Any]] = []
    for item in station.get("checklist") or []:
        if item.get("critical_safety"):
            flags.append(
                {
                    "id": f"safety-{item.get('id', len(flags) + 1)}",
                    "description": item.get("item") or item.get("criterion") or "Critical safety step",
                    "fail_if_missing": True,
                    "required_keywords": item.get("keywords") or [],
                }
            )
    return flags


def get_station_persona(station: Dict[str, Any]) -> str:
    return station.get("ai_persona_prompt") or station.get("patient_persona") or ""


class OsceTurnState(TypedDict, total=False):
    station: Dict[str, Any]
    transcript: List[Dict[str, str]]
    candidate_message: str
    user_id: str
    clinical_context: str
    uncovered_domains: List[str]
    ai_reply: str
    model_used: str
    graph_trace: List[str]


def retrieve_clinical_context(state: OsceTurnState) -> OsceTurnState:
    station = state["station"]
    tracks = station.get("exam_tracks") or ["mdcn"]
    rag_out = rag_retrieval_graph.invoke(
        {
            "question": f"{station.get('subject', '')} {station.get('title', '')}",
            "exam_track": tracks[0],
            "user_id": state.get("user_id", "global"),
            "subject": station.get("subject"),
            "include_personal": False,
            "limit": 2,
        }
    )
    snippets = [c.get("snippet", "") for c in rag_out.get("citations", [])]
    return {
        "clinical_context": "\n".join(snippets),
        "graph_trace": [*state.get("graph_trace", []), "retrieve_clinical_context(qdrant)"],
    }


def analyze_candidate_progress(state: OsceTurnState) -> OsceTurnState:
    station = state["station"]
    candidate_text = (
        "\n".join(m["text"] for m in state.get("transcript", []) if m.get("sender") == "candidate")
        + "\n"
        + state.get("candidate_message", "")
    )
    uncovered: List[str] = []
    for item in get_station_rubric(station):
        kws = item.get("keywords", [])
        if kws and not _keyword_hit(candidate_text, kws):
            uncovered.append(f"{item['domain']}: {item['criterion']}")

    return {
        "uncovered_domains": uncovered[:3],
        "graph_trace": [*state.get("graph_trace", []), "analyze_candidate_progress"],
    }


def roleplay_respond(state: OsceTurnState) -> OsceTurnState:
    station = state["station"]
    transcript = state.get("transcript", [])
    candidate_message = state["candidate_message"]
    role = station.get("ai_role", "Standardized Patient")
    persona = get_station_persona(station)
    uncovered = state.get("uncovered_domains", [])

    is_examiner = "examiner" in role.lower()
    task_type = "examiner_viva" if is_examiner else "osce_patient_turn"
    tier, model_name, _ = select_model_for_task(
        task_type=task_type,
        exam_track=(station.get("exam_tracks") or ["mdcn"])[0],
    )

    history_str = "\n".join(f"{m['sender'].upper()}: {m['text']}" for m in transcript[-12:])
    examiner_hint = (
        f"\nCandidate has NOT yet addressed these rubric items (probe one next if natural): {uncovered}"
        if (is_examiner and uncovered)
        else ""
    )

    system_prompt = (
        f"You are roleplaying as a **{role}** in a Nigerian medical exam OSCE/Viva station.\n"
        f"Station: {station.get('title')} ({station.get('subject')})\n"
        f"Persona & Script:\n{persona}\n"
        f"Verified Nigerian Clinical Context:\n{state.get('clinical_context', '')}"
        f"{examiner_hint}\n\n"
        "Rules:\n"
        "- Stay strictly in character with realistic Nigerian clinical context (concise 1–3 sentences).\n"
        "- As a Standardized Patient, ONLY reveal information asked by the candidate; never volunteer the diagnosis.\n"
        "- As an External Examiner, briefly acknowledge accuracy and ask the next targeted clinical probe."
    )
    reply = invoke_lcel_text(
        system_prompt=system_prompt,
        user_prompt=f"Conversation so far:\n{history_str}\n\nCANDIDATE: {candidate_message}\n\nReply as {role}:",
        tier=tier,
        model_override=model_name if tier != "local_rag" else None,
    )

    if not reply:
        cues: List[Dict[str, Any]] = station.get("script_cues", [])
        msg = _norm(candidate_message)
        matched = [cue["response"] for cue in cues if any(_norm(t) in msg for t in cue.get("triggers", []))]
        if matched:
            reply = " ".join(matched[:2])
        else:
            turn_num = len([m for m in transcript if m.get("sender") == "candidate"])
            defaults = station.get("default_replies") or [
                "Thank you, doctor. Could you clarify what specific question or examination step you want to check next?",
                "I understand, doctor. What else would you like to ask me or explain about my diagnosis and management?",
            ]
            reply = defaults[turn_num % len(defaults)]
        model_name = "local_rag"

    return {
        "ai_reply": reply,
        "model_used": model_name,
        "graph_trace": [*state.get("graph_trace", []), f"roleplay_respond({model_name})"],
    }


def _build_osce_turn_graph():
    g = StateGraph(OsceTurnState)
    g.add_node("retrieve_clinical_context", retrieve_clinical_context)
    g.add_node("analyze_candidate_progress", analyze_candidate_progress)
    g.add_node("roleplay_respond", roleplay_respond)
    g.add_edge(START, "retrieve_clinical_context")
    g.add_edge("retrieve_clinical_context", "analyze_candidate_progress")
    g.add_edge("analyze_candidate_progress", "roleplay_respond")
    g.add_edge("roleplay_respond", END)
    return g.compile()


class OsceGradeState(TypedDict, total=False):
    station: Dict[str, Any]
    transcript: List[Dict[str, str]]
    user_id: str
    met_map: Dict[str, Dict[str, Any]]
    viol_map: Dict[str, Dict[str, Any]]
    examiner_feedback: str
    strengths: List[str]
    top_improvements: List[str]
    communication_rating: str
    next_study_action: str
    model_used: str
    scorecard: Dict[str, Any]
    graph_trace: List[str]


def evaluate_rubric_checklist(state: OsceGradeState) -> OsceGradeState:
    station = state["station"]
    transcript = state.get("transcript", [])
    rubric = get_station_rubric(station)
    candidate_text = "\n".join(m["text"] for m in transcript if m.get("sender") == "candidate")

    tier, model_name, _ = select_model_for_task("osce_rubric_grade")
    met_map: Dict[str, Dict[str, Any]] = {}
    feedback = ""
    strengths: List[str] = []
    improvements: List[str] = []
    communication_rating = "Developing"
    next_study_action = ""

    if candidate_text.strip() and tier != "local_rag":
        rubric_desc = "\n".join(
            f"- {r['id']} ({r['domain']}, {r['points']} pts): {r['criterion']}" for r in rubric
        )
        full_dialog = "\n".join(f"{m['sender'].upper()}: {m['text']}" for m in transcript)
        llm_res = invoke_lcel_json(
            system_prompt=(
                "You are a senior MDCN / Nigerian Teaching Hospital External Examiner grading a live OSCE/Viva station. "
                "Mark each criterion met ONLY if the CANDIDATE actually stated, asked, or performed it. "
                "Provide warm, rigorous, actionable Nigerian clinical feedback highlighting exact strengths, concrete improvements "
                "(including better bedside phrasing or FMOH/NCDC protocol steps), communication structure, and one focused next study action."
            ),
            user_prompt=(
                f"Station: {station.get('title')} ({station.get('subject')} — {station.get('station_type', 'OSCE')})\n"
                f"Checklist:\n{rubric_desc}\n\n"
                f"Transcript:\n{full_dialog}\n\n"
                'Return JSON: {"checklist_results":[{"id":"...","met":true/false,"evidence":"brief quote or reason"}],'
                '"examiner_feedback":"3-4 concise sentences of high-yield examiner debrief",'
                '"strengths":["2-4 specific things candidate did well"],'
                '"top_improvements":["3-4 concrete actionable clinical or communication improvements"],'
                '"communication_rating":"Strong | Developing | Needs Structure",'
                '"next_study_action":"One specific next drill or guideline topic to study"}'
            ),
            tier=tier,
            model_override=model_name,
        )
        if llm_res and isinstance(llm_res.get("checklist_results"), list):
            for item in llm_res["checklist_results"]:
                met_map[item["id"]] = item
            feedback = llm_res.get("examiner_feedback", "")
            strengths = [str(s) for s in (llm_res.get("strengths") or []) if str(s).strip()][:5]
            improvements = [str(i) for i in (llm_res.get("top_improvements") or []) if str(i).strip()][:5]
            communication_rating = str(llm_res.get("communication_rating") or "Developing")
            next_study_action = str(llm_res.get("next_study_action") or "")

    if not met_map:
        for r in rubric:
            kws = r.get("keywords", [])
            met = _keyword_hit(candidate_text, kws) if kws else False
            met_map[r["id"]] = {
                "id": r["id"],
                "met": met,
                "evidence": "Addressed during station" if met else "Not explicitly elicited or stated",
            }
        met_items = [r["criterion"] for r in rubric if met_map[r["id"]]["met"]]
        missed = [r["criterion"] for r in rubric if not met_map[r["id"]]["met"]]
        feedback = (
            "Good structured approach aligned with Nigerian OSCE expectations."
            if len(missed) <= len(rubric) // 3
            else "Your clerking/management missed several key checklist domains expected by MDCN & External Examiners."
        )
        strengths = met_items[:3] or ["Initiated patient consultation politely."]
        improvements = missed[:4] or ["Maintain crisp time management within the 5-minute bell."]
        communication_rating = "Strong" if len(missed) <= max(1, len(rubric) // 4) else "Developing"
        next_study_action = f"Review {station.get('subject', 'this clinical topic')} FMOH/NCDC checklist and retry this 5-minute station."
        model_name = "local_rag"

    if not strengths:
        met_items = [r["criterion"] for r in rubric if met_map.get(r["id"], {}).get("met")]
        strengths = met_items[:3] or ["Maintained engagement with the simulated patient throughout the station."]
    if not next_study_action:
        next_study_action = f"Practice one targeted {station.get('subject', 'OSCE')} CBT drill and re-run this station to lock in missed safety steps."

    return {
        "met_map": met_map,
        "examiner_feedback": feedback,
        "strengths": strengths,
        "top_improvements": improvements,
        "communication_rating": communication_rating,
        "next_study_action": next_study_action,
        "model_used": model_name,
        "graph_trace": [*state.get("graph_trace", []), f"evaluate_rubric_checklist({model_name})"],
    }


def audit_critical_safety(state: OsceGradeState) -> OsceGradeState:
    station = state["station"]
    transcript = state.get("transcript", [])
    safety_flags = get_station_safety_flags(station)
    candidate_text = "\n".join(m["text"] for m in transcript if m.get("sender") == "candidate")

    tier, model_name, _ = select_model_for_task("osce_safety_audit")
    viol_map: Dict[str, Dict[str, Any]] = {}

    if candidate_text.strip() and safety_flags and tier != "local_rag":
        safety_desc = "\n".join(
            f"- {s['id']}: {s['description']} (fail_if_missing={s.get('fail_if_missing', True)})" for s in safety_flags
        )
        llm_res = invoke_lcel_json(
            system_prompt=(
                "You are an independent MDCN Patient Safety Auditor. Check strictly whether the candidate "
                "triggered any critical safety failure (omitting a mandatory lifesaving step or proposing a dangerous drug/action)."
            ),
            user_prompt=(
                f"Station: {station.get('title')}\nSafety Rules:\n{safety_desc}\n\n"
                f"Candidate Utterances:\n{candidate_text}\n\n"
                'Return JSON: {"safety_violations":[{"id":"...","triggered":true/false,"reason":"..."}]}'
            ),
            tier=tier,
            model_override=model_name,
        )
        if llm_res and isinstance(llm_res.get("safety_violations"), list):
            for v in llm_res["safety_violations"]:
                viol_map[v["id"]] = v

    if not viol_map:
        for s in safety_flags:
            fail_if_missing = s.get("fail_if_missing", True)
            if fail_if_missing:
                kws = s.get("required_keywords", [])
                present = _keyword_hit(candidate_text, kws) if kws else True
                triggered = not present
                reason = f"Omitted critical safety step: {s['description']}" if triggered else "Safety check satisfied"
            else:
                forbidden = s.get("forbidden_keywords", [])
                triggered = _keyword_hit(candidate_text, forbidden) if forbidden else False
                reason = f"Unsafe clinical action mentioned: {s['description']}" if triggered else "No unsafe action detected"
            viol_map[s["id"]] = {"id": s["id"], "triggered": triggered, "reason": reason}

    return {
        "viol_map": viol_map,
        "graph_trace": [*state.get("graph_trace", []), f"audit_critical_safety({model_name})"],
    }


def compile_examiner_scorecard(state: OsceGradeState) -> OsceGradeState:
    station = state["station"]
    rubric = get_station_rubric(station)
    safety_flags = get_station_safety_flags(station)
    met_map = state.get("met_map", {})
    viol_map = state.get("viol_map", {})

    total_pts = sum(r.get("points", 1) for r in rubric) or 1
    earned_pts = 0
    domain_totals: Dict[str, Dict[str, int]] = {}
    checklist_out: List[Dict[str, Any]] = []

    for r in rubric:
        res = met_map.get(r["id"], {"met": False, "evidence": ""})
        pts = r.get("points", 1)
        met = bool(res.get("met", False))
        if met:
            earned_pts += pts
        dom = r.get("domain", "Clinical Skills")
        domain_totals.setdefault(dom, {"earned": 0, "total": 0})
        domain_totals[dom]["total"] += pts
        if met:
            domain_totals[dom]["earned"] += pts
        checklist_out.append(
            {
                "id": r["id"],
                "domain": dom,
                "criterion": r["criterion"],
                "points": pts,
                "met": met,
                "evidence": res.get("evidence", ""),
            }
        )

    safety_out: List[Dict[str, Any]] = []
    critical_failed = False
    for s in safety_flags:
        v = viol_map.get(s["id"], {"triggered": False, "reason": ""})
        trig = bool(v.get("triggered", False))
        if trig:
            critical_failed = True
        safety_out.append(
            {
                "id": s["id"],
                "description": s["description"],
                "triggered": trig,
                "reason": v.get("reason", ""),
            }
        )

    score_pct = round((earned_pts / total_pts) * 100.0, 1)
    passed = (score_pct >= 50.0) and (not critical_failed)
    feedback = state.get("examiner_feedback", "")
    if critical_failed and "CRITICAL SAFETY" not in feedback.upper():
        feedback = (
            feedback
            + " CRITICAL SAFETY ALERT: One or more safety-critical checks failed, triggering an automatic MDCN station fail."
        ).strip()

    trace = [*state.get("graph_trace", []), "compile_examiner_scorecard"]
    scorecard = {
        "station_id": station.get("id") or station.get("item_id"),
        "station_title": station.get("title"),
        "earned_points": earned_pts,
        "total_points": total_pts,
        "score_percent": score_pct,
        "pass_mark": 50.0,
        "critical_safety_failed": critical_failed,
        "passed": passed,
        "domain_scores": {
            d: round((vals["earned"] / vals["total"]) * 100.0, 1) if vals["total"] else 0.0
            for d, vals in domain_totals.items()
        },
        "checklist_results": checklist_out,
        "safety_results": safety_out,
        "examiner_feedback": feedback,
        "strengths": state.get("strengths", []),
        "top_improvements": state.get("top_improvements", []),
        "communication_rating": state.get("communication_rating", "Developing"),
        "next_study_action": state.get("next_study_action", ""),
        "model_summary": station.get("model_summary") or station.get("examiner_viva_notes") or "",
        "model_used": state.get("model_used", "local_rag"),
        "orchestrator": "langgraph",
        "graph_trace": trace,
    }
    return {"scorecard": scorecard, "graph_trace": trace}


def _build_osce_grade_graph():
    g = StateGraph(OsceGradeState)
    g.add_node("evaluate_rubric_checklist", evaluate_rubric_checklist)
    g.add_node("audit_critical_safety", audit_critical_safety)
    g.add_node("compile_examiner_scorecard", compile_examiner_scorecard)
    g.add_edge(START, "evaluate_rubric_checklist")
    g.add_edge("evaluate_rubric_checklist", "audit_critical_safety")
    g.add_edge("audit_critical_safety", "compile_examiner_scorecard")
    g.add_edge("compile_examiner_scorecard", END)
    return g.compile()


osce_turn_graph = _build_osce_turn_graph()
osce_grade_graph = _build_osce_grade_graph()
