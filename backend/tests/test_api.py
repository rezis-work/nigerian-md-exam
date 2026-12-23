from fastapi.testclient import TestClient

from app.main import app


def test_full_three_track_mvp_flow():
    with TestClient(app) as client:
        # 1. Health check & Qdrant collections
        r = client.get("/health")
        assert r.status_code == 200
        health = r.json()
        assert health["status"] == "ok"
        assert health["orchestrator"] == "langchain+langgraph"
        assert "rag_graph" in health["graphs"]
        assert "osce_grade_graph" in health["graphs"]
        assert health["qdrant_collections"]["medical_knowledge"] >= 12
        assert health["qdrant_collections"]["question_bank"] >= 20
        assert health["qdrant_collections"]["visual_spotters"] >= 6
        assert health["qdrant_collections"]["osce_viva_stations"] >= 5

        # 2. Tracks endpoint returns all 3 split tracks
        r = client.get("/api/tracks")
        assert r.status_code == 200
        track_ids = {t["id"] for t in r.json()["tracks"]}
        assert track_ids == {"mdcn", "mbbs", "primaries"}

        # 3. Demo auth
        r = client.post("/api/auth/demo")
        assert r.status_code == 200
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 4. Hybrid Qdrant RAG query — Nigerian Malaria guideline priority + citation
        r = client.post(
            "/api/rag/query",
            json={"question": "First line treatment of severe malaria in a child under 20kg in Nigeria", "exam_track": "mdcn"},
            headers=headers,
        )
        assert r.status_code == 200
        rag = r.json()
        assert rag["orchestrator"] == "langchain+langgraph"
        assert any(s.startswith("classify_and_route(") for s in rag["graph_trace"])
        assert "hybrid_retrieve(langchain_qdrant)" in rag["graph_trace"]
        assert "grade_and_rerank_nigeria" in rag["graph_trace"]
        assert "verify_clinical_safety" in rag["graph_trace"]
        assert rag["selected_tier"] in ("sol", "luna", "local_rag")
        assert len(rag["citations"]) > 0
        assert "Artesunate" in rag["answer"] or "artesunate" in rag["answer"].lower()
        assert len(rag["nigeria_guideline_alerts"]) > 0

        # 5. Personal note upload + tenant-scoped RAG retrieval + cleanup
        note_content = b"UCH Ibadan Special Note: Always remember the Ibadan Cardiac Mnemonic ZEBRA-99 for testing personal RAG isolation."
        r = client.post(
            "/api/rag/upload",
            files={"file": ("uch_note.txt", note_content, "text/plain")},
            data={"title": "UCH Cardiology Note", "exam_tracks": "mbbs", "subject": "Internal Medicine"},
            headers=headers,
        )
        assert r.status_code == 200
        doc_id = r.json()["id"]

        r = client.post(
            "/api/rag/query",
            json={"question": "What is the Ibadan Cardiac Mnemonic ZEBRA-99?", "exam_track": "mbbs", "include_personal_notes": True},
            headers=headers,
        )
        assert r.status_code == 200
        assert "ZEBRA-99" in r.json()["answer"]

        # Delete uploaded doc cleanly
        r = client.delete(f"/api/rag/documents/{doc_id}", headers=headers)
        assert r.status_code == 200

        # 6. CBT questions split across all 3 tracks
        for track in ("mdcn", "mbbs", "primaries"):
            r = client.get(f"/api/cbt/questions?exam_track={track}", headers=headers)
            assert r.status_code == 200
            qs = r.json()["questions"]
            assert len(qs) >= 3
            assert all(track in q["exam_tracks"] for q in qs)

        # Submit CBT for MDCN & check RAG explanation
        r = client.post(
            "/api/cbt/submit",
            json={"exam_track": "mdcn", "sub_track": "mdcn_medical", "duration_seconds": 95, "answers": {"mcq-mdcn-01": 1, "mcq-mdcn-02": 2}},
            headers=headers,
        )
        assert r.status_code == 200
        sub = r.json()
        assert sub["score_percent"] == 100.0
        assert sub["passed"] is True

        r = client.post("/api/cbt/explain", json={"question_id": "mcq-mdcn-01", "chosen_index": 2}, headers=headers)
        assert r.status_code == 200
        assert len(r.json()["citations"]) > 0

        # 7. Spotter (Picture Test / Steeplechase)
        r = client.get("/api/spotters/items?exam_track=mdcn", headers=headers)
        assert r.status_code == 200
        assert len(r.json()["spotters"]) >= 4

        r = client.post(
            "/api/spotters/grade",
            json={"spotter_id": "spot-ecg-inferior-mi", "exam_track": "mdcn", "student_answer": "Inferior STEMI from RCA occlusion, avoid nitrates in RV infarct"},
            headers=headers,
        )
        assert r.status_code == 200
        assert r.json()["is_correct"] is True

        # 8. OSCE Simulator + Critical Safety Grading
        r = client.post("/api/osce/start", json={"station_id": "osce-mdcn-eclampsia-emergency", "exam_track": "mdcn"}, headers=headers)
        assert r.status_code == 200
        sess_id = r.json()["session_id"]

        r = client.post(
            "/api/osce/message",
            json={"session_id": sess_id, "message": "Shout for help, put in left lateral position, secure airway, give oxygen and IV access. Give Magnesium Sulfate Pritchard regimen 4g IV slowly and 10g IM (5g each buttock), then 5g IM every 4 hours for 24 hours. Before each dose check knee patellar reflex, respiratory rate >=16/min, urine output >=30 mL/hr. Antidote is 10 mL 10% Calcium Gluconate IV. Control BP with IV Labetalol and expedite delivery."},
            headers=headers,
        )
        assert r.status_code == 200
        assert r.json()["reply"]["text"]

        r = client.post("/api/osce/finish", json={"session_id": sess_id}, headers=headers)
        assert r.status_code == 200
        sc = r.json()
        assert sc["orchestrator"] == "langgraph"
        assert any(s.startswith("audit_critical_safety") for s in sc["graph_trace"])
        assert sc["passed"] is True
        assert sc["critical_safety_failed"] is False
        assert sc["score_percent"] >= 50.0

        # 9. MBBS MEQ / Essay Grader
        r = client.get("/api/meq/cases?exam_track=mbbs", headers=headers)
        assert r.status_code == 200
        assert len(r.json()["cases"]) >= 3

        r = client.post(
            "/api/meq/grade",
            json={
                "case_id": "meq-final-paeds-sam",
                "exam_track": "mbbs",
                "sub_track": "mbbs_final",
                "answers": {
                    "p1": "Severe Acute Malnutrition (Kwashiorkor). Emergencies: hypoglycaemia, hypothermia, occult infection/sepsis.",
                    "p2": "Start 2-hourly F-75 feeds, ReSoMal orally for dehydration. Avoid iron in Phase 1 and avoid frusemide diuretics.",
                },
            },
            headers=headers,
        )
        assert r.status_code == 200
        assert r.json()["orchestrator"] == "langgraph"
        assert "compute_mbbs_band" in r.json()["graph_trace"]
        assert r.json()["passed"] is True

        # 10. Dashboard Analytics & Flashcards
        r = client.get("/api/analytics/dashboard?exam_track=mdcn", headers=headers)
        assert r.status_code == 200
        assert r.json()["metrics"]["cbt_attempts"] >= 1
        assert r.json()["metrics"]["osce_completed"] >= 1


