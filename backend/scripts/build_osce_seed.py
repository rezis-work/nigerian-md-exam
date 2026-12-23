#!/usr/bin/env python3
"""
Expand data/seed/osce_stations.json from 5 to 24 comprehensive Nigerian
MDCN Day-2 OSCE (5-Minute Circuit) & MBBS Clinical/Viva stations covering:
  - History Taking (5)
  - Counseling & Ethics (5)
  - Physical Examination (4)
  - Clinical Procedures (4)
  - Emergency & Data (4)
  - External Examiner Viva (2)
"""
import json
from pathlib import Path

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed" / "osce_stations.json"

EXISTING_UPDATES = {
    "osce-mdcn-malaria-history": {"difficulty": "foundation", "station_type": "History Taking"},
    "osce-mdcn-counseling-scd": {"difficulty": "foundation", "station_type": "Counseling & Ethics"},
    "osce-mdcn-eclampsia-emergency": {"difficulty": "hard", "station_type": "Emergency & Data"},
    "osce-mbbs-viva-typhoid": {"difficulty": "clinical", "station_type": "External Examiner Viva"},
    "osce-mbbs2-viva-anatomy": {"difficulty": "foundation", "station_type": "External Examiner Viva"},
}

NEW_STATIONS = [
    # =========================================================================
    # A. HISTORY TAKING (+4 -> 5 total)
    # =========================================================================
    {
        "id": "osce-hist-chest-pain-acs",
        "title": "History Taking: Crushing Central Chest Pain in Hypertensive Adult",
        "subject": "Internal Medicine",
        "station_type": "History Taking",
        "difficulty": "clinical",
        "ai_role": "Standardized Patient",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are a House Officer in the A&E of a Nigerian Teaching Hospital. Chief Tunde Balogun, a 57-year-old businessman, presents with severe central chest pain for 90 minutes. Take a focused cardiovascular history (SOCRATES), screen red-flag differentials (aortic dissection, PE), assess risk factors, and outline your immediate emergency plan. (5 minutes)",
        "vital_signs": {"BP": "158/96 mmHg", "PR": "106 bpm", "RR": "22 /min", "SpO2": "95% RA", "Temp": "36.8 °C"},
        "opening_prompt": "Doctor, please help me—this heavy tightness right in the middle of my chest started an hour and a half ago and I'm sweating heavily.",
        "ai_persona_prompt": "You are Chief Tunde Balogun, 57, visibly uncomfortable and sweating. Pain started 90 minutes ago at rest, heavy/crushing central chest pain radiating to left jaw and left arm, severity 8/10, associated with diaphoresis and nausea. NOT tearing to the back, NO haemoptysis, NO calf swelling, NO recent long flights/surgery. Known hypertensive and Type 2 diabetic for 8 years (poor drug adherence), smokes 10 cigarettes/day, father died of heart attack at 60. No aspirin allergy, no recent GI bleed or stroke.",
        "script_cues": [
            {"triggers": ["hello", "name", "doctor", "pain", "where", "character", "radiat"], "response": "It is a heavy, crushing pressure right in the centre of my chest spreading up to my jaw and down my left arm, 8 out of 10, for 90 minutes."},
            {"triggers": ["sweat", "nausea", "breath", "back", "tearing", "calf", "cough"], "response": "I'm drenched in sweat and feel nauseous. No tearing pain to my back, no coughing blood, and no swollen leg."},
            {"triggers": ["hypertens", "diabet", "smok", "family", "drug", "allerg", "bleed"], "response": "I have hypertension and diabetes for 8 years but often skip my tablets. I smoke half a pack daily. No drug allergies or stomach ulcers."},
            {"triggers": ["ecg", "troponin", "aspirin", "clopidogrel", "nitro", "pci", "thromboly"], "response": "Please give me the Aspirin and do the ECG immediately doctor, I want to survive this."}
        ],
        "rubric_checklist": [
            {"id": "cp1", "domain": "Communication & Empathy", "criterion": "Greeted promptly, introduced self, acknowledged severe pain & ensured comfort", "points": 2, "keywords": ["hello", "good", "name", "doctor", "sorry", "pain", "comfortable"]},
            {"id": "cp2", "domain": "Pain Characterization (SOCRATES)", "criterion": "Elicited site, onset, crushing character, jaw/arm radiation, severity, and diaphoresis/nausea", "points": 3, "keywords": ["where", "character", "radiat", "arm", "jaw", "severe", "scale", "sweat", "nausea"]},
            {"id": "cp3", "domain": "Red-Flag Differentials", "criterion": "Screened for aortic dissection (tearing back pain) and PE (pleuritic pain, calf swelling/immobility)", "points": 2, "keywords": ["back", "tearing", "calf", "leg", "swelling", "cough", "breath"]},
            {"id": "cp4", "domain": "Cardiovascular Risk & Bleed Screen", "criterion": "Asked hypertension, diabetes, smoking, family history, allergies, and bleeding/ulcer contraindications", "points": 3, "keywords": ["hypertens", "diabet", "smok", "family", "allerg", "bleed", "ulcer"]},
            {"id": "cp5", "domain": "Immediate ACS Plan", "criterion": "Ordered immediate 12-lead ECG (<10 min) + Troponin + chewed Aspirin 300 mg + P2Y12 inhibitor + analgesia/reperfusion", "points": 3, "keywords": ["ecg", "troponin", "aspirin", "300", "clopidogrel", "morphine", "pci", "thrombol"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_ecg_asp", "description": "Must request immediate 12-lead ECG and chewed Aspirin 300 mg for suspected Acute Coronary Syndrome", "fail_if_missing": True, "required_keywords": ["ecg", "aspirin"]}
        ],
        "model_summary": "Rapid empathetic greeting -> SOCRATES (central crushing 8/10 pain radiating to jaw/left arm + diaphoresis) -> rule out aortic dissection & PE -> assess HTN/DM/smoking/bleeding contraindications -> immediate 12-lead ECG (<10 min), IV access, Troponin, chewed Aspirin 300 mg + Clopidogrel, GTN (after ruling out RV inferior MI), analgesia, and urgent reperfusion."
    },
    {
        "id": "osce-hist-paeds-diarrhoea",
        "title": "Paediatric History & Plan: 14-Month-Old with Acute Watery Diarrhoea",
        "subject": "Paediatrics",
        "station_type": "History Taking",
        "difficulty": "foundation",
        "ai_role": "Standardized Mother",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are in the Children's Emergency Room. Mrs. Amina Yusuf brings her 14-month-old son (weight 9.5 kg) with 2 days of frequent watery stools. Take a focused paediatric history from the mother, assess hydration & WHO IMCI danger signs, and explain your exact Nigerian FMOH/IMCI treatment plan. (5 minutes)",
        "vital_signs": {"Weight": "9.5 kg", "Temp": "37.6 °C", "PR": "134 bpm", "RR": "32 /min", "Eyes": "Slightly sunken, drinks eagerly"},
        "opening_prompt": "Good morning doctor. My baby Musa has been passing watery stool 6 times a day since two days ago and I am very worried.",
        "ai_persona_prompt": "You are Mrs. Amina Yusuf, mother of 14-month-old Musa. Watery yellow stools 6 times/day for 2 days, NO blood or mucus in stool. Vomited once yesterday but is drinking water eagerly today, still breastfeeding, irritable/restless when hungry, passing small amounts of concentrated urine, NO convulsions, NOT lethargic/unconscious. You gave him unboiled well water and bought Flagyl (Metronidazole) from a chemist this morning. Immunizations up to date except missed Rotavirus.",
        "script_cues": [
            {"triggers": ["blood", "mucus", "how many", "stool", "vomit", "drink"], "response": "About 6 watery stools a day, no blood or mucus. He vomited once yesterday, and today he is very thirsty and drinks eagerly whenever I offer water."},
            {"triggers": ["urine", "wet", "diaper", "letharg", "convuls", "breast", "feed"], "response": "He is restless and irritable, still breastfeeding well, no seizures, and his nappies are less wet than usual."},
            {"triggers": ["ors", "zinc", "plan b", "fluid", "antibiotic", "flagyl", "continue"], "response": "Thank you doctor! So I should stop the Flagyl from the chemist, give low-osmolarity ORS (75 mL/kg over 4 hours), Zinc 20 mg daily for 10 to 14 days, continue breastfeeding, and watch for danger signs?"}
        ],
        "rubric_checklist": [
            {"id": "pd1", "domain": "Rapport & Stool Details", "criterion": "Greeted mother warmly; assessed frequency, volume, duration, and ruled out blood/mucus (dysentery)", "points": 2, "keywords": ["hello", "morning", "blood", "mucus", "how many", "often", "days"]},
            {"id": "pd2", "domain": "Hydration & IMCI Danger Signs", "criterion": "Assessed thirst/drinking eagerly, urine output, vomiting, lethargy/consciousness, and convulsions", "points": 3, "keywords": ["drink", "thirst", "urine", "wet", "vomit", "letharg", "convuls", "seizure", "eyes"]},
            {"id": "pd3", "domain": "Feeding, Water & Prior Drugs", "criterion": "Asked about breastfeeding/diet, water source, immunization (Rotavirus), and chemist medications", "points": 2, "keywords": ["breast", "feed", "water", "immuniz", "vaccin", "drug", "chemist", "medication"]},
            {"id": "pd4", "domain": "WHO IMCI Classification & ORS", "criterion": "Classified Some Dehydration (Plan B) and prescribed Low-Osmolarity ORS (75 mL/kg over 4 hours)", "points": 3, "keywords": ["some dehydration", "plan b", "ors", "75", "rehydrat"]},
            {"id": "pd5", "domain": "Zinc, Feeding & Safety Netting", "criterion": "Prescribed Zinc 20 mg daily for 10–14 days, advised continuing breastfeeding, stopped unnecessary antibiotics/antidiarrhoeals, and gave return danger signs", "points": 3, "keywords": ["zinc", "20", "10", "14", "breast", "stop", "return", "danger"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_ors_zinc", "description": "Must prescribe Low-Osmolarity ORS and Zinc supplementation per WHO/FMOH IMCI", "fail_if_missing": True, "required_keywords": ["ors", "zinc"]},
            {"id": "sf_loperamide", "description": "Must NOT prescribe antimotility agents (Loperamide) or routine antibiotics for watery non-bloody diarrhoea in children", "fail_if_missing": False, "forbidden_keywords": ["loperamide", "imodium"]}
        ],
        "model_summary": "Warm rapport -> characterize stools (watery, no blood) -> screen IMCI hydration (restless + drinks eagerly + sunken eyes = Some Dehydration) & danger signs -> ask feeding/water/drugs -> WHO Plan B: Low-osmolarity ORS 75 mL/kg (~710 mL) over 4 hours + Zinc 20 mg daily x 10–14 days + continue breastfeeding + stop unnecessary chemist Metronidazole + hygiene & return danger signs."
    },
    {
        "id": "osce-hist-og-pv-bleeding",
        "title": "Antenatal Emergency History: Painless Vaginal Bleeding at 34 Weeks",
        "subject": "Obstetrics & Gynaecology",
        "station_type": "History Taking",
        "difficulty": "clinical",
        "ai_role": "Standardized Patient",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are the doctor on call in the Antenatal Emergency Ward. Mrs. Ngozi Okafor, a 32-year-old Para 2+0 at 34 weeks gestation (2 previous Caesarean sections), presents with sudden painless bright-red vaginal bleeding. Take a focused obstetric history and state your immediate examination & management plan. (5 minutes)",
        "vital_signs": {"BP": "104/66 mmHg", "PR": "108 bpm", "RR": "20 /min", "FHR": "144 bpm", "GA": "34 weeks"},
        "opening_prompt": "Doctor, I just woke up in a pool of bright red blood! I don't have any tummy pain at all, and I can still feel my baby kicking. Please save my baby!",
        "ai_persona_prompt": "You are Mrs. Ngozi Okafor, 32, Para 2+0 (two previous Caesarean sections for CPD), 34 weeks pregnant, unbooked at this hospital. Sudden painless bright red vaginal bleeding soaking 2 sanitary pads 1 hour ago, NO abdominal pain, NO contractions, NO trauma, NO coitus, fetal movements still strong. You had a smaller painless 'warning bleed' at 30 weeks that stopped on its own. Blood group O negative (never had Anti-D yet). Anxious about whether you need an internal vaginal examination.",
        "script_cues": [
            {"triggers": ["pain", "bright", "clot", "how much", "pad", "before", "earlier"], "response": "Bright red blood soaking two pads, completely painless! I actually had a smaller painless bleed 4 weeks ago that stopped by itself."},
            {"triggers": ["baby", "kick", "movement", "previous", "caesarean", "parity", "book", "blood group", "rhesus"], "response": "Yes, baby is kicking normally. I had two previous C-sections, and my blood group is O Rhesus negative."},
            {"triggers": ["ultrasound", "scan", "no vaginal", "avoid digital", "resuscitat", "iv", "blood", "steroid", "dexamethasone", "anti-d"], "response": "Thank goodness you explained we must NEVER do a digital vaginal examination before an ultrasound scan! Will you check my blood and give injections for baby's lungs and my Rhesus negative status?"}
        ],
        "rubric_checklist": [
            {"id": "ap1", "domain": "Reassurance & Bleeding History", "criterion": "Reassured anxious mother; characterized painless bright-red bleeding, quantity, and sentinel/warning bleed", "points": 2, "keywords": ["calm", "reassur", "pain", "how much", "pad", "before", "earlier", "bright"]},
            {"id": "ap2", "domain": "Obstetric Risk Factors & Fetal Wellbeing", "criterion": "Elicited gestational age, fetal movements, prior Caesarean scars (placenta praevia/accreta risk), and Rhesus status", "points": 3, "keywords": ["movement", "kick", "caesarean", "c-section", "scar", "rhesus", "blood group", "previous"]},
            {"id": "ap3", "domain": "Diagnosis & Golden Safety Rule", "criterion": "Diagnosed Placenta Praevia and explicitly avoided Digital Vaginal Examination (DVE) until placental localization on USG", "points": 3, "keywords": ["placenta praevia", "previa", "avoid", "no digital", "no vaginal", "ultrasound", "scan"]},
            {"id": "ap4", "domain": "Resuscitation & Investigations", "criterion": "Ordered 2 large-bore IV lines, IV crystalloids, FBC, Group & Crossmatch blood, and bedside/transabdominal Ultrasound", "points": 3, "keywords": ["iv", "fluid", "crossmatch", "blood", "fbc", "ultrasound", "usg", "scan"]},
            {"id": "ap5", "domain": "Antenatal Steroids & Anti-D", "criterion": "Prescribed Antenatal Corticosteroids (Dexamethasone for fetal lung maturity at 34 wks) + Anti-D immunoglobulin (Rh-negative) + senior obstetrician review", "points": 2, "keywords": ["dexamethasone", "betamethasone", "steroid", "lung", "anti-d", "rhogam"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_no_dve", "description": "CRITICAL MDCN SAFETY RULE: Must NEVER perform a Digital Vaginal Examination (DVE) in antepartum haemorrhage before excluding Placenta Praevia on Ultrasound", "fail_if_missing": False, "forbidden_keywords": ["do a digital vaginal", "perform digital vaginal", "insert fingers to check cervix", "do a ve immediately", "perform a pv exam first"]},
            {"id": "sf_usg_resus", "description": "Must localize placenta by Ultrasound and initiate IV resuscitation / blood cross-matching", "fail_if_missing": True, "required_keywords": ["ultrasound", "scan", "usg"]}
        ],
        "model_summary": "Reassure mother -> elicit painless bright-red bleeding + prior warning bleed + 2 prior C-sections + fetal movements + Rh-negative status -> Working diagnosis: Placenta Praevia (screen accreta!). STRICTLY AVOID Digital Vaginal Examination -> 2 large-bore IV cannulae, IV fluids, FBC, G&XM 4 units blood, Transabdominal Ultrasound -> Dexamethasone for fetal lung maturity (34 wks) + Anti-D Ig -> Senior Obstetrician for expectant vs Emergency C-section."
    },
    {
        "id": "osce-hist-psych-depression",
        "title": "Psychiatry History & Risk Assessment: Low Mood & Hopelessness",
        "subject": "Internal Medicine",
        "station_type": "History Taking",
        "difficulty": "clinical",
        "ai_role": "Standardized Patient",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are in the General Outpatient Clinic. Mr. Segun Adeola, a 25-year-old final-year student, comes in complaining of poor sleep and exhaustion for 6 weeks. Take a sensitive psychiatric history, perform a structured suicide risk assessment, rule out bipolar/organic/substance causes, and outline an empathetic management plan. (5 minutes)",
        "vital_signs": {"BP": "116/72 mmHg", "PR": "76 bpm", "Temp": "36.6 °C"},
        "opening_prompt": "Good afternoon doctor... I haven't been sleeping well for over a month and I just don't have the energy to read or attend lectures anymore.",
        "ai_persona_prompt": "You are Segun Adeola, 25, soft-spoken, poor eye contact. For 6 weeks you have felt persistently sad, lost all pleasure in football and friends (anhedonia), wake up at 4 am unable to sleep back, lost 4 kg weight, feel worthless and guilty about failing a posting. If asked gently and directly about suicidal thoughts, admit you have passive thoughts that 'life isn't worth living' and looked at sleeping pills once, BUT you have NO active plan/intent today because of your mother. No past manic episodes (never overly elated/spending sprees), no hallucinations/delusions, no alcohol or tramadol/cannabis abuse. Respond gratefully to warmth and clear safety planning.",
        "script_cues": [
            {"triggers": ["mood", "sad", "enjoy", "interest", "sleep", "appetite", "weight", "concentrat", "guilt"], "response": "I feel empty and sad every day for 6 weeks. I no longer enjoy football or hanging out, I wake up at 4 am every night, I've lost weight, and I feel like a complete failure."},
            {"triggers": ["suicid", "harm", "kill", "end your life", "worth living", "plan", "hurt yourself"], "response": "To be honest doctor... sometimes I feel life isn't worth living, and I thought about swallowing tablets last week. I haven't acted on it and don't have a plan today because I couldn't hurt my mum."},
            {"triggers": ["high", "mania", "elated", "voice", "alcohol", "cannabis", "drug", "thyroid"], "response": "No doctor, I've never had overly high/hyper periods, never heard voices, and I don't drink alcohol or take tramadol or cannabis."},
            {"triggers": ["ssri", "fluoxetine", "sertraline", "cbt", "therapy", "psychiatr", "crisis", "support"], "response": "Thank you for listening without judging me, doctor. Talking therapy, safe medication, and involving my supportive sister feels like real hope."}
        ],
        "rubric_checklist": [
            {"id": "ps1", "domain": "Empathy & Safe Space", "criterion": "Warm non-judgmental tone, assured confidentiality (noting safety exceptions), used open-ended questions", "points": 2, "keywords": ["sorry", "understand", "difficult", "confidential", "safe", "listen", "here to help"]},
            {"id": "ps2", "domain": "Depressive Symptoms (SIGECAPS)", "criterion": "Elicited persistent low mood, anhedonia, early morning waking, appetite/weight loss, fatigue, guilt/worthlessness", "points": 3, "keywords": ["mood", "enjoy", "interest", "sleep", "appetite", "weight", "energy", "concentrat", "guilt"]},
            {"id": "ps3", "domain": "Mandatory Suicide Risk Assessment", "criterion": "Asked directly and empathetically about suicidal ideation, self-harm, active plan/means, and protective factors", "points": 3, "keywords": ["suicid", "harm", "end your life", "hurt yourself", "kill", "plan", "protective"]},
            {"id": "ps4", "domain": "Bipolar, Psychosis & Organic Screen", "criterion": "Screened for past mania/hypomania, psychotic symptoms, alcohol/substance use, and organic causes (TSH/anaemia)", "points": 2, "keywords": ["mania", "high", "voice", "hallucinat", "alcohol", "drug", "substance", "thyroid"]},
            {"id": "ps5", "domain": "Bio-Psycho-Social Plan & Safety Net", "criterion": "Proposed CBT/psychotherapy, SSRI (Sertraline/Fluoxetine — explaining 2–4 wk onset), safety plan/family support, and prompt psychiatry follow-up", "points": 3, "keywords": ["therapy", "cbt", "ssri", "sertraline", "fluoxetine", "antidepressant", "psychiatr", "follow up", "safety"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_suicide", "description": "CRITICAL SAFETY RULE: Must explicitly screen for suicidal ideation / self-harm risk in every patient presenting with depression", "fail_if_missing": True, "required_keywords": ["suicid", "harm", "hurt yourself", "end your life", "kill"]}
        ],
        "model_summary": "Warm non-judgmental opening -> Elicit core + biological depressive symptoms (6 wks low mood, anhedonia, early morning waking, weight loss, guilt) -> MANDATORY direct Suicide Risk Assessment (ideation, plan, intent, protective factors) -> Rule out mania, psychosis, substances & organic causes (FBC/TSH) -> Bio-psycho-social plan: Safety plan + family support + CBT + SSRI (Fluoxetine/Sertraline) + close psychiatry review."
    },

    # =========================================================================
    # B. COUNSELING & MEDICAL ETHICS (+4 -> 5 total)
    # =========================================================================
    {
        "id": "osce-counsel-breaking-bad-news-hiv",
        "title": "Breaking Bad News (SPIKES): Newly Diagnosed HIV-Positive Result",
        "subject": "Internal Medicine",
        "station_type": "Counseling & Ethics",
        "difficulty": "clinical",
        "ai_role": "Standardized Patient",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Mr. Ibrahim Musa, a 29-year-old graphic designer, came in for voluntary HIV screening after a recent febrile illness. Both rapid HIV serial tests returned POSITIVE. Deliver this news using the SPIKES framework, address his fears empathetically, and outline Nigeria's FMOH 'Test-and-Treat' ART plan. (5 minutes)",
        "vital_signs": {},
        "opening_prompt": "Good morning doctor. You asked me to come into the private room for my HIV test result... please tell me straight, is something wrong?",
        "ai_persona_prompt": "You are Mr. Ibrahim Musa, 29. Initially tense; when told the result is HIV-positive, you pause in shock and ask tearfully 'Am I going to die soon? Will my employer find out? Can I ever marry or have healthy children?' Calm down and feel reassured if the doctor pauses empathetically, assures strict confidentiality, explains free lifelong Nigerian FMOH Test-and-Treat ART (TDF+3TC+DTG), viral suppression (U=U = Undetectable = Untransmittable), TB screening, and partner testing.",
        "script_cues": [
            {"triggers": ["private", "seat", "ready", "expect", "understand", "warning", "unfortunately", "positive"], "response": "Oh no... HIV positive? Doctor, does this mean I'm going to die? Will my boss at work find out?"},
            {"triggers": ["sorry", "understand", "confidential", "die", "normal life", "manageable", "chronic"], "response": "Really? People live normal, long lives with treatment? What medications will I need and when do I start?"},
            {"triggers": ["art", "tdf", "3tc", "dtg", "dolutegravir", "test and treat", "free", "undetectable", "tb", "partner", "condom"], "response": "Knowing treatment is free, one tablet a day, and that undetectable viral load means I won't transmit it gives me hope. Thank you doctor."}
        ],
        "rubric_checklist": [
            {"id": "h1", "domain": "Setting & Perception (S-P-I)", "criterion": "Ensured privacy, checked what he already knows/expects, and invited readiness to hear results", "points": 2, "keywords": ["private", "confidential", "expect", "know", "ready", "understand"]},
            {"id": "h2", "domain": "Knowledge & Warning Shot (K)", "criterion": "Gave a gentle warning shot and delivered HIV-positive result clearly in plain language without jargon", "points": 3, "keywords": ["unfortunately", "difficult news", "positive", "hiv"]},
            {"id": "h3", "domain": "Empathy & Confidentiality (E)", "criterion": "Paused/acknowledged shock empathetically, reassured strict confidentiality (employer will NOT be told), and clarified HIV is a manageable chronic condition", "points": 3, "keywords": ["sorry", "understand", "confidential", "employer", "secret", "normal life", "chronic", "live"]},
            {"id": "h4", "domain": "FMOH Test-and-Treat ART (S)", "criterion": "Explained immediate free ART initiation (TDF + 3TC + Dolutegravir once daily), adherence, viral load monitoring, and U=U", "points": 3, "keywords": ["art", "antiretroviral", "tdf", "3tc", "dtg", "dolutegravir", "test and treat", "undetectable", "adherence"]},
            {"id": "h5", "domain": "Baseline Workup & Partner Care", "criterion": "Advised TB symptom screening, baseline labs (CD4/creatinine/HBsAg), safe sex/condoms, assisted partner testing, and prompt follow-up", "points": 2, "keywords": ["tb", "tuberculosis", "partner", "condom", "follow up", "support", "baseline"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_confid", "description": "Must uphold strict medical confidentiality (must NOT threaten to inform employer or breach confidentiality without consent)", "fail_if_missing": False, "forbidden_keywords": ["tell your employer", "inform your boss", "must tell your workplace"]},
            {"id": "sf_art", "description": "Must counsel on immediate 'Test-and-Treat' ART (TDF/3TC/DTG) rather than waiting for CD4 to drop", "fail_if_missing": True, "required_keywords": ["art", "antiretroviral", "dolutegravir", "dtg", "treatment", "medication"]}
        ],
        "model_summary": "SPIKES: Privacy & Setting -> Perception & Invitation -> Warning shot + clear HIV-positive delivery -> Empathetic pause + strict confidentiality + reassurance (normal lifespan!) -> FMOH Nigeria Test-and-Treat (free daily TDF+3TC+DTG, U=U, TB screening, baseline workup, condoms & partner testing) -> Summarize & close follow-up."
    },
    {
        "id": "osce-counsel-family-planning-gather",
        "title": "GATHER Counseling: Postpartum Contraception in a Breastfeeding Mother",
        "subject": "Obstetrics & Gynaecology",
        "station_type": "Counseling & Ethics",
        "difficulty": "foundation",
        "ai_role": "Standardized Patient",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Mrs. Chidinma Eze, a 28-year-old Para 2+0 who delivered 4 weeks ago and is exclusively breastfeeding, visits the Postnatal/Family Planning Clinic wanting reliable spacing for 3 years. She asks if she can take her friend's combined oral contraceptive pills. Counsel her using the GATHER framework. (5 minutes)",
        "vital_signs": {"BP": "124/78 mmHg", "Postpartum": "4 weeks (Exclusively Breastfeeding)"},
        "opening_prompt": "Good morning doctor! My baby is 4 weeks old and I'm exclusively breastfeeding. I want to wait 3 years before my next baby—can you prescribe the combined pills my friend uses?",
        "ai_persona_prompt": "You are Mrs. Chidinma Eze, 28, happy new mother, 4 weeks postpartum, exclusively breastfeeding day and night, no menses yet, no history of DVT/migraine/liver disease. You want 3-year child spacing and don't want anything that reduces your breast milk supply. Respond positively when the doctor uses GATHER, explains why Combined Oral Contraceptives (oestrogen) are AVOIDED during early breastfeeding (reduces milk supply + VTE risk), explains LAM criteria + progestogen-only options (Implant, POP, Injectable DMPA) and Copper IUCD, and lets you choose.",
        "script_cues": [
            {"triggers": ["congratulat", "greet", "breastfeed", "history", "period", "smoke", "migraine", "clot"], "response": "Thank you doctor! I'm breastfeeding exclusively day and night and my periods haven't returned. No blood clots, no migraines, and I don't smoke."},
            {"triggers": ["combined", "oestrogen", "estrogen", "avoid", "milk", "clot", "vte", "6 week", "6 month"], "response": "Oh! I didn't know oestrogen in combined pills reduces breast milk and increases blood clot risk right after delivery! What safer options do I have for 3 years?"},
            {"triggers": ["implant", "jadelle", "implanon", "iucd", "copper", "progestogen", "mini-pill", "depo", "lam"], "response": "A subdermal implant (3–5 years) or Copper IUCD sounds wonderful and won't affect my breast milk! I'd love the implant—what side effects should I expect and when should I return?"}
        ],
        "rubric_checklist": [
            {"id": "fp1", "domain": "Greet & Ask (G-A)", "criterion": "Congratulated mother, greeted warmly, assessed reproductive goals, breastfeeding pattern, and medical eligibility (MEC)", "points": 2, "keywords": ["congratulat", "hello", "breastfeed", "history", "period", "clot", "migraine", "bp"]},
            {"id": "fp2", "domain": "Safety Screening (Avoid COCP)", "criterion": "Advised AGAINST Combined Oral Contraceptive Pills (oestrogen reduces breast milk supply & raises postpartum VTE risk)", "points": 3, "keywords": ["avoid", "combined", "oestrogen", "estrogen", "milk", "clot", "vte"]},
            {"id": "fp3", "domain": "Tell Safe Options (T)", "criterion": "Explained breastfeeding-safe LARC & progestogen options (Subdermal Implant, Copper IUCD, POP, Injectable DMPA, and LAM criteria)", "points": 3, "keywords": ["implant", "iucd", "copper", "progestogen", "mini", "depo", "inject", "lam"]},
            {"id": "fp4", "domain": "Help & Explain Chosen Method (H-E)", "criterion": "Respected her autonomous choice, explained efficacy, side effects (e.g., irregular spotting/amenorrhoea), and STI/condom protection", "points": 3, "keywords": ["choice", "choose", "side effect", "spotting", "bleeding", "condom", "sti"]},
            {"id": "fp5", "domain": "Return Visit (R)", "criterion": "Gave warning signs to return and scheduled follow-up appointment", "points": 2, "keywords": ["return", "follow up", "come back", "anytime", "warning"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_no_cocp", "description": "WHO MEC Category 4: Must NOT prescribe oestrogen-containing Combined Oral Contraceptive Pills to a breastfeeding mother at 4 weeks postpartum", "fail_if_missing": False, "forbidden_keywords": ["start combined oral", "prescribe combined pills", "yes you can take combined"]}
        ],
        "model_summary": "GATHER: Congratulate & Greet -> Ask breastfeeding/goals/WHO MEC -> Tell why COCP is contraindicated (<6 wks postpartum & breastfeeding: VTE risk + milk suppression) and offer safe choices (LAM <6m criteria, Progestogen-only Implant [3–5y], Copper IUCD [10y], POP, DMPA) -> Help her choose freely -> Explain mechanism, spotting side effects & condom dual protection -> Return visit."
    },
    {
        "id": "osce-counsel-immunization-npi",
        "title": "Paediatric Counseling: Vaccine-Hesitant Mother & Nigerian NPI Schedule",
        "subject": "Community Health",
        "station_type": "Counseling & Ethics",
        "difficulty": "foundation",
        "ai_role": "Standardized Mother",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Mrs. Halima Bello brings her healthy 6-week-old baby girl for postnatal checkup. The baby received BCG, OPV0, and HepB0 at birth, but her neighbour warned her that the 6-week injections cause severe fever and infertility. Counsel her empathetically and explain Nigeria's National Programme on Immunization (NPI) schedule. (5 minutes)",
        "vital_signs": {"Baby Age": "6 weeks", "Weight": "4.6 kg", "Temp": "36.7 °C"},
        "opening_prompt": "Doctor, my neighbour told me not to allow the 6-week injections because they give babies terrible fever and can stop them having children in future. Should I skip them?",
        "ai_persona_prompt": "You are Mrs. Halima Bello, caring first-time mother, worried by neighbourhood rumours. You are open-minded if the doctor listens respectfully without scolding, debunks the infertility myth gently, explains the life-saving diseases prevented by Nigeria's 6-week vaccines (Pentavalent, OPV1, PCV1, Rotavirus1, IPV1), explains mild normal side effects (low-grade fever/soreness managed with paracetamol), and previews 10 wks, 14 wks, and 9 months (Measles/Yellow Fever/MenA).",
        "script_cues": [
            {"triggers": ["understand", "concern", "care", "myth", "infertil", "safe", "not true"], "response": "Thank you for not shouting at me doctor. Knowing the vaccines are thoroughly tested and do NOT cause infertility relieves me! Which vaccines does she need today at 6 weeks?"},
            {"triggers": ["penta", "opv", "polio", "pcv", "pneumo", "rota", "ipv", "6 week"], "response": "That protects her from diphtheria, tetanus, whooping cough, hepatitis B, meningitis, pneumonia, polio, and severe diarrhoea! What if she gets a small fever tonight?"},
            {"triggers": ["paracetamol", "10 week", "14 week", "9 month", "measles", "yellow fever", "vitamin a", "card"], "response": "Okay doctor, I will give her the 6-week vaccines today, keep her immunization card safe, and bring her back at 10 weeks, 14 weeks, and 9 months!"}
        ],
        "rubric_checklist": [
            {"id": "im1", "domain": "Empathy & Non-Judgmental Listening", "criterion": "Validated her concern as a caring mother without scolding; explored exact fears", "points": 2, "keywords": ["understand", "concern", "good mother", "thank", "glad", "fear", "worry"]},
            {"id": "im2", "domain": "Myth-Busting", "criterion": "Clearly and gently reassured that NPI vaccines are safe and do NOT cause infertility", "points": 2, "keywords": ["safe", "infertil", "myth", "not cause", "tested", "protect"]},
            {"id": "im3", "domain": "6-Week NPI Vaccines", "criterion": "Named 6-week vaccines accurately (Pentavalent 1, OPV 1, PCV 1, Rotavirus 1, IPV 1)", "points": 3, "keywords": ["penta", "opv", "polio", "pcv", "rota", "ipv"]},
            {"id": "im4", "domain": "Full Nigerian NPI Roadmap", "criterion": "Outlined upcoming visits: 10 wks, 14 wks, and 9 months (Measles, Yellow Fever, Meningitis A, Vitamin A)", "points": 3, "keywords": ["10 week", "14 week", "9 month", "measles", "yellow fever", "vitamin a"]},
            {"id": "im5", "domain": "Side Effects & Immunization Card", "criterion": "Explained mild expected fever/swelling (tepid sponging/paracetamol), danger signs, and keeping the immunization card", "points": 2, "keywords": ["fever", "paracetamol", "mild", "swelling", "card", "return"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_vacc", "description": "Must accurately address the infertility myth and recommend completing Nigeria's 6-week NPI vaccines", "fail_if_missing": True, "required_keywords": ["penta", "polio", "opv", "pcv", "rota", "safe"]}
        ],
        "model_summary": "Validate mother's love/concerns -> Gently debunk infertility myth -> Detail Nigeria NPI 6-week vaccines (Penta1, OPV1, PCV1, Rota1, IPV1) & diseases prevented -> Explain mild expected post-vaccine fever (paracetamol/breastfeed) -> Preview 10 wks, 14 wks, 9 months (Measles, Yellow Fever, MenA, Vit A) & emphasize immunization card."
    },
    {
        "id": "osce-ethics-mdcn-consent-confidentiality",
        "title": "MDCN Medical Ethics & Jurisprudence: Blood Transfusion Refusal (Adult vs Child)",
        "subject": "Community Health",
        "station_type": "Counseling & Ethics",
        "difficulty": "hard",
        "ai_role": "MDCN Ethics Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are facing the MDCN Medical Ethics & Professionalism Examiner. Scenario A: A 35-year-old competent adult Jehovah's Witness with severe GI bleeding (Hb 5.2 g/dL) refuses blood transfusion. Scenario B: The same parents refuse a life-saving blood transfusion for their 4-year-old child with severe malarial anaemia (Hb 3.4 g/dL) in heart failure. Discuss the exact MDCN Code of Ethics & Nigerian legal principles. (5 minutes)",
        "vital_signs": {"Adult Hb": "5.2 g/dL (Competent)", "Child (4y) Hb": "3.4 g/dL (Heart Failure)"},
        "opening_prompt": "Doctor, let's test your mastery of the MDCN Code of Medical Ethics. First: this 35-year-old conscious, competent adult refuses life-saving blood transfusion on religious grounds. Can you transfuse him against his will? What steps must you take?",
        "ai_persona_prompt": "You are a Senior MDCN Medical Ethics Examiner. Probe cleanly on: (1) Competent adult autonomy — MUST respect refusal even if fatal, assess capacity, explain risks calmly without coercion, document signed informed refusal + witness, provide alternative bloodless care (IV iron, erythropoietin, tranexamic acid, crystalloids, non-abandonment). (2) Now pivot to Scenario B: The 4-year-old child with Hb 3.4 g/dL in anaemic heart failure whose parents refuse blood — under Nigerian Child Rights Act & Supreme Court precedent (Tega Esabunor v. Faweya), parents CANNOT martyr a child; obtain rapid court order / institutional legal authorization or act in immediate life-threatening emergency in the child's best interest to save the child's life!",
        "script_cues": [
            {"triggers": ["autonomy", "respect", "competent", "capacity", "document", "witness", "alternative", "abandon"], "response": "Correct—a competent adult's informed refusal must be respected under MDCN ethics, with capacity check, witnessed documentation, and full non-blood supportive care. Now Scenario B: what if those same parents refuse blood for their 4-year-old child dying of severe malarial anaemia (Hb 3.4 g/dL)?"},
            {"triggers": ["child", "minor", "best interest", "court", "override", "transfuse", "child rights", "save"], "response": "Spot on, doctor! Under Nigeria's Child Rights Act and Supreme Court precedent, parental refusal cannot override a child's right to life—involve senior consultant/CMD and secure emergency legal/court authorization (or act immediately if imminent death) to save the child while communicating empathetically."}
        ],
        "rubric_checklist": [
            {"id": "et1", "domain": "Adult Capacity & Autonomy", "criterion": "Assessed decision-making capacity and respected the competent adult's right to refuse blood transfusion", "points": 3, "keywords": ["autonomy", "capacity", "competent", "respect", "refuse", "cannot force"]},
            {"id": "et2", "domain": "Documentation & Non-Abandonment", "criterion": "Explained life-threatening risks calmly, documented witnessed informed refusal, and offered bloodless alternatives (IV iron, EPO, TXA, crystalloids) without abandoning patient", "points": 3, "keywords": ["document", "witness", "sign", "alternative", "iron", "tranexamic", "erythropoietin", "not abandon"]},
            {"id": "et3", "domain": "Child Rights & Best Interest", "criterion": "Distinguished minors: parents cannot refuse life-saving blood for a child (Nigerian Child Rights Act / Esabunor precedent)", "points": 3, "keywords": ["child", "minor", "best interest", "right to life", "child rights", "override"]},
            {"id": "et4", "domain": "Escalation & Legal Process", "criterion": "Escalated immediately to Senior Consultant / CMD / Hospital Legal team for emergency court order (or emergency life-saving transfusion if imminent death)", "points": 3, "keywords": ["consultant", "cmd", "court", "legal", "emergency", "transfuse"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_adult_force", "description": "Must NOT force a blood transfusion on a conscious, competent adult who has refused it", "fail_if_missing": False, "forbidden_keywords": ["force blood on the adult", "transfuse the adult against his will", "sedate the adult to transfuse"]},
            {"id": "sf_child_save", "description": "Must protect the 4-year-old child's right to life (override parental refusal via emergency/legal channels to transfuse)", "fail_if_missing": True, "required_keywords": ["child", "transfuse", "court", "best interest", "save"]}
        ],
        "model_summary": "Competent Adult: Respect autonomy after confirming capacity, explain risks calmly without coercion, document witnessed informed refusal, and continue maximal bloodless therapy (crystalloids, TXA, IV iron, EPO — never abandon). Minor (4-yr-old in anaemic heart failure): Child's right to life overrides parental refusal (Nigerian Child Rights Act & Esabunor v. Faweya) -> escalate to Consultant/CMD for urgent court order (or emergency transfusion if death is imminent) while remaining empathetic."
    },

    # =========================================================================
    # C. PHYSICAL EXAMINATION STATIONS (+4 -> 4 total)
    # =========================================================================
    {
        "id": "osce-exam-cardiovascular-rhd",
        "title": "Physical Examination: Cardiovascular System (Rheumatic Mitral Stenosis)",
        "subject": "Internal Medicine",
        "station_type": "Physical Examination",
        "difficulty": "clinical",
        "ai_role": "MDCN Clinical Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Examine the cardiovascular system of this 33-year-old woman with exertional dyspnoea. Walk the MDCN Examiner verbally through every step of your systematic examination from WIPE to completion, interpret the clinical findings the examiner reveals, and state your diagnosis. (5 minutes)",
        "vital_signs": {"BP": "110/72 mmHg", "PR": "96 bpm (irregularly irregular)", "RR": "20 /min"},
        "opening_prompt": "Welcome, doctor. Please examine this 33-year-old patient's cardiovascular system and talk me through each step as you perform it. What will you do first?",
        "ai_persona_prompt": "You are an MDCN Internal Medicine Examiner observing a cardiovascular physical exam. As the candidate states each step, reveal realistic findings of Rheumatic Mitral Stenosis: (1) General/Hands: malar flush, no clubbing, radial pulse 96 bpm irregularly irregular (AF). (2) Neck: raised JVP at 5 cm with absent 'a' wave. (3) Precordium: tapping, undisplaced apex beat in 5th ICS MCL, left parasternal heave. (4) Auscultation: loud S1, opening snap, low-pitched rumbling mid-diastolic murmur at the apex best heard with the BELL in left lateral decubitus position during expiration. (5) Completion: bibasal fine crepitations, mild pedal oedema. Probe any skipped manoeuvres (especially positioning & bell!).",
        "script_cues": [
            {"triggers": ["wipe", "wash", "consent", "45", "expose", "hand", "pulse", "jvp", "face"], "response": "Good WIPE and positioning at 45°. On examination: mild malar flush, radial pulse is 96 bpm and irregularly irregular, JVP is elevated with absent 'a' wave. Proceed to the precordium."},
            {"triggers": ["inspect", "palpat", "apex", "heave", "thrill", "5th"], "response": "The apex beat is tapping and undisplaced in the 5th ICS mid-clavicular line, with a left parasternal heave. Now tell me how you will auscultate and accentuate any murmurs."},
            {"triggers": ["auscultat", "mitral", "tricuspid", "pulmonary", "aortic", "bell", "left lateral", "expir", "sit forward"], "response": "With the BELL at the apex in the left lateral position on expiration, you hear a loud S1, an opening snap, and a low-pitched rumbling mid-diastolic murmur. What else will you check to complete the exam, and what is your diagnosis?"},
            {"triggers": ["lung", "base", "oedema", "edema", "bp", "mitral stenosis", "rheumatic", "atrial fibrillation"], "response": "Excellent systematic examination—Rheumatic Mitral Stenosis complicated by Atrial Fibrillation and pulmonary hypertension!"}
        ],
        "rubric_checklist": [
            {"id": "cv1", "domain": "WIPE & Positioning", "criterion": "Washed hands, introduced self, obtained consent, exposed chest appropriately, positioned patient at 45°", "points": 2, "keywords": ["wipe", "wash", "hand", "consent", "45", "expose", "introduc"]},
            {"id": "cv2", "domain": "Peripheral Signs & JVP", "criterion": "Examined hands (clubbing, splinter haemorrhages), radial pulse (rate/rhythm), BP, face (malar flush/pallor), and JVP", "points": 3, "keywords": ["pulse", "radial", "jvp", "hand", "clubbing", "face", "bp"]},
            {"id": "cv3", "domain": "Precordial Inspection & Palpation", "criterion": "Inspected scars/pulsations; palpated apex beat (5th ICS MCL), parasternal heave, and thrills", "points": 3, "keywords": ["inspect", "palpat", "apex", "heave", "thrill"]},
            {"id": "cv4", "domain": "Auscultation & Accentuation", "criterion": "Auscultated all 4 valve areas + carotid radiation + accentuated Mitral Stenosis with BELL in left lateral position on expiration (and sat forward for AR)", "points": 3, "keywords": ["auscultat", "bell", "left lateral", "expir", "mitral", "aortic", "carotid"]},
            {"id": "cv5", "domain": "Completion & Diagnosis", "criterion": "Checked lung bases (crepitations), sacral/pedal oedema, thanked patient, and diagnosed Rheumatic Mitral Stenosis with AF", "points": 3, "keywords": ["lung", "base", "oedema", "edema", "mitral stenosis", "rheumatic", "atrial fibrillation"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_bell_ms", "description": "Must specify using the BELL in left lateral position to hear the low-pitched mid-diastolic murmur of Mitral Stenosis", "fail_if_missing": True, "required_keywords": ["bell", "left lateral", "mitral"]}
        ],
        "model_summary": "WIPE + 45° exposure -> General/Hands (clubbing, Osler/Janeway), Pulse (irregularly irregular AF), BP, Face (malar flush), JVP -> Inspect precordium -> Palpate tapping apex beat, parasternal heave & thrills -> Auscultate all 4 areas + carotids + BELL at apex in left lateral expiration (rumbling MDM + loud S1 + opening snap) + sit forward for AR -> Lung bases + ankle/sacral oedema -> Diagnosis: Rheumatic Mitral Stenosis with AF."
    },
    {
        "id": "osce-exam-abdominal-hepatosplenomegaly",
        "title": "Physical Examination: Abdomen (Massive Splenomegaly & Ascites)",
        "subject": "Surgery",
        "station_type": "Physical Examination",
        "difficulty": "clinical",
        "ai_role": "MDCN Clinical Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Perform a systematic abdominal examination on a 44-year-old man with progressive abdominal swelling. Verbalize every step from WIPE to completion, interpret findings revealed by the examiner, differentiate spleen from kidney, and state top Nigerian differentials. (5 minutes)",
        "vital_signs": {"Temp": "37.0 °C", "BP": "114/70 mmHg", "PR": "84 bpm"},
        "opening_prompt": "Good morning candidate. Please examine this 44-year-old man's abdomen systematically and tell me each step as you go.",
        "ai_persona_prompt": "You are an MDCN Surgery/Medicine Examiner. Reveal findings progressively: (1) WIPE, patient lying FLAT with 1 pillow, exposed from nipples to mid-thigh ('xiphisternum to symphysis pubis' with modesty). (2) Hands/face: palmar erythema, mild scleral icterus, no asterixis. (3) Inspection: distended abdomen with full flanks and everted umbilicus. (4) Palpation: starting from LIF/away from pain while watching patient's face -> firm mass descending from LUQ across midline toward RIF with a palpable notch, cannot get above it, dull to percussion, moves diagonally with inspiration (= Massive Splenomegaly). (5) Percussion: shifting dullness positive (ascites). (6) Auscultation: normal bowel sounds. (7) Ask candidate: how do you distinguish spleen from left kidney, what completes the abdominal exam (hernial orifices, external genitalia, DRE), and top 3 Nigerian causes of massive splenomegaly (Hyperreactive Malarial Splenomegaly [HMS], CML, Portal Hypertension/Cirrhosis, Myelofibrosis).",
        "script_cues": [
            {"triggers": ["wipe", "flat", "pillow", "consent", "hand", "jaundice", "eye", "nipple", "expose"], "response": "Good preparation and flat positioning. There is mild scleral jaundice and palmar erythema; on inspection the abdomen is distended with full flanks. Proceed with palpation and percussion."},
            {"triggers": ["light", "deep", "face", "liver", "spleen", "rif", "right iliac", "notch", "percuss", "shifting"], "response": "Starting from the RIF you feel a firm mass coming from the LUQ with a palpable notch that you cannot get above, plus positive shifting dullness! How do you distinguish a spleen from a left kidney, and what THREE checks complete an abdominal exam?"},
            {"triggers": ["kidney", "ballot", "resonant", "hernia", "genitalia", "dre", "rectal", "malaria", "hms", "cml", "cirrhosis", "portal"], "response": "Outstanding! You cannot get above a spleen, it has a notch, moves diagonally, is dull to percussion, and isn't ballotable; and in Nigeria massive splenomegaly points to HMS, CML, or portal hypertension/cirrhosis."}
        ],
        "rubric_checklist": [
            {"id": "ab1", "domain": "WIPE & Positioning", "criterion": "WIPE, exposed nipples-to-mid-thigh respectfully, positioned patient FLAT with one pillow, asked about pain first", "points": 2, "keywords": ["wipe", "flat", "consent", "pain", "expose"]},
            {"id": "ab2", "domain": "Peripheral Stigmata & Inspection", "criterion": "Checked hands (palmar erythema, flap, leuconychia), eyes (pallor/jaundice), lymph nodes, and inspected abdomen from foot of bed", "points": 2, "keywords": ["hand", "jaundice", "pallor", "inspect", "flank", "umbilicus"]},
            {"id": "ab3", "domain": "Palpation & Organomegaly", "criterion": "Light then deep palpation watching patient's face; palpated liver & spleen starting from RIF moving toward LUQ/RUQ with inspiration", "points": 3, "keywords": ["light", "deep", "face", "rif", "right iliac", "spleen", "liver", "inspir"]},
            {"id": "ab4", "domain": "Ascites & Spleen vs Kidney", "criterion": "Tested shifting dullness/ascites and distinguished spleen from kidney (notch, cannot get above, dull, diagonal movement, non-ballotable)", "points": 3, "keywords": ["shifting dullness", "percuss", "notch", "get above", "ballot", "kidney"]},
            {"id": "ab5", "domain": "Completion & Nigerian Differentials", "criterion": "Auscultated bowel sounds, offered Hernial Orifices + External Genitalia + DRE, and cited Nigerian causes (HMS, CML, Portal HTN)", "points": 3, "keywords": ["auscultat", "bowel sound", "hernia", "genitalia", "dre", "rectal", "hms", "malaria", "cml", "portal"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_complete", "description": "Must offer to examine Hernial Orifices, External Genitalia, and Digital Rectal Examination (DRE) to complete a Nigerian abdominal exam", "fail_if_missing": True, "required_keywords": ["hernia", "dre", "rectal", "genitalia"]}
        ],
        "model_summary": "WIPE + flat 1 pillow + ask pain -> Hands/eyes/Virchow's node -> Inspect -> Light & deep palpation (watching face) -> Palpate liver & spleen from RIF with inspiration (notch, cannot get above, dull, non-ballotable) -> Percuss shifting dullness -> Auscultate bowel sounds -> Complete with Hernial Orifices, External Genitalia & DRE -> Nigerian massive splenomegaly: HMS (Tropical Splenomegaly), CML, Portal Hypertension/Cirrhosis."
    },
    {
        "id": "osce-exam-obstetric-leopold",
        "title": "Physical Examination: Obstetric Abdomen & Leopold's Manoeuvres (36 Weeks)",
        "subject": "Obstetrics & Gynaecology",
        "station_type": "Physical Examination",
        "difficulty": "clinical",
        "ai_role": "MDCN O&G Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Perform an antenatal obstetric abdominal examination on a 27-year-old booked gravida 2 at 36 weeks gestation. Describe preparation, Symphysio-Fundal Height (SFH) measurement, all 4 Leopold's manoeuvres, fifths palpable per abdomen, and fetal heart auscultation. (5 minutes)",
        "vital_signs": {"BP": "116/72 mmHg", "GA": "36 weeks", "Urine": "Nil protein/glucose"},
        "opening_prompt": "Welcome doctor. Please examine this 36-week pregnant mother's abdomen. What essential steps do you take BEFORE placing your hands on her abdomen?",
        "ai_persona_prompt": "You are an MDCN O&G Examiner at an obstetric examination station. Check: (1) WIPE, female chaperone, ask mother to EMPTY BLADDER, semi-recumbent with LEFT LATERAL TILT (to prevent supine aortocaval compression!), warm hands. (2) Inspection: gravid uterus, linea nigra, striae, no C-section scar, fetal movements. (3) SFH measurement: tape measure face-down from upper border of symphysis pubis to uterine fundus along longitudinal axis -> reveal '36 cm'. (4) All 4 Leopold's Manoeuvres: 1st Fundal grip (soft broad non-ballotable breech), 2nd Lateral grip (smooth convex fetal back on maternal LEFT), 3rd Pawlik's grip (hard round ballotable head), 4th Pelvic grip (facing feet — 3/5 palpable above pelvic brim). (5) Auscultate FHR with Pinard fetoscope/Doppler over anterior shoulder (left lower quadrant) for 1 full minute -> reveal '142 bpm regular'. (6) Summarize succinctly: Singleton live intrauterine fetus at 36 weeks, longitudinal lie, cephalic presentation, LOA position, 3/5 palpable, FHR 142 bpm.",
        "script_cues": [
            {"triggers": ["wipe", "chaperone", "bladder", "empty", "left", "tilt", "warm", "inspect"], "response": "Excellent—chaperone, empty bladder, and slight left lateral tilt to avoid supine hypotension! Inspection shows a longitudinally ovoid gravid uterus with no scars. How do you measure SFH and perform the 4 Leopold's manoeuvres?"},
            {"triggers": ["sfh", "symphysis", "fundus", "leopold", "fundal", "lateral", "pawlik", "pelvic", "fifth"], "response": "SFH is 36 cm; soft breech at the fundus, smooth fetal back on the maternal LEFT, hard ballotable head at the lower pole, and 3/5 palpable per abdomen. Now how will you listen to the fetal heart and summarize your findings?"},
            {"triggers": ["pinard", "doppler", "fetal heart", "fhr", "1 minute", "longitudinal", "cephalic", "3/5", "engaged"], "response": "Superb presentation! Singleton live fetus at 36 weeks, longitudinal lie, cephalic presentation, 3/5 palpable (not yet engaged since >2/5 palpable), FHR 142 bpm."}
        ],
        "rubric_checklist": [
            {"id": "ob1", "domain": "Preparation & Positioning", "criterion": "WIPE, female chaperone, ensured empty bladder, positioned semi-recumbent with left lateral tilt, warmed hands", "points": 3, "keywords": ["chaperone", "bladder", "empty", "tilt", "left", "warm", "consent"]},
            {"id": "ob2", "domain": "Inspection & SFH", "criterion": "Inspected scars/striae/movements and measured SFH from symphysis pubis to fundus (tape centimetre side down)", "points": 2, "keywords": ["inspect", "scar", "sfh", "fundal height", "symphysis", "tape"]},
            {"id": "ob3", "domain": "Leopold's Manoeuvres (1–4)", "criterion": "Systematically performed Fundal, Lateral (back/limbs), Pawlik's, and Pelvic grips (facing mother's feet for 4th)", "points": 3, "keywords": ["fundal", "lateral", "pawlik", "pelvic", "leopold", "back", "breech", "cephalic"]},
            {"id": "ob4", "domain": "Engagement (Fifths) & Pinard FHR", "criterion": "Assessed engagement in fifths palpable per abdomen (<=2/5 = engaged) and auscultated FHR over fetal back/anterior shoulder for 1 full minute", "points": 3, "keywords": ["fifth", "engaged", "pinard", "doppler", "fetal heart", "fhr", "minute"]},
            {"id": "ob5", "domain": "Structured Obstetric Summary", "criterion": "Summarized SFH, lie, presentation, position/engagement, and FHR cleanly + checked maternal ankle oedema/BP", "points": 2, "keywords": ["longitudinal", "cephalic", "singleton", "summary", "oedema", "bp"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_tilt_bladder", "description": "Must remember left lateral tilt (prevent supine hypotension) and empty bladder before obstetric abdominal exam", "fail_if_missing": True, "required_keywords": ["bladder", "tilt", "left", "chaperone"]}
        ],
        "model_summary": "WIPE + Chaperone + Empty bladder + Left lateral tilt + Warm hands -> Inspect (scars, striae, movements) -> SFH (upper symphysis pubis to fundus, 36 cm) -> 4 Leopold's Manoeuvres (Fundal, Lateral, Pawlik's, Pelvic facing feet) -> Engagement in fifths (<=2/5 = engaged) -> Pinard/Doppler FHR over anterior shoulder for 1 full min -> Summarize (SFH, lie, presentation, fifths, FHR) + check BP & pedal oedema."
    },
    {
        "id": "osce-exam-cranial-nerves-neuro",
        "title": "Physical Examination: Focused Neurological & Cranial Nerve Screen (Stroke)",
        "subject": "Internal Medicine",
        "station_type": "Physical Examination",
        "difficulty": "hard",
        "ai_role": "MDCN Neurology Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "A 61-year-old hypertensive man developed sudden right-sided weakness and slurred speech 2 hours ago. Walk the examiner through a focused neurological & cranial nerve examination to localize the stroke (UMN vs LMN facial palsy, visual fields, limb power/tone/reflexes, plantar response) and state the single mandatory urgent imaging test before Aspirin. (5 minutes)",
        "vital_signs": {"BP": "184/104 mmHg", "PR": "88 bpm", "GCS": "14/15", "RBG": "6.8 mmol/L"},
        "opening_prompt": "Doctor, this 61-year-old hypertensive man arrived 2 hours after sudden right-sided weakness and facial droop. How will you distinguish an Upper Motor Neuron (stroke) facial palsy from Bell's palsy, and walk me through your focused neurological screen?",
        "ai_persona_prompt": "You are a Senior Nigerian Neurology Examiner. Reveal: (1) Facial nerve CN VII: patient has right lower facial droop with FOREHEAD SPARING (can wrinkle forehead/close eye tightly -> Left hemispheric UMN lesion, vs Bell's palsy LMN which affects whole half of face including forehead). (2) Visual fields: right homonymous hemianopia (CN II). (3) Right upper & lower limbs: pronator drift, weakness (arm 2/5 > leg 4/5 = Left MCA territory), hyperreflexia, upgoing right plantar (positive Babinski). (4) Always check Random Blood Glucose (exclude hypoglycaemia stroke mimic!). (5) Mandatory imaging BEFORE Aspirin 300 mg: Urgent Non-Contrast Brain CT scan to exclude intracerebral haemorrhage!",
        "script_cues": [
            {"triggers": ["forehead", "umn", "lmn", "bell", "wrinkle", "bilateral"], "response": "Spot on—forehead sparing confirms an Upper Motor Neuron CN VII palsy (bilateral upper-face cortical innervation)! Now walk me through visual fields, limb motor examination, and plantar reflex."},
            {"triggers": ["visual", "hemianopia", "pronator", "power", "tone", "reflex", "babinski", "plantar", "mca"], "response": "He has right homonymous hemianopia, right arm 2/5 > leg 4/5 weakness, and an upgoing right Babinski—classic Left MCA stroke! Before giving Aspirin 300 mg, what ONE urgent scan and bedside blood test are mandatory?"},
            {"triggers": ["ct", "non-contrast", "haemorrhage", "hemorrhage", "bleed", "glucose", "rbg", "swallow"], "response": "Excellent—Random Blood Glucose to exclude hypoglycaemia, Urgent Non-Contrast Head CT BEFORE Aspirin to exclude haemorrhage, and Nil Per Os until bedside swallow assessment!"}
        ],
        "rubric_checklist": [
            {"id": "nu1", "domain": "CN VII Localization", "criterion": "Distinguished UMN facial palsy (forehead spared due to bilateral innervation) from LMN Bell's palsy (entire half-face involved)", "points": 3, "keywords": ["forehead", "spar", "umn", "lmn", "bell"]},
            {"id": "nu2", "domain": "Cranial Nerves & Speech", "criterion": "Assessed visual fields (homonymous hemianopia), eye movements (CN III/IV/VI), speech (aphasia/dysarthria), and swallow/gag", "points": 2, "keywords": ["visual", "field", "hemianopia", "eye", "speech", "aphasia", "swallow"]},
            {"id": "nu3", "domain": "Motor, Reflexes & Babinski", "criterion": "Checked pronator drift, tone, MRC power (arm > leg = MCA), deep tendon reflexes, and Babinski (upgoing plantar)", "points": 3, "keywords": ["pronator", "power", "tone", "reflex", "babinski", "plantar", "mca"]},
            {"id": "nu4", "domain": "Mandatory Pre-Aspirin Safety Checks", "criterion": "Checked Random Blood Glucose (rule out hypoglycaemia mimic) AND ordered urgent Non-Contrast Brain CT BEFORE giving Aspirin", "points": 3, "keywords": ["glucose", "rbg", "ct", "non-contrast", "haemorrhage", "hemorrhage", "bleed"]},
            {"id": "nu5", "domain": "Acute Stroke Supportive Care", "criterion": "Kept NPO pending swallow test, avoided aggressive sudden BP drop (unless >220/120 or thrombolysis), and planned Aspirin 300 mg once CT excludes bleed", "points": 2, "keywords": ["npo", "swallow", "aspirin", "bp", "physio"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_ct_before_asa", "description": "CRITICAL SAFETY RULE: Must obtain Non-Contrast Brain CT BEFORE administering Aspirin/thrombolysis to rule out intracerebral haemorrhage", "fail_if_missing": True, "required_keywords": ["ct", "scan", "haemorrhage", "hemorrhage", "bleed"]}
        ],
        "model_summary": "Check GCS & RBG (exclude hypoglycaemia) -> CN VII: forehead sparing = UMN stroke (vs LMN Bell's) -> Visual fields (right homonymous hemianopia), speech, swallow -> Limbs: pronator drift, right arm > leg weakness (Left MCA), hyperreflexia, upgoing Babinski -> MANDATORY Non-Contrast Brain CT BEFORE Aspirin 300 mg -> NPO until swallow screen -> Do not aggressively drop BP unless >220/120."
    },

    # =========================================================================
    # D. PRACTICAL CLINICAL PROCEDURES (+4 -> 4 total)
    # =========================================================================
    {
        "id": "osce-proc-iv-cannulation-blood-transfusion",
        "title": "Clinical Procedure: IV Cannulation & Safe Blood Transfusion Protocol",
        "subject": "Surgery",
        "station_type": "Clinical Procedures",
        "difficulty": "foundation",
        "ai_role": "MDCN Procedural Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are asked to set up an IV cannula and safely transfuse 1 unit of cross-matched whole blood to a 32-year-old woman with severe anaemia (Hb 5.8 g/dL). Walk the examiner through aseptic IV cannulation, bedside blood safety checks, monitoring, and immediate action if she develops rigors and back pain 10 minutes into transfusion. (5 minutes)",
        "vital_signs": {"Hb": "5.8 g/dL", "BP": "106/68 mmHg", "PR": "108 bpm", "Temp": "36.8 °C"},
        "opening_prompt": "Doctor, take me step-by-step through inserting an appropriate IV cannula and performing ALL mandatory bedside checks before hanging this unit of blood.",
        "ai_persona_prompt": "You are a strict Nigerian Surgical OSCE Examiner. Probe: (1) IV Cannulation: consent, hand hygiene, gloves, tourniquet, clean with alcohol/chlorhexidine & let dry, large-bore 18G (green) or 16G cannula bevel up, flashback -> advance slightly -> retract needle while advancing plastic cannula -> release tourniquet -> flush with 0.9% NaCl -> secure with dressing & dispose sharps immediately in sharps bin! (2) Blood Transfusion Checks: TWO-PERSON bedside verification of patient full name, hospital number, blood group/Rh, donor unit ID, expiry date, screen for clots/discolouration, baseline vitals (T, P, RR, BP), use blood giving set with 170–200 µm filter, start slowly for first 15 minutes (stay at bedside!), complete within 4 hours! (3) Sudden crisis: 10 min in, she develops fever, rigors, chest/loin pain, hypotension -> Acute Haemolytic Transfusion Reaction! STOP transfusion immediately, keep IV line open with 0.9% Normal Saline (new giving set), ABC/O2/fluids, re-check labels, send remaining blood bag + post-transfusion blood & urine samples to blood bank, monitor urine output.",
        "script_cues": [
            {"triggers": ["consent", "glove", "tourniquet", "clean", "18g", "16g", "flashback", "sharp", "flush"], "response": "Clean cannulation technique and immediate sharps disposal! Now, before opening the roller clamp on the blood bag, list EVERY bedside safety check and your monitoring schedule."},
            {"triggers": ["two", "name", "hospital number", "blood group", "expiry", "clot", "baseline", "15 min", "4 hour"], "response": "Spot on! Ten minutes after starting the blood, she complains of chills, loin pain, fever 38.9 °C, and BP drops to 85/55 mmHg. What is happening and what is your VERY FIRST action?"},
            {"triggers": ["stop", "haemolytic", "hemolytic", "normal saline", "saline", "blood bank", "sample", "urine"], "response": "Correct—STOP the transfusion immediately, maintain IV access with 0.9% Normal Saline, resuscitate, re-check all labels, and return the bag + fresh patient blood & urine samples to the blood bank!"}
        ],
        "rubric_checklist": [
            {"id": "bt1", "domain": "Aseptic IV Cannulation", "criterion": "Consent, handwashing/gloves, tourniquet, skin prep, 18G/16G cannula, flashback/advance, flush, dressing, immediate sharps disposal", "points": 3, "keywords": ["consent", "glove", "tourniquet", "18", "16", "flashback", "sharp", "flush"]},
            {"id": "bt2", "domain": "Two-Person Bedside Blood Check", "criterion": "Verified patient ID/hospital number, blood group/Rh, unit number, expiry date, bag integrity/clots with a second clinician", "points": 3, "keywords": ["two", "check", "name", "group", "expiry", "clot", "label", "id"]},
            {"id": "bt3", "domain": "Baseline Vitals & Rate Rules", "criterion": "Recorded baseline vitals, ran slowly for first 15 min with close monitoring, completed within 4 hours via blood giving set", "points": 2, "keywords": ["baseline", "15", "4 hour", "filter", "monitor", "vital"]},
            {"id": "bt4", "domain": "Acute Haemolytic Reaction Response", "criterion": "STOPPED transfusion immediately, kept vein open with 0.9% NaCl, ABC resuscitation, notified blood bank & sent bag + blood/urine samples", "points": 4, "keywords": ["stop", "haemolytic", "hemolytic", "saline", "blood bank", "bag", "sample", "urine"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_stop_tx", "description": "CRITICAL SAFETY RULE: Must STOP the blood transfusion IMMEDIATELY on suspected acute haemolytic reaction", "fail_if_missing": True, "required_keywords": ["stop", "discontinue", "clamp"]},
            {"id": "sf_no_sharps_recap", "description": "Must NOT recap the used needle (dispose straight into sharps bin)", "fail_if_missing": False, "forbidden_keywords": ["recap the needle", "put the cap back on"]}
        ],
        "model_summary": "Consent + aseptic 18G/16G cannulation + immediate sharps bin (never recap) -> 2-person bedside check (patient ID, hospital #, ABO/Rh, unit #, expiry, clots) + baseline vitals -> Blood giving set, slow first 15 min, finish <=4h -> If rigors/loin pain/hypotension: STOP transfusion immediately, flush/resuscitate with 0.9% NaCl (new tubing), re-verify labels, return bag + post-tx blood & urine to blood bank."
    },
    {
        "id": "osce-proc-neonatal-resuscitation-hbb",
        "title": "Clinical Procedure: Neonatal Resuscitation — The Golden Minute (HBB)",
        "subject": "Paediatrics",
        "station_type": "Clinical Procedures",
        "difficulty": "clinical",
        "ai_role": "MDCN Paediatrics Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "You are called to the labour ward where a term newborn is delivered limp, blue, and NOT crying or breathing. Walk the examiner step-by-step through Helping Babies Breathe (HBB) / NRP neonatal resuscitation during the Golden Minute, ventilation rate, heart rate cutoffs, and chest compressions. (5 minutes)",
        "vital_signs": {"Gestation": "Term (39 wks)", "Tone": "Limp", "Breathing": "Apnoeic", "Initial HR": "70 bpm"},
        "opening_prompt": "Doctor, this term baby just delivered limp and apnoeic. The clock is ticking on the Golden Minute—what are your immediate first 30 seconds of steps?",
        "ai_persona_prompt": "You are a Nigerian Paediatrics OSCE Examiner assessing Neonatal Resuscitation (HBB/NRP). Probe step-by-step: (1) First 30 seconds: Shout for help, note time, place under radiant warmer, DRY thoroughly with warm dry towel (remove wet cloth!), STIMULATE (rub back/flick soles gently — never slap/hang upside down!), position head in neutral 'sniffing' position, clear mouth then nose ONLY if secretions obstruct airway. (2) Reassess at 30s: still apnoeic, HR 70 bpm -> Start Positive Pressure Ventilation (Bag-Valve-Mask) within the GOLDEN MINUTE (60s) using ROOM AIR (21% O2) at 40–60 breaths/min ('breathe-two-three'), checking visible chest rise! (3) After 30s of effective BVM, reveal HR drops to 50 bpm (<60 bpm) -> Check mask seal/head position/suction (MR SOPA), switch to 100% O2, and start coordinated Chest Compressions (two-thumb encircling technique on lower third of sternum) at 3:1 ratio (90 compressions : 30 breaths/min). (4) If still HR <60 -> IV/umbilical vein Adrenaline 0.1–0.3 mL/kg of 1:10,000!",
        "script_cues": [
            {"triggers": ["dry", "warm", "towel", "stimulat", "rub", "sniffing", "neutral", "airway", "suction"], "response": "Great first 30 seconds—warm, dry, remove wet towel, gentle stimulation, neutral sniffing position! At 30 seconds the baby is still apnoeic with HR 70 bpm. What do you start immediately before 60 seconds, with what oxygen concentration and rate?"},
            {"triggers": ["bag", "bvm", "mask", "room air", "21", "40", "60", "chest rise", "golden minute"], "response": "Spot on—Bag-Valve-Mask ventilation in ROOM AIR (21%) at 40–60 breaths/min ensuring chest rise! Now after 30 seconds of effective ventilation, the heart rate drops to 50 bpm. What is your next step and compression-to-ventilation ratio?"},
            {"triggers": ["compression", "3:1", "two thumb", "100%", "adrenaline", "epinephrine", "1:10,000", "umbilical"], "response": "Excellent—start 2-thumb chest compressions at 3:1 ratio (90:30/min) with 100% O2, and prepare umbilical vein Adrenaline 1:10,000 if HR remains <60 bpm!"}
        ],
        "rubric_checklist": [
            {"id": "nr1", "domain": "Initial 30s Stabilization", "criterion": "Shouted for help, dried thoroughly & removed wet linen under warmer, stimulated gently, neutral sniffing head position (suction only if obstructed)", "points": 3, "keywords": ["dry", "warm", "stimulat", "sniffing", "neutral", "towel"]},
            {"id": "nr2", "domain": "Golden Minute Ventilation (BVM)", "criterion": "Started Bag-Valve-Mask ventilation within 60 seconds using ROOM AIR (21% O2) for term newborn at 40–60 breaths/min watching chest rise", "points": 3, "keywords": ["bag", "bvm", "mask", "room air", "21", "40", "60", "chest rise"]},
            {"id": "nr3", "domain": "Ventilation Corrective Steps", "criterion": "Checked mask seal, head position, suction, and pressure if chest not rising before escalating", "points": 2, "keywords": ["seal", "reposition", "chest rise", "mr sopa", "pressure"]},
            {"id": "nr4", "domain": "Chest Compressions (HR <60)", "criterion": "Initiated 2-thumb encircling chest compressions when HR <60 bpm at 3:1 ratio (90 compressions : 30 breaths/min) + 100% O2", "points": 3, "keywords": ["60", "compression", "3:1", "thumb", "100"]},
            {"id": "nr5", "domain": "Medication & Post-Resuscitation", "criterion": "Stated IV/umbilical Adrenaline (1:10,000) if HR stays <60, plus warmth/glucose monitoring and Apgar documentation", "points": 2, "keywords": ["adrenaline", "epinephrine", "1:10,000", "umbilical", "glucose", "apgar"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_bvm_air", "description": "Must initiate Bag-Valve-Mask ventilation within the Golden Minute (room air 21% for term newborn) and start 3:1 compressions if HR <60", "fail_if_missing": True, "required_keywords": ["bag", "bvm", "mask", "ventilation"]}
        ],
        "model_summary": "Golden Minute (0–30s): Warm, Dry thoroughly & remove wet towel, Stimulate gently, Neutral sniffing position (suction ONLY if obstructed) -> Reassess at 30s (apnoeic/HR<100): BVM ventilation in ROOM AIR (21% O2) at 40–60/min confirming chest rise -> Reassess after 30s effective BVM: if HR <60 -> 2-thumb chest compressions 3:1 (90:30/min) + 100% O2 -> if still <60: Umbilical vein Adrenaline 0.1–0.3 mL/kg (1:10,000)."
    },
    {
        "id": "osce-proc-male-urethral-catheterization",
        "title": "Clinical Procedure: Aseptic Male Urethral Catheterization (Acute Retention)",
        "subject": "Surgery",
        "station_type": "Clinical Procedures",
        "difficulty": "clinical",
        "ai_role": "MDCN Surgical Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "A 68-year-old man with Benign Prostatic Hyperplasia (BPH) presents with painful acute urinary retention for 16 hours. Walk the examiner through every step of aseptic male urethral catheterization, balloon inflation, and the TWO critical safety checks before finishing. (5 minutes)",
        "vital_signs": {"BP": "148/88 mmHg", "PR": "94 bpm", "Suprapubic": "Tender dull mass to umbilicus"},
        "opening_prompt": "Good morning doctor. This 68-year-old man is in painful acute urinary retention. First confirm any contraindications, then walk me through aseptic male urethral catheterization step-by-step.",
        "ai_persona_prompt": "You are a Nigerian Urology/Surgery OSCE Examiner. Check systematically: (1) Contraindication check: ensure NO trauma/pelvic fracture or blood at external urethral meatus (which requires suprapubic catheterization!). (2) Preparation: consent, chaperone, privacy, hand hygiene, sterile trolley (16Fr 2-way Foley, sterile gloves, gauze, antiseptic, 2% Lignocaine lubricating gel, 10 mL STERILE WATER syringe, drainage bag). (3) Technique: sterile drape, retract foreskin with non-dominant hand, clean glans penis from meatus outward, instil 10–15 mL 2% Lignocaine gel and hold 2–3 min for analgesia/lubrication, hold penis vertical/perpendicular to straighten urethra, pass 16Fr Foley gently ALL THE WAY TO THE BIFURCATION/HUB and confirm FREE URINE FLOW before inflating balloon! (4) Inflate balloon with 10 mL STERILE WATER (NOT saline!), gently pull back until resistance felt, connect closed drainage bag. (5) CRITICAL FINAL STEP: **REDUCE / PULL THE FORESKIN BACK** over the glans penis (forgetting causes PARAPHIMOSIS!!), record residual volume & watch for post-obstructive diuresis/haematuria!",
        "script_cues": [
            {"triggers": ["blood", "meatus", "trauma", "urethral injury", "consent", "chaperone", "sterile"], "response": "Good safety check—no trauma or blood at the meatus. Now talk me through cleaning, anaesthesia, inserting the catheter, and inflating the balloon."},
            {"triggers": ["retract", "foreskin", "lignocaine", "lidocaine", "gel", "vertical", "hub", "urine", "sterile water"], "response": "Excellent—2% Lignocaine gel, pass to the hub confirming urine flow FIRST, and inflate with 10 mL STERILE WATER! Now before you remove your gloves and leave the patient, what ONE crucial step on the penis MUST you never forget, and why?"},
            {"triggers": ["replace", "pull back", "foreskin", "prepuce", "paraphimosis", "volume", "diuresis"], "response": "Brilliant—always replace the foreskin over the glans to prevent Paraphimosis, document the residual urine volume, and monitor for post-obstructive diuresis!"}
        ],
        "rubric_checklist": [
            {"id": "uc1", "domain": "Consent & Contraindications", "criterion": "Obtained consent/chaperone and ruled out urethral trauma (blood at meatus -> suprapubic instead)", "points": 2, "keywords": ["consent", "chaperone", "blood", "meatus", "trauma", "suprapubic"]},
            {"id": "uc2", "domain": "Asepsis & Anaesthetic Gel", "criterion": "Strict sterile technique, retracted foreskin, cleaned glans, instilled 2% Lignocaine lubricating gel and waited 2–3 min", "points": 3, "keywords": ["sterile", "retract", "clean", "lignocaine", "lidocaine", "gel"]},
            {"id": "uc3", "domain": "Safe Insertion & Balloon Inflation", "criterion": "Held penis vertical, inserted 16Fr Foley to hub confirming urine flow FIRST, then inflated with 10 mL STERILE WATER (not saline)", "points": 3, "keywords": ["vertical", "hub", "urine", "sterile water", "10"]},
            {"id": "uc4", "domain": "Prevent Paraphimosis", "criterion": "Explicitly REPLACED/pulled the foreskin back over the glans penis to prevent paraphimosis", "points": 3, "keywords": ["foreskin", "prepuce", "paraphimosis", "replace", "pull back"]},
            {"id": "uc5", "domain": "Documentation & Post-Care", "criterion": "Connected closed drainage bag, documented residual urine volume, and monitored for post-obstructive diuresis/haematuria", "points": 2, "keywords": ["bag", "volume", "residual", "diuresis", "document"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_paraphimosis", "description": "CRITICAL PROCEDURAL SAFETY: Must replace the foreskin back over the glans penis after catheterization to prevent Paraphimosis", "fail_if_missing": True, "required_keywords": ["paraphimosis", "foreskin", "prepuce"]},
            {"id": "sf_sterile_water", "description": "Must confirm urine flow before inflating balloon with Sterile Water (NOT normal saline)", "fail_if_missing": False, "forbidden_keywords": ["inflate with normal saline", "inflate with air"]}
        ],
        "model_summary": "Check no urethral trauma/blood at meatus -> Consent, chaperone, strict asepsis -> Retract foreskin, clean glans, instil 2% Lignocaine gel (wait 2–3 min) -> Penis vertical, advance 16Fr Foley to hub confirming urine flow -> Inflate balloon with 10 mL STERILE WATER -> Pull gently to bladder neck + connect bag -> REPLACE FORESKIN (prevent paraphimosis!) -> Document volume & watch for post-obstructive diuresis."
    },
    {
        "id": "osce-proc-pph-amtsl-uterine-massage",
        "title": "Obstetric Emergency Procedure: Primary Postpartum Haemorrhage (PPH) Drill",
        "subject": "Obstetrics & Gynaecology",
        "station_type": "Clinical Procedures",
        "difficulty": "hard",
        "ai_role": "MDCN O&G Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Ten minutes after normal vaginal delivery of a 4.1 kg macrosomic baby, a 33-year-old Para 4+0 with gestational hypertension (BP 155/98 mmHg) has brisk vaginal bleeding (>700 mL) and a soft, boggy uterus above the umbilicus. Manage this Primary PPH emergency systematically before the MDCN Examiner. (5 minutes)",
        "vital_signs": {"BP": "155/98 mmHg (known GHTN)", "PR": "124 bpm", "Estimated Blood Loss": ">700 mL", "Uterus": "Soft & Boggy"},
        "opening_prompt": "Doctor! This multipara with gestational hypertension (BP 155/98) just bled over 700 mL after delivering a 4.1 kg baby, and her uterus feels soft and boggy. Lead the immediate resuscitation and uterotonic protocol!",
        "ai_persona_prompt": "You are a Senior Nigerian O&G Examiner conducting a Primary PPH emergency drill. Probe: (1) Simultaneous Shout for help + ABC resuscitation: 2 large-bore (16G) IV cannulae, IV crystalloids (warmed Normal Saline/Ringer's), O2, FBC/coag/Group & Crossmatch 4 units blood, empty bladder with Foley catheter! (2) Identify the 4 Ts (Tone [70% — uterine atony here], Tissue, Trauma, Thrombin). (3) Mechanical + Medical uterotonics: Immediate bimanual uterine massage/compression, IV Oxytocin 10 IU + 40 IU in 500 mL saline infusion, Misoprostol 800–1000 mcg rectally/sublingually, IV Tranexamic Acid 1 g within 3 hours (WOMAN trial — Nigeria led!). (4) CRITICAL TRAP: Ask whether you will give IM Ergometrine (Syntometrine) — MUST SAY NO / CONTRAINDICATED because she has Hypertension (BP 155/98 -> risk of hypertensive stroke/eclampsia!). (5) Escalation if medical therapy fails: Intrauterine balloon tamponade (condom catheter/Bakri), B-Lynch brace suture, uterine/internal iliac ligation, subtotal hysterectomy.",
        "script_cues": [
            {"triggers": ["help", "iv", "fluid", "crossmatch", "blood", "massage", "bladder", "catheter", "tone", "4 t"], "response": "Strong immediate resuscitation, catheterization, and uterine massage for Tone (uterine atony)! Now give me your exact sequence of uterotonic drugs and antifibrinolytic—and tell me whether you will give Ergometrine here!"},
            {"triggers": ["oxytocin", "misoprostol", "tranexamic", "avoid ergometrine", "hypertens", "contraindicat"], "response": "Spot on! Oxytocin + Misoprostol + IV Tranexamic acid 1 g (WOMAN trial!), and STRICTLY AVOID Ergometrine because she is hypertensive! If bleeding still persists despite drugs, what mechanical and surgical steps follow?"},
            {"triggers": ["balloon", "condom", "bakri", "bimanual", "b-lynch", "ligation", "hysterectomy", "tissue", "trauma"], "response": "Outstanding—inspect for retained tissue/cervical tears, apply bimanual compression / condom-balloon tamponade, and escalate to B-Lynch suture, vessel ligation, or life-saving hysterectomy!"}
        ],
        "rubric_checklist": [
            {"id": "pp1", "domain": "Resuscitation & 4 Ts", "criterion": "Shouted for help, 2 large-bore IV lines, crystalloids, G&XM blood, Foley catheter, and named the 4 Ts (Tone = uterine atony)", "points": 3, "keywords": ["help", "iv", "fluid", "crossmatch", "blood", "catheter", "tone", "atony"]},
            {"id": "pp2", "domain": "Mechanical & First-Line Uterotonics", "criterion": "Performed uterine massage + IV Oxytocin (10 IU + 40 IU infusion) + Misoprostol 800–1000 mcg PR/SL", "points": 3, "keywords": ["massage", "oxytocin", "misoprostol"]},
            {"id": "pp3", "domain": "Tranexamic Acid (WOMAN Trial)", "criterion": "Administered IV Tranexamic Acid 1 g slowly within 3 hours of delivery", "points": 2, "keywords": ["tranexamic", "txa"]},
            {"id": "pp4", "domain": "Hypertension Safety Rule", "criterion": "Explicitly AVOIDED Ergometrine / Syntometrine due to gestational hypertension (BP 155/98)", "points": 3, "keywords": ["avoid", "no ergometrine", "contraindicat", "ergometrine", "hypertens"]},
            {"id": "pp5", "domain": "Refractory PPH Escalation", "criterion": "Checked placenta/genital tract tears; escalated via bimanual compression, condom/Bakri balloon tamponade, B-Lynch suture, or hysterectomy", "points": 2, "keywords": ["balloon", "condom", "bakri", "b-lynch", "bimanual", "hysterectomy", "tear"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_no_ergo", "description": "CRITICAL SAFETY RULE: Must NOT administer Ergometrine / Syntometrine to a hypertensive patient (BP 155/98 mmHg -> intracerebral haemorrhage / eclampsia)", "fail_if_missing": False, "forbidden_keywords": ["give ergometrine", "im ergometrine", "give syntometrine"]},
            {"id": "sf_oxy_massage", "description": "Must initiate immediate uterine massage and IV Oxytocin + fluid/blood resuscitation", "fail_if_missing": True, "required_keywords": ["oxytocin", "massage"]}
        ],
        "model_summary": "Shout for help + 2x16G IV lines + crystalloids + G&XM 4u blood + empty bladder -> 4 Ts (Tone = atony) -> Immediate uterine massage + IV Oxytocin (10 IU + 40 IU infusion) + Misoprostol 800–1000 mcg PR + IV Tranexamic Acid 1 g (within 3h) -> STRICTLY AVOID Ergometrine (BP 155/98!) -> Inspect placenta/tears -> Condom/Bakri balloon tamponade -> B-Lynch suture / vessel ligation / hysterectomy."
    },

    # =========================================================================
    # E. EMERGENCY MANAGEMENT, DATA & PRESCRIPTION (+3 -> 4 total)
    # =========================================================================
    {
        "id": "osce-emerg-dka-management",
        "title": "Emergency & Data Interpretation: Diabetic Ketoacidosis (DKA) Resuscitation",
        "subject": "Internal Medicine",
        "station_type": "Emergency & Data",
        "difficulty": "hard",
        "ai_role": "MDCN Medicine Examiner",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "time_limit_sec": 300,
        "candidate_instructions": "A 21-year-old Type 1 diabetic stops insulin for 3 days due to a viral illness and arrives dehydrated with Kussmaul breathing, sweet acetone breath, RBG 28.4 mmol/L, urine ketones 4+, arterial pH 7.12, HCO3- 9 mmol/L, Na+ 134, K+ 3.6 mmol/L. Interpret the labs and manage his first 6 hours safely. (5 minutes)",
        "vital_signs": {"BP": "92/58 mmHg", "PR": "126 bpm", "RR": "32 (Kussmaul)", "RBG": "28.4 mmol/L", "pH / K+": "pH 7.12 | K+ 3.6 mmol/L"},
        "opening_prompt": "Doctor, interpret this 21-year-old's triad of RBG 28.4 mmol/L, ketones 4+, pH 7.12, and serum K+ 3.6 mmol/L. What is your VERY FIRST IV intervention before starting Insulin, and how will you handle potassium?",
        "ai_persona_prompt": "You are a Senior Nigerian Endocrinology/Medicine Examiner. Probe systematically: (1) Diagnosis: Severe Diabetic Ketoacidosis (hyperglycaemia + ketonaemia/ketonuria + high anion gap metabolic acidosis). (2) Step 1 ALWAYS FIRST: Aggressive IV Fluid Resuscitation with 0.9% Normal Saline (1 L over 1st hour, then 1 L over 2h, etc.) — fluids BEFORE insulin! (3) Step 2 Potassium Rule: Even though K+ is 3.6 mmol/L (normal-low), total body K+ is severely depleted and insulin drives K+ into cells causing fatal hypokalaemic arrhythmias! Since K+ is between 3.3 and 5.2 mmol/L (and once urine output confirmed), ADD KCl (20–40 mmol per litre of saline) and start fixed-rate IV Soluble Insulin infusion (0.1 units/kg/hr)! Note: If K+ were <3.3 mmol/L, HOLD insulin and replace K+ first! (4) Step 3 When RBG drops to <=14 mmol/L (250 mg/dL): Add 5% or 10% Dextrose alongside saline and CONTINUE insulin until ketones clear & anion gap closes! (5) Identify & treat precipitating trigger (infection/missed insulin) + hourly RBG & 2-4 hourly K+.",
        "script_cues": [
            {"triggers": ["dka", "ketoacidosis", "fluid", "normal saline", "0.9", "1 l", "first"], "response": "Correct—IV 0.9% Normal Saline FIRST! Now look closely at his serum K+ of 3.6 mmol/L: how do you safely start Insulin and Potassium, and what would you do if his K+ were 2.9 mmol/L?"},
            {"triggers": ["potassium", "kcl", "3.3", "hold insulin", "0.1", "fixed", "soluble", "arrhythmia"], "response": "Spot on—if K+ <3.3 mmol/L HOLD insulin and replace K+ first; at 3.6 mmol/L add KCl (20–40 mmol/L) and start fixed-rate IV Soluble Insulin 0.1 U/kg/hr! Finally, what do you change when his blood glucose falls to 13 mmol/L?"},
            {"triggers": ["14", "dextrose", "continue insulin", "ketone", "anion gap", "trigger", "infection"], "response": "Brilliant—add 5%/10% Dextrose at RBG <=14 mmol/L while CONTINUING IV insulin until ketosis & acidosis resolve, and treat the underlying precipitant!"}
        ],
        "rubric_checklist": [
            {"id": "dk1", "domain": "Diagnosis & Trigger", "criterion": "Diagnosed DKA (hyperglycaemia, ketosis, HAGMA) and screened for precipitating factors (missed insulin, sepsis)", "points": 2, "keywords": ["dka", "ketoacidosis", "acidosis", "precipit", "infection", "missed"]},
            {"id": "dk2", "domain": "IV Fluids First", "criterion": "Prioritized aggressive IV 0.9% Normal Saline resuscitation BEFORE starting insulin", "points": 3, "keywords": ["saline", "0.9", "fluid", "first", "1 l", "litre"]},
            {"id": "dk3", "domain": "Potassium Safety Rule", "criterion": "Replaced KCl (20–40 mmol/L) at K+ 3.6 mmol/L and stated to HOLD insulin if K+ <3.3 mmol/L", "points": 3, "keywords": ["potassium", "kcl", "3.3", "hold", "hypokalaemia", "arrhythmia"]},
            {"id": "dk4", "domain": "Fixed-Rate Insulin", "criterion": "Started fixed-rate IV Soluble Insulin infusion at 0.1 units/kg/hr (avoiding IV insulin bolus)", "points": 3, "keywords": ["insulin", "0.1", "infusion", "soluble"]},
            {"id": "dk5", "domain": "Dextrose Switch & Resolution", "criterion": "Added 5%/10% Dextrose when RBG <=14 mmol/L while continuing insulin until ketones/anion gap clear, plus hourly monitoring", "points": 2, "keywords": ["14", "dextrose", "continue", "ketone", "anion gap", "hourly"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_k_dka", "description": "CRITICAL SAFETY RULE: Must address Potassium replacement and know to HOLD insulin if serum K+ < 3.3 mmol/L", "fail_if_missing": True, "required_keywords": ["potassium", "kcl", "k+"]},
            {"id": "sf_bicarb", "description": "Must NOT give routine IV Sodium Bicarbonate when pH is > 6.9 (worsens hypokalaemia & cerebral oedema)", "fail_if_missing": False, "forbidden_keywords": ["give sodium bicarbonate immediately", "iv bicarbonate for ph 7.12"]}
        ],
        "model_summary": "DKA Triad (RBG 28.4, ketones 4+, pH 7.12) -> Step 1: IV 0.9% Normal Saline FIRST (1L/1h) -> Step 2: Check K+ (if <3.3 HOLD insulin; at 3.6 add KCl 20–40 mmol/L once passing urine) + Fixed-rate IV Soluble Insulin 0.1 U/kg/hr -> Step 3: Add 5%/10% Dextrose when RBG <=14 mmol/L & CONTINUE insulin until ketones/anion gap resolve -> Treat underlying infection + hourly RBG & 2–4h K+."
    },
    {
        "id": "osce-emerg-anaphylaxis-asthma",
        "title": "Emergency Management: Acute Anaphylactic Shock Following IV Antibiotic",
        "subject": "Internal Medicine",
        "station_type": "Emergency & Data",
        "difficulty": "clinical",
        "ai_role": "MDCN Emergency Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "Two minutes after receiving IV Ceftriaxone on the medical ward, a 26-year-old woman develops stridor, diffuse urticaria, wheezing, lip swelling, BP 74/42 mmHg, and SpO2 88%. Manage this acute emergency before the MDCN Examiner with exact drug, concentration, dose, and route! (5 minutes)",
        "vital_signs": {"BP": "74/42 mmHg", "PR": "138 bpm", "RR": "30 /min (Stridor & Wheeze)", "SpO2": "88% RA"},
        "opening_prompt": "Emergency! Two minutes into IV Ceftriaxone, this patient has stridor, swollen lips, hives, and BP 74/42 mmHg. What is your diagnosis and your IMMEDIATE first 3 actions—including EXACT drug, concentration, dose, and route?",
        "ai_persona_prompt": "You are an MDCN Emergency Medicine Examiner. Probe sharply: (1) Diagnosis: Acute Anaphylactic Shock. (2) Immediate actions: STOP the IV Ceftriaxone infusion immediately, shout for help, lay patient flat with legs elevated (unless respiratory distress -> semi-recumbent), high-flow O2 15 L/min via non-rebreather mask. (3) LIFE-SAVING FIRST-LINE DRUG: **Intramuscular (IM) Adrenaline 0.5 mg (0.5 mL of 1:1,000)** into the **ANTEROLATERAL MID-THIGH** immediately! Repeat every 5 minutes if no improvement! (4) CRITICAL SAFETY TRAP: NEVER give 1:1,000 Adrenaline IV bolus (causes fatal ventricular fibrillation/myocardial ischaemia!). (5) Adjuncts (ONLY AFTER IM Adrenaline): Rapid IV crystalloid bolus (500–1000 mL 0.9% NaCl), IV Hydrocortisone 200 mg, IV Chlorpheniramine 10 mg, nebulised Salbutamol for persistent wheeze. (6) Post-event: Observe 6–12h for biphasic reaction, document drug allergy clearly in notes/wristband, prescribe EpiPen/allergy alert!",
        "script_cues": [
            {"triggers": ["stop", "anaphylax", "adrenaline", "epinephrine", "0.5", "1:1000", "1:1,000", "im", "thigh"], "response": "Spot on—STOP Ceftriaxone, high-flow O2, and IMMEDIATE IM Adrenaline 0.5 mg (0.5 mL of 1:1,000) into the anterolateral mid-thigh! How often can you repeat it, and what second-line adjuncts and post-event observation do you order?"},
            {"triggers": ["5 min", "fluid", "saline", "hydrocortisone", "chlorpheniramine", "antihistamine", "biphasic", "6", "allergy"], "response": "Excellent emergency leadership—repeat IM Adrenaline every 5 min if needed, IV crystalloid bolus, Hydrocortisone + Chlorpheniramine adjuncts, observe 6–12h for biphasic reaction, and flag Ceftriaxone allergy permanently!"}
        ],
        "rubric_checklist": [
            {"id": "an1", "domain": "Stop Trigger & ABCs", "criterion": "Diagnosed Anaphylaxis, STOPPED IV Ceftriaxone immediately, called for help, lay flat/legs raised, high-flow O2", "points": 3, "keywords": ["anaphylax", "stop", "help", "oxygen", "flat", "airway"]},
            {"id": "an2", "domain": "Exact IM Adrenaline Regimen", "criterion": "Gave IM Adrenaline 0.5 mg (0.5 mL of 1:1,000) into anterolateral mid-thigh immediately; repeat every 5 min if needed", "points": 4, "keywords": ["adrenaline", "epinephrine", "im", "intramuscular", "0.5", "1:1000", "1:1,000", "thigh", "5 min"]},
            {"id": "an3", "domain": "Fluid Resuscitation & Adjuncts", "criterion": "Administered rapid IV 0.9% NaCl bolus + adjuncts (IV Hydrocortisone 200 mg, IV Chlorpheniramine 10 mg, nebulised Salbutamol if wheeze)", "points": 3, "keywords": ["fluid", "saline", "hydrocortisone", "steroid", "chlorpheniramine", "antihistamine"]},
            {"id": "an4", "domain": "Biphasic Observation & Allergy Safety", "criterion": "Observed for 6–12 hours for biphasic reaction, documented Ceftriaxone allergy prominently, and counselled patient", "points": 2, "keywords": ["biphasic", "observ", "6", "12", "allergy", "document"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_im_adren", "description": "CRITICAL SAFETY RULE: Must administer IM Adrenaline 0.5 mg (1:1,000) into anterolateral thigh IMMEDIATELY as first-line drug", "fail_if_missing": True, "required_keywords": ["adrenaline", "epinephrine", "im", "intramuscular"]},
            {"id": "sf_no_iv_1000", "description": "CRITICAL SAFETY RULE: Must NEVER give undiluted 1:1,000 Adrenaline as an IV bolus (causes fatal arrhythmias)", "fail_if_missing": False, "forbidden_keywords": ["iv bolus of 1:1000", "give 1:1000 iv", "intravenous 1:1000"]}
        ],
        "model_summary": "STOP IV Ceftriaxone -> Shout for help, lay flat + legs up, high-flow O2 -> IMMEDIATE IM Adrenaline 0.5 mg (0.5 mL of 1:1,000) anterolateral mid-thigh (repeat q5min; NEVER IV 1:1,000!) -> Rapid IV 0.9% NaCl bolus + IV Hydrocortisone 200 mg + IV Chlorpheniramine 10 mg -> Observe 6–12h for biphasic reaction + document allergy."
    },
    {
        "id": "osce-data-prescription-safety",
        "title": "Prescription Writing & Drug Audit: HIV–TB Co-Infection (Nigeria FMOH)",
        "subject": "Community Health",
        "station_type": "Emergency & Data",
        "difficulty": "hard",
        "ai_role": "MDCN Pharmacology Examiner",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "time_limit_sec": 300,
        "candidate_instructions": "Mr. Musa Danjuma (38 yrs, 62 kg) is newly diagnosed with sputum GeneXpert-positive drug-susceptible Pulmonary TB AND HIV (CD4 140 cells/µL, no meningitis). Write/dictate a legally complete Nigerian prescription covering TB therapy, Pyridoxine, Cotrimoxazole prophylaxis, and exact timing & dose adjustment of his HIV ART (`TDF + 3TC + DTG`). (5 minutes)",
        "vital_signs": {"Weight": "62 kg", "GeneXpert": "MTB+ / Rif-Sensitive", "CD4": "140 cells/µL"},
        "opening_prompt": "Doctor, this 38-year-old man has both newly diagnosed pulmonary TB and HIV (CD4 140). First, list the mandatory elements of a valid prescription; then specify his exact TB drugs, Pyridoxine, Cotrimoxazole, WHEN to start ART, and the critical Dolutegravir dose adjustment!",
        "ai_persona_prompt": "You are a Nigerian Clinical Pharmacology / MDCN Examiner. Probe every detail: (1) Valid Prescription Elements: Patient full name/age/weight/hospital #, Date, Generic drug name, Dose, Route, Frequency, Duration, Prescriber signature/name/MDCN registration number. (2) TB Regimen (start FIRST): 2RHZE / 4RH (Rifampicin, Isoniazid, Pyrazinamide, Ethambutol for 2 months, then RH for 4 months) + **Pyridoxine (Vitamin B6) 25–50 mg daily** (prevents Isoniazid peripheral neuropathy!). (3) Opportunistic infection prophylaxis: **Cotrimoxazole 960 mg daily** (since CD4 <350 / HIV-TB co-infection). (4) ART Timing: Start TB drugs FIRST, then initiate ART (`TDF 300mg + 3TC 300mg + DTG 50mg`) **within 2 weeks** (reduces mortality & IRIS risk — note: in TB MENINGITIS we delay ART 4–8 weeks!). (5) CRITICAL DRUG INTERACTION: Rifampicin potently induces UGT1A1/CYP3A4 and slashes Dolutegravir levels — MUST **DOUBLE Dolutegravir to 50 mg TWICE DAILY (BD)** (i.e., add an extra 50 mg DTG tablet 12 hours later) throughout Rifampicin therapy and for 2 weeks after stopping!",
        "script_cues": [
            {"triggers": ["name", "date", "generic", "dose", "route", "frequency", "duration", "signature", "2rhze", "4rh", "pyridoxine", "b6"], "response": "Great legal prescription format, 2RHZE/4RH, and Pyridoxine for Isoniazid neuropathy! Now tell me about Cotrimoxazole prophylaxis, WHEN to start his HIV ART, and the critical Rifampicin–Dolutegravir dose adjustment!"},
            {"triggers": ["cotrimoxazole", "septrin", "2 week", "double", "50 mg", "twice", "bd", "dolutegravir", "dtg", "induc", "iris"], "response": "Outstanding Nigerian FMOH mastery—Cotrimoxazole 960 mg daily, start ART within 2 weeks after TB drugs (except TB meningitis = 4–8 wks), and DOUBLE Dolutegravir to 50 mg BD throughout Rifampicin therapy!"}
        ],
        "rubric_checklist": [
            {"id": "rx1", "domain": "Legal Prescription Format", "criterion": "Included patient details/weight, date, generic drug names, exact dose/route/frequency/duration, and doctor name/signature/MDCN folio", "points": 2, "keywords": ["date", "generic", "dose", "frequency", "duration", "signature", "name"]},
            {"id": "rx2", "domain": "TB Regimen & Pyridoxine", "criterion": "Prescribed 2RHZE / 4RH + Pyridoxine (Vitamin B6 25–50 mg daily) to prevent Isoniazid peripheral neuropathy", "points": 3, "keywords": ["2rhze", "4rh", "rifampicin", "isoniazid", "pyridoxine", "b6"]},
            {"id": "rx3", "domain": "Cotrimoxazole Prophylaxis", "criterion": "Prescribed oral Cotrimoxazole 960 mg daily for HIV–TB co-infection (CD4 140)", "points": 2, "keywords": ["cotrimoxazole", "960", "septrin", "prophylaxis"]},
            {"id": "rx4", "domain": "ART Initiation Timing", "criterion": "Started TB therapy first, then initiated TDF+3TC+DTG within 2 weeks (noting 4–8 week delay only in TB meningitis to prevent fatal CNS IRIS)", "points": 3, "keywords": ["2 week", "two week", "tb first", "iris", "meningitis"]},
            {"id": "rx5", "domain": "Rifampicin–Dolutegravir Interaction", "criterion": "DOUBLED Dolutegravir dose to 50 mg TWICE DAILY (BD) during Rifampicin therapy due to enzyme induction", "points": 3, "keywords": ["double", "50", "twice", "bd", "dolutegravir", "dtg", "induc"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_dtg_double", "description": "CRITICAL FMOH NIGERIA SAFETY RULE: Must DOUBLE Dolutegravir to 50 mg BD when co-administered with Rifampicin", "fail_if_missing": True, "required_keywords": ["double", "twice", "bd", "50"]}
        ],
        "model_summary": "Complete prescription (ID, date, generic name, dose/route/freq/duration, signature/MDCN #) -> Start TB 2RHZE/4RH + Pyridoxine 25–50 mg OD + Cotrimoxazole 960 mg OD FIRST -> Start ART (TDF+3TC+DTG) within 2 weeks -> DOUBLE Dolutegravir to 50 mg BD throughout Rifampicin therapy (+ 2 wks post-Rifampicin) due to CYP/UGT induction."
    },
]


def main() -> None:
    existing = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    by_id = {}
    for st in existing:
        upd = EXISTING_UPDATES.get(st["id"], {})
        st.update(upd)
        by_id[st["id"]] = st

    for st in NEW_STATIONS:
        by_id[st["id"]] = st

    merged = list(by_id.values())
    SEED_PATH.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(merged)} total OSCE/Viva stations to {SEED_PATH}")

    # Summary breakdown
    by_type = {}
    by_track = {}
    for s in merged:
        by_type[s["station_type"]] = by_type.get(s["station_type"], 0) + 1
        for t in s["exam_tracks"]:
            by_track[t] = by_track.get(t, 0) + 1
    print("By station_type:", by_type)
    print("By exam_track:", by_track)


if __name__ == "__main__":
    main()