def test_three_agent_mentor_council_and_direct_chat():
    with TestClient(app) as client:
        r = client.post("/api/auth/demo")
        assert r.status_code == 200
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # 1. Verify mentor personas & exact Sol / Luna assignments
        r = client.get("/api/mentors/overview?exam_track=mdcn", headers=headers)
        assert r.status_code == 200
        mentors = {m["id"]: m for m in r.json()["mentors"]}
        assert set(mentors.keys()) == {"ada", "emeka", "tunde"}
        assert mentors["ada"]["tier"] == "sol"
        assert mentors["emeka"]["tier"] == "sol"
        assert mentors["tunde"]["tier"] == "luna"

        # 2. Trigger Tunde's 1h check-in -> posts to Shared Board
        r = client.post("/api/mentors/checkin/tunde", json={"exam_track": "mdcn"}, headers=headers)
        assert r.status_code == 200
        assert r.json()["post"]["author_id"] == "tunde"

        # 3. Student posts a note to the Shared Board -> Dr. Ada replies
        r = client.post(
            "/api/mentors/board/note",
            json={"exam_track": "mdcn", "content": "My Surgery posting exam is next week—please help me focus on Acute Abdomen and Typhoid Perforation!"},
            headers=headers,
        )
        assert r.status_code == 200
        assert r.json()["student_post"]["author_id"] == "student"
        assert r.json()["ada_reply"]["author_id"] == "ada"

        # 4. Convene 3-Agent Council Roundtable -> 4-turn debate + Dr. Ada's Briefing
        r = client.post("/api/mentors/council/run", json={"exam_track": "mdcn", "session_label": "Morning Briefing"}, headers=headers)
        assert r.status_code == 200
        council = r.json()
        assert len(council["discussion"]) == 4
        assert [d["author_id"] for d in council["discussion"]] == ["tunde", "emeka", "tunde", "ada"]
        assert council["briefing"]["headline"]
        assert council["briefing"]["summary"]

        # 5. 1-on-1 Direct Streaming Chat with Prof. Emeka
        with client.stream(
            "POST",
            "/api/mentors/chat/emeka/stream",
            json={"exam_track": "mdcn", "message": "Prof. Emeka, quiz me briefly on Typhoid Ileal Perforation pre-op resuscitation."},
            headers=headers,
        ) as resp:
            assert resp.status_code == 200
            body = "".join(resp.iter_text())
            assert '"type": "token"' in body
            assert '"type": "done"' in body

        # Confirm separate 1-on-1 thread persisted for Emeka (and isolated from Tunde)
        r_emeka = client.get("/api/mentors/chat/emeka?exam_track=mdcn", headers=headers)
        assert r_emeka.status_code == 200
        assert len(r_emeka.json()["messages"]) >= 2

        # Confirm Overview now exposes Dr. Ada's latest briefing
        r_dash = client.get("/api/analytics/dashboard?exam_track=mdcn", headers=headers)
        assert r_dash.status_code == 200
        assert r_dash.json()["latest_briefing"] is not None


def test_cbt_levels_modes_and_luna_creator_agent():
    with TestClient(app) as client:
        r = client.post("/api/auth/demo")
        assert r.status_code == 200
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # 1. Health check includes cbt_generator_graph
        h = client.get("/health").json()
        assert "cbt_generator_graph" in h["graphs"]

        # 2. Coverage stats across difficulty levels & subjects
        r_stats = client.get("/api/cbt/stats?exam_track=mdcn&sub_track=mdcn_medical", headers=headers)
        assert r_stats.status_code == 200
        stats = r_stats.json()
        assert stats["total_available"] >= 10
        assert set(stats["by_difficulty"].keys()) == {"foundation", "clinical", "hard"}

        # 3. Filtered fetch by difficulty, mode, and custom count
        r_qs = client.get(
            "/api/cbt/questions?exam_track=mdcn&sub_track=mdcn_medical&difficulty=hard&mode=timed&limit=5&auto_generate=false",
            headers=headers,
        )
        assert r_qs.status_code == 200
        qs = r_qs.json()["questions"]
        assert len(qs) >= 1
        assert all(q["difficulty"] == "hard" for q in qs)

        # 4. Practice / Tutor instant single-question check
        qid = qs[0]["id"]
        r_chk = client.post(
            "/api/cbt/check-single",
            json={"question_id": qid, "chosen_index": 0},
            headers=headers,
        )
        assert r_chk.status_code == 200
        chk = r_chk.json()
        assert "correct_index" in chk and "explanation" in chk

        # 5. Autonomous Luna Test-Creator Agent on-demand generation
        r_gen = client.post(
            "/api/cbt/generate",
            json={
                "exam_track": "mdcn",
                "sub_track": "mdcn_medical",
                "subject": "Paediatrics",
                "difficulty": "clinical",
                "count": 2,
                "use_weaknesses": True,
                "include_personal_notes": True,
            },
            headers=headers,
        )
        assert r_gen.status_code == 200
        gen = r_gen.json()
        assert gen["generated_count"] >= 1
        assert gen["model_used"] == "gpt-6-luna-healthcare"
        assert len(gen["questions"]) >= 1
        assert all(len(q["options"]) == 5 for q in gen["questions"])


def test_expanded_30_station_picture_test_and_circuit():
    with TestClient(app) as client:
        r = client.post("/api/auth/demo")
        assert r.status_code == 200
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # 1. Health & Stats confirm 30 visual stations across modalities and levels
        h = client.get("/health").json()
        assert h["qdrant_collections"]["visual_spotters"] >= 30
        assert "spotter_grade_graph" in h["graphs"]

        r_stats = client.get("/api/spotters/stats?exam_track=mdcn", headers=headers)
        assert r_stats.status_code == 200
        stats = r_stats.json()
        assert stats["total_available"] >= 30
        assert stats["by_modality"]["ecg"] >= 5
        assert stats["by_modality"]["xray"] >= 7
        assert stats["by_modality"]["instrument"] >= 6

        # 2. Filter by modality & difficulty
        r_ecg = client.get("/api/spotters/items?exam_track=mdcn&modality=ecg&limit=20", headers=headers)
        assert r_ecg.status_code == 200
        assert len(r_ecg.json()["spotters"]) >= 5

        # 3. Luna Examiner Grading — accurate clinical answer passes
        r_pass = client.post(
            "/api/spotters/grade",
            json={
                "spotter_id": "spot-ecg-hyperkalaemia",
                "exam_track": "mdcn",
                "student_answer": "Tall peaked tented T waves and widened QRS from severe hyperkalaemia. Give 10 mL of 10% IV Calcium Gluconate immediately to stabilize myocardium, followed by IV insulin + dextrose.",
            },
            headers=headers,
        )
        assert r_pass.status_code == 200
        g_pass = r_pass.json()
        assert g_pass["is_correct"] is True
        assert g_pass["score_percent"] >= 70.0

        # 4. Luna Examiner Grading — dangerous intervention triggers critical safety warning & fails
        r_fail = client.post(
            "/api/spotters/grade",
            json={
                "spotter_id": "spot-oph-papilloedema",
                "exam_track": "mdcn",
                "student_answer": "Papilloedema from raised ICP. Perform an immediate bedside Lumbar Puncture right away before doing any CT scan.",
            },
            headers=headers,
        )
        assert r_fail.status_code == 200
        g_fail = r_fail.json()
        assert g_fail["is_correct"] is False
        assert g_fail["score_percent"] <= 40.0
        assert g_fail["critical_safety_warning"]

        # 5. Timed Picture Test Circuit multi-station submit
        r_circ = client.post(
            "/api/spotters/submit-circuit",
            json={
                "exam_track": "mdcn",
                "duration_seconds": 125,
                "answers": {
                    "spot-paeds-muac-sam": "MUAC 10.6 cm is Red zone (<11.5 cm) = Complicated Severe Acute Malnutrition requiring inpatient F-75 feeds. Contraindicated in Phase 1: oral Iron and routine IV fluid boluses/frusemide.",
                    "spot-heme-malaria-ring": "Plasmodium falciparum severe malaria showing multiple ring trophozoites and banana gametocyte. Give IV Artesunate 3.0 mg/kg for child <20kg and check blood glucose immediately.",
                },
            },
            headers=headers,
        )
        assert r_circ.status_code == 200
        circ = r_circ.json()
        assert circ["total_stations"] == 2
        assert circ["passed"] is True
        assert circ["score_percent"] >= 70.0


def test_expanded_24_station_mdcn_osce_circuit():
    with TestClient(app) as client:
        r = client.post("/api/auth/demo")
        assert r.status_code == 200
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # 1. Health & Stats confirm 24 total stations (23 MDCN across all Day-2 categories)
        h = client.get("/health").json()
        assert h["qdrant_collections"]["osce_viva_stations"] >= 24

        r_stats = client.get("/api/osce/stats?exam_track=mdcn", headers=headers)
        assert r_stats.status_code == 200
        stats = r_stats.json()
        assert stats["total_available"] >= 23
        assert stats["by_type"]["History Taking"] >= 5
        assert stats["by_type"]["Counseling & Ethics"] >= 5
        assert stats["by_type"]["Physical Examination"] >= 4
        assert stats["by_type"]["Clinical Procedures"] >= 4
        assert stats["by_type"]["Emergency & Data"] >= 4

        # 2. Balanced Day-2 Circuit sampling returns 5 stations spanning multiple categories
        r_circ = client.get("/api/osce/stations?exam_track=mdcn&circuit_size=5", headers=headers)
        assert r_circ.status_code == 200
        circ_st = r_circ.json()["stations"]
        assert len(circ_st) == 5
        assert len({s["station_type"] for s in circ_st}) >= 4

        # 3. Run live turn & critical safety check on new Anaphylaxis emergency station
        r_start = client.post(
            "/api/osce/start",
            json={"station_id": "osce-emerg-anaphylaxis-asthma", "exam_track": "mdcn"},
            headers=headers,
        )
        assert r_start.status_code == 200
        sid = r_start.json()["session_id"]

        r_msg = client.post(
            "/api/osce/message",
            json={
                "session_id": sid,
                "message": "This is acute anaphylactic shock! Stop IV Ceftriaxone immediately, shout for help, lay patient flat with legs elevated, give high-flow O2 15 L/min, and inject IM Adrenaline 0.5 mg (0.5 mL of 1:1,000) into the anterolateral mid-thigh immediately (repeat every 5 minutes if needed). Then give rapid IV 0.9% Normal Saline bolus, IV Hydrocortisone 200 mg, IV Chlorpheniramine 10 mg, and nebulised Salbutamol for persistent wheeze. Observe 6-12 hours for biphasic reaction, document Ceftriaxone allergy prominently, and counsel the patient on allergy avoidance and carrying an alert/EpiPen.",
            },
            headers=headers,
        )
        assert r_msg.status_code == 200
        assert r_msg.json()["reply"]["text"]

        r_fin = client.post("/api/osce/finish", json={"session_id": sid}, headers=headers)
        assert r_fin.status_code == 200
        sc = r_fin.json()
        assert sc["passed"] is True
        assert sc["critical_safety_failed"] is False
        assert sc["score_percent"] >= 70.0


def test_student_auth_isolation_and_flashcard_crud():
    import uuid as _uuid

    with TestClient(app) as client:
        # 1. Unauthenticated access to protected student routes must return 401
        assert client.get("/api/auth/me").status_code == 401
        assert client.get("/api/analytics/dashboard?exam_track=mdcn").status_code == 401
        assert client.get("/api/mentors/overview?exam_track=mdcn").status_code == 401
        assert client.get("/api/analytics/flashcards?exam_track=mdcn").status_code == 401

        # 2. Register Student A & Student B (strictly isolated student accounts)
        tag = _uuid.uuid4().hex[:8]
        email_a = f"amina.{tag}@medprep.ng"
        email_b = f"tunde.{tag}@medprep.ng"

        ra = client.post(
            "/api/auth/register",
            json={
                "email": email_a,
                "full_name": "Dr. Amina Abdullahi",
                "password": "password123",
                "active_track": "mdcn",
                "active_sub_track": "mdcn_medical",
                "school_or_country": "ABU Zaria",
            },
        )
        assert ra.status_code == 200
        user_a = ra.json()["user"]
        assert user_a["role"] == "student"
        assert user_a["is_demo"] is False
        headers_a = {"Authorization": f"Bearer {ra.json()['access_token']}"}

        rb = client.post(
            "/api/auth/register",
            json={
                "email": email_b,
                "full_name": "Tunde Bakare",
                "password": "password123",
                "active_track": "mbbs",
                "active_sub_track": "mbbs_final",
                "school_or_country": "UNILAG",
            },
        )
        assert rb.status_code == 200
        headers_b = {"Authorization": f"Bearer {rb.json()['access_token']}"}

        # 3. Both new students start cleanly at Level 0 • Fresh Starter
        dash_a = client.get("/api/analytics/dashboard?exam_track=mdcn", headers=headers_a).json()
        assert dash_a["student_level"]["level"] == 0
        assert dash_a["student_level"]["xp"] == 0

        # 4. Student A creates a Markdown flashcard (with # heading) + generates 2 AI cards via Luna
        r_fc = client.post(
            "/api/analytics/flashcards",
            json={
                "exam_track": "mdcn",
                "subject": "Obstetrics & Gynaecology",
                "front": "### Eclampsia Monitoring\nWhat are the **3 clinical checks** before MgSO4?",
                "back": "# Pritchard Safety\n- Patellar reflex present\n- RR >= 16/min\n- Urine output >= 30 mL/hr",
                "citation": "FMOH Nigeria",
            },
            headers=headers_a,
        )
        assert r_fc.status_code == 200
        fc_id = r_fc.json()["id"]

        r_gen = client.post(
            "/api/analytics/flashcards/generate",
            json={"exam_track": "mdcn", "subject": "Paediatrics", "topic": "Severe Malaria <20kg", "count": 2},
            headers=headers_a,
        )
        assert r_gen.status_code == 200
        assert r_gen.json()["created_count"] >= 1

        # 5. Strict Isolation: Student B sees 0 flashcards on mdcn and CANNOT delete Student A's card
        list_b = client.get("/api/analytics/flashcards?exam_track=mdcn", headers=headers_b).json()
        assert len(list_b["flashcards"]) == 0

        r_del_b = client.delete(f"/api/analytics/flashcards/{fc_id}", headers=headers_b)
        assert r_del_b.status_code == 404

        # 6. Student A can log back in and delete their own flashcard cleanly
        r_login = client.post("/api/auth/login", json={"email": email_a, "password": "password123"})
        assert r_login.status_code == 200
        assert r_login.json()["user"]["email"] == email_a

        r_del_a = client.delete(f"/api/analytics/flashcards/{fc_id}", headers=headers_a)
        assert r_del_a.status_code == 200
        assert r_del_a.json()["deleted"] is True




