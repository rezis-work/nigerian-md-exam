#!/usr/bin/env python3
"""
Expand data/seed/meq_cases.json from 4 to 12 full Nigerian MBBS MEQ / Essay Cases
covering 2nd MB, 3rd MB, and Final MB across every clinical & basic-science discipline.
"""
import json
from pathlib import Path

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed" / "meq_cases.json"

NEW_MEQS = [
    {
        "id": "meq-final-med-severe-malaria",
        "title": "Final MB Internal Medicine MEQ: Severe Falciparum Malaria & Hyperkalaemic AKI",
        "subject": "Internal Medicine",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": "A 29-year-old man from Enugu presents with 5 days of high fever, confusion (GCS 11/15), dark cola-coloured urine (haemoglobinuria), oliguria (<200 mL/24h), serum Cr 620 µmol/L, serum K+ 7.1 mmol/L with tall peaked T waves on ECG, and Giemsa film showing heavy P. falciparum parasitaemia (9%).",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) State your full clinical diagnosis and write the EXACT first-line FMOH Nigeria antimalarial drug and dosing schedule for this adult.",
                "marking_points": [
                    {"id": "p1m1", "point": "Diagnosis: Severe Plasmodium falciparum Malaria (Cerebral Malaria + Blackwater Fever / AKI + Severe Hyperkalaemia)", "marks": 3, "keywords": ["severe malaria", "falciparum", "cerebral", "aki", "blackwater"]},
                    {"id": "p1m2", "point": "IV Artesunate 2.4 mg/kg at 0, 12, and 24 hours, then once daily until tolerating oral therapy", "marks": 3, "keywords": ["artesunate", "2.4", "0", "12", "24"]},
                    {"id": "p1m3", "point": "Follow with a full 3-day oral ACT course (Artemether-Lumefantrine) once able to take orally", "marks": 2, "keywords": ["artemether", "lumefantrine", "act", "3 day", "3-day"]}
                ],
                "model_answer": "Diagnosis: Severe P. falciparum malaria complicated by cerebral malaria, acute kidney injury (haemoglobinuria / blackwater fever), and life-threatening hyperkalaemia. FMOH first-line regimen (adult >=20 kg): IV Artesunate 2.4 mg/kg at 0, 12, and 24 hours, then once daily until able to tolerate oral medication, followed by a complete 3-day oral ACT course (Artemether-Lumefantrine)."
            },
            {
                "id": "p2",
                "prompt": "(b) Outline the step-by-step emergency management of his serum K+ 7.1 mmol/L with peaked T waves and state THREE urgent indications for haemodialysis (AEIOU).",
                "marking_points": [
                    {"id": "p2m1", "point": "Immediate 10 mL of 10% IV Calcium Gluconate slowly over 2–5 min to stabilize cardiac membrane", "marks": 3, "keywords": ["calcium gluconate", "10%", "10 ml"]},
                    {"id": "p2m2", "point": "Shift K+ intracellularly: 10 units IV Soluble Insulin in 50 mL 50% Dextrose + nebulised Salbutamol", "marks": 3, "keywords": ["insulin", "dextrose", "salbutamol"]},
                    {"id": "p2m3", "point": "Dialysis indications (AEIOU): Refractory Acidosis, refractory Hyperkalaemia/Electrolytes, Overload (pulmonary oedema), Uraemia (pericarditis/encephalopathy)", "marks": 3, "keywords": ["dialysis", "acidosis", "overload", "pulmonary oedema", "uraemia", "pericarditis"]}
                ],
                "model_answer": "Emergency Hyperkalaemia: (1) 10 mL of 10% IV Calcium Gluconate slowly under ECG monitoring (stabilizes myocardium immediately, does not lower K+); (2) 10 U Soluble Insulin in 50 mL 50% Dextrose IV + nebulised Salbutamol 10–20 mg; (3) Urgent Haemodialysis. Urgent Dialysis Indications (AEIOU): Refractory Acidosis, refractory Hyperkalaemia, fluid Overload (pulmonary oedema), Uraemic pericarditis/encephalopathy, Intoxications."
            }
        ]
    },
    {
        "id": "meq-final-surg-burns-typhoid",
        "title": "Final MB Surgery MEQ: Major Thermal Burns & Parkland Resuscitation",
        "subject": "Surgery",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": "A 35-year-old woman (weight 60 kg) is brought to the A&E 2 hours after a kerosene stove explosion. She has partial- and full-thickness burns involving her entire anterior trunk, entire right upper limb, and anterior right thigh/leg, with singed nasal hairs and hoarse voice.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Estimate her %TBSA using Wallace's Rule of Nines and identify the IMMEDIATE airway emergency.",
                "marking_points": [
                    {"id": "p1m1", "point": "Rule of Nines calculation: Anterior trunk (18%) + Right arm (9%) + Anterior right leg (9%) = 36% TBSA", "marks": 3, "keywords": ["36", "18", "9"]},
                    {"id": "p1m2", "point": "Suspected Inhalational Airway Injury (singed nasal hairs + hoarseness) -> Immediate Early Endotracheal Intubation + 100% O2", "marks": 3, "keywords": ["inhalat", "intubat", "airway", "100%", "oxygen"]}
                ],
                "model_answer": "TBSA = Anterior trunk (18%) + Entire right arm (9%) + Anterior right lower limb (9%) = 36% TBSA. Immediate emergency: Inhalational airway burn (singed nasal hairs + hoarseness) — perform EARLY endotracheal intubation before airway oedema causes complete obstruction, plus 100% humidified O2."
            },
            {
                "id": "p2",
                "prompt": "(b) Calculate her exact 24-hour fluid requirement using the Parkland Formula, state how much to infuse over the NEXT 6 hours (since 2h have already elapsed), and name the best clinical monitor of resuscitation adequacy.",
                "marking_points": [
                    {"id": "p2m1", "point": "Parkland Formula: 4 mL x 60 kg x 36% = 8,640 mL Ringer's Lactate over 24 hours", "marks": 3, "keywords": ["8640", "8,640", "ringer", "parkland"]},
                    {"id": "p2m2", "point": "First half (4,320 mL) MUST be completed within 8h FROM TIME OF BURN -> infuse 4,320 mL over the remaining 6 hours (~720 mL/hr); remaining 4,320 mL over next 16h", "marks": 3, "keywords": ["4320", "4,320", "6 hour", "time of burn", "16"]},
                    {"id": "p2m3", "point": "Best clinical monitor: Hourly urine output via Foley catheter targeting >=0.5 mL/kg/hr (>=30 mL/hr)", "marks": 2, "keywords": ["urine output", "0.5", "30", "catheter"]}
                ],
                "model_answer": "Parkland = 4 mL × 60 kg × 36 = 8,640 mL Ringer's Lactate in 24h. Give half (4,320 mL) in the first 8h counted FROM TIME OF BURN (2h elapsed -> give 4,320 mL over the next 6h = 720 mL/hr), then 4,320 mL over the next 16h. Best monitor: Strict hourly urine output >=0.5 mL/kg/hr (30 mL/hr)."
            }
        ]
    },
    {
        "id": "meq-final-og-pph-drill",
        "title": "Final MB O&G MEQ: Primary Postpartum Haemorrhage in Gestational Hypertension",
        "subject": "Obstetrics & Gynaecology",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": "Fifteen minutes after delivering a 4.2 kg baby vaginally, a 34-year-old Para 4+0 with gestational hypertension (BP 156/98 mmHg) develops brisk vaginal bleeding (~900 mL), pulse 128 bpm, and a soft boggy uterus above the umbilicus.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Define Primary PPH, list the 4 Ts of PPH aetiology (highlighting the most likely here), and outline immediate resuscitation.",
                "marking_points": [
                    {"id": "p1m1", "point": "Primary PPH: >=500 mL vaginal (>=1000 mL C-section) within 24h of delivery", "marks": 2, "keywords": ["500", "24"]},
                    {"id": "p1m2", "point": "4 Ts: Tone (uterine atony — #1 & most likely here), Tissue, Trauma, Thrombin", "marks": 3, "keywords": ["tone", "atony", "tissue", "trauma", "thrombin"]},
                    {"id": "p1m3", "point": "Resuscitation: Shout for help, 2x16G IV lines, warmed crystalloids, G&XM 4 units blood, O2, Foley catheter", "marks": 3, "keywords": ["help", "iv", "fluid", "crossmatch", "blood", "catheter"]}
                ],
                "model_answer": "Primary PPH = blood loss >=500 mL within 24h of vaginal delivery. 4 Ts: Tone (uterine atony — 70%, most likely here), Tissue (retained products), Trauma (genital tract tears/rupture), Thrombin (coagulopathy). Immediate resuscitation: Call for help, 2 large-bore IV lines, warmed crystalloids, FBC/coag/G&XM 4u blood, O2, empty bladder."
            },
            {
                "id": "p2",
                "prompt": "(b) List your exact sequence of mechanical, pharmacological, and surgical interventions—explicitly naming ONE uterotonic that is CONTRAINDICATED in this woman and why.",
                "marking_points": [
                    {"id": "p2m1", "point": "Immediate bimanual uterine massage + IV Oxytocin (10 IU + 40 IU infusion) + Misoprostol 800–1000 mcg PR/SL", "marks": 3, "keywords": ["massage", "oxytocin", "misoprostol"]},
                    {"id": "p2m2", "point": "IV Tranexamic Acid 1 g slowly within 3 hours (WOMAN trial)", "marks": 2, "keywords": ["tranexamic", "txa"]},
                    {"id": "p2m3", "point": "CONTRAINDICATED drug: Ergometrine / Syntometrine (causes severe vasoconstriction, hypertensive crisis, stroke & eclampsia in BP 156/98)", "marks": 3, "keywords": ["ergometrine", "syntometrine", "hypertens", "contraindicat"]},
                    {"id": "p2m4", "point": "Refractory escalation: Intrauterine condom/Bakri balloon tamponade -> B-Lynch brace suture -> vessel ligation -> hysterectomy", "marks": 2, "keywords": ["balloon", "condom", "bakri", "b-lynch", "hysterectomy"]}
                ],
                "model_answer": "Mechanical/Medical: Uterine massage + IV Oxytocin (10 IU + 40 IU in 500 mL saline infusion) + Misoprostol 800–1000 mcg PR + IV Tranexamic Acid 1 g within 3h. STRICTLY AVOID Ergometrine/Syntometrine because of her hypertension (BP 156/98 -> risk of intracerebral haemorrhage). Refractory: Condom/Bakri balloon tamponade -> B-Lynch brace suture -> vessel ligation -> hysterectomy."
            }
        ]
    },
    {
        "id": "meq-final-comm-meningitis-outbreak",
        "title": "Final MB Community Health MEQ: Epidemic Meningitis Outbreak & Screening Biostatistics",
        "subject": "Community Health",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": "In March during Harmattan in Sokoto State, 28 boarding-school students develop sudden fever, neck stiffness, and petechial rash within 4 days. CSF Gram stain shows Gram-negative intracellular diplococci.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Name the causative organism, the mandatory Nigerian NCDC surveillance action, first-line treatment, and close-contact chemoprophylaxis.",
                "marking_points": [
                    {"id": "p1m1", "point": "Organism: Neisseria meningitidis (Epidemic Cerebrospinal Meningitis)", "marks": 2, "keywords": ["neisseria", "meningitidis", "meningococc"]},
                    {"id": "p1m2", "point": "Immediate IDSR notification (<24h) to LGA DSNO / State Epidemiologist / NCDC", "marks": 2, "keywords": ["dsno", "ncdc", "idsr", "notif"]},
                    {"id": "p1m3", "point": "Treatment: IV Ceftriaxone 2 g q12h (children 100 mg/kg/day) + isolation", "marks": 2, "keywords": ["ceftriaxone"]},
                    {"id": "p1m4", "point": "Contact chemoprophylaxis: Single oral dose Ciprofloxacin 500 mg (or IM Ceftriaxone in pregnancy) + reactive vaccination", "marks": 3, "keywords": ["ciprofloxacin", "500", "prophylaxis", "vaccin"]}
                ],
                "model_answer": "Causative organism: Neisseria meningitidis. Mandatory public health step: Immediate IDSR notification (<24h) to LGA DSNO / NCDC. Treatment: IV Ceftriaxone + droplet isolation. Close contacts: Single oral Ciprofloxacin 500 mg (IM Ceftriaxone in pregnant contacts) + reactive meningococcal conjugate vaccination."
            },
            {
                "id": "p2",
                "prompt": "(b) A rapid CSF diagnostic test evaluated on 200 suspected cases gives TP=90, FN=10, FP=20, TN=80. Calculate Sensitivity, Specificity, and Positive Predictive Value (PPV) and state how PPV changes if prevalence drops.",
                "marking_points": [
                    {"id": "p2m1", "point": "Sensitivity = TP/(TP+FN) = 90/100 = 90%", "marks": 2, "keywords": ["90%", "90"]},
                    {"id": "p2m2", "point": "Specificity = TN/(TN+FP) = 80/100 = 80%", "marks": 2, "keywords": ["80%", "80"]},
                    {"id": "p2m3", "point": "PPV = TP/(TP+FP) = 90/110 = 81.8%; PPV DECREASES when prevalence falls (while Sensitivity/Specificity remain unchanged)", "marks": 3, "keywords": ["81.8", "90/110", "decrease", "falls", "drops"]}
                ],
                "model_answer": "Sensitivity = 90/(90+10) = 90%. Specificity = 80/(80+20) = 80%. PPV = 90/(90+20) = 81.8%. If disease prevalence falls, PPV decreases (and NPV rises), while Sensitivity and Specificity remain unchanged."
            }
        ]
    },
    {
        "id": "meq-3rd-path-burkitt-schisto",
        "title": "3rd MB Pathology MEQ: Tropical Oncology (Burkitt Lymphoma & Schistosomiasis)",
        "subject": "Pathology",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_3rd"],
        "vignette": "Part 1: A 7-year-old boy from Ibadan presents with a rapidly enlarging maxillary jaw mass showing a 'starry-sky' histology. Part 2: A 42-year-old fisherman with childhood terminal haematuria presents with a fungating urinary bladder mass.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Identify the paediatric tumour, its viral/parasitic co-factors, exact chromosomal translocation, histological basis of 'starry-sky', and immediate metabolic emergency after chemotherapy.",
                "marking_points": [
                    {"id": "p1m1", "point": "Endemic Burkitt Lymphoma; EBV + holoendemic P. falciparum malaria", "marks": 3, "keywords": ["burkitt", "ebv", "malaria"]},
                    {"id": "p1m2", "point": "Translocation t(8;14) activating c-MYC oncogene", "marks": 2, "keywords": ["t(8;14)", "c-myc", "myc"]},
                    {"id": "p1m3", "point": "Starry-sky: dark monomorphic B-lymphoblasts + pale tingible-body macrophages", "marks": 2, "keywords": ["macrophage", "lymphoblast", "tingible"]},
                    {"id": "p1m4", "point": "Tumour Lysis Syndrome (high K+, PO4, uric acid; low Ca2+) -> IV hydration + Allopurinol", "marks": 3, "keywords": ["tumour lysis", "tumor lysis", "uric", "allopurinol"]}
                ],
                "model_answer": "Endemic Burkitt Lymphoma (EBV + chronic P. falciparum malaria), t(8;14) c-MYC translocation. 'Starry-sky' = sheets of dark-blue B-lymphoblasts ('sky') interspersed with pale tingible-body macrophages ('stars'). Emergency after chemo: Tumour Lysis Syndrome (↑K+, ↑PO4, ↑Uric acid, ↓Ca2+ -> aggressive IV hydration + Allopurinol/Rasburicase)."
            },
            {
                "id": "p2",
                "prompt": "(b) Identify the parasite responsible for the fisherman's bladder cancer, its egg morphology & snail vector, and the exact histological type of bladder carcinoma.",
                "marking_points": [
                    {"id": "p2m1", "point": "Schistosoma haematobium (terminal-spine egg in urine; Bulinus freshwater snail)", "marks": 3, "keywords": ["schistosoma", "haematobium", "terminal spine", "bulinus"]},
                    {"id": "p2m2", "point": "Histological type: Squamous Cell Carcinoma of the urinary bladder (via squamous metaplasia)", "marks": 3, "keywords": ["squamous cell", "squamous"]},
                    {"id": "p2m3", "point": "Drug of choice for early infection: Oral Praziquantel 40 mg/kg single dose", "marks": 2, "keywords": ["praziquantel", "40"]}
                ],
                "model_answer": "Schistosoma haematobium (terminal-spine ova in urine, Bulinus snail intermediate host) causing chronic granulomatous cystitis -> squamous metaplasia -> Squamous Cell Carcinoma of the bladder. Early treatment: Praziquantel 40 mg/kg single oral dose."
            }
        ]
    },
    {
        "id": "meq-3rd-micro-snakebite-hiv-oi",
        "title": "3rd MB Microbiology & Therapeutics MEQ: HIV–TB Co-Infection & Opportunistic Infections",
        "subject": "Microbiology & Parasitology",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "mdcn_medical"],
        "vignette": "A 36-year-old newly diagnosed HIV-positive man (CD4 85 cells/µL) presents with chronic cough, positive sputum GeneXpert (Rifampicin-sensitive), and severe headache with encapsulated budding yeast on CSF India Ink stain.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Identify the CSF fungal pathogen and state its induction and consolidation antifungal therapy.",
                "marking_points": [
                    {"id": "p1m1", "point": "Cryptococcus neoformans (Cryptococcal Meningitis)", "marks": 2, "keywords": ["cryptococcus", "cryptococcal"]},
                    {"id": "p1m2", "point": "Induction: IV Amphotericin B + Flucytosine (or high-dose Fluconazole), followed by Fluconazole consolidation/maintenance + serial therapeutic LP for raised ICP", "marks": 3, "keywords": ["amphotericin", "flucytosine", "fluconazole"]}
                ],
                "model_answer": "Cryptococcus neoformans meningitis. Induction therapy: Liposomal Amphotericin B + Flucytosine (or high-dose Fluconazole), followed by oral Fluconazole consolidation/maintenance, plus therapeutic lumbar punctures to relieve raised intracranial pressure."
            },
            {
                "id": "p2",
                "prompt": "(b) Outline his pulmonary TB regimen (including neuropathy prophylaxis), Cotrimoxazole prophylaxis, when to start ART (given CNS fungal infection/IRIS risk), and the critical Rifampicin–Dolutegravir dose adjustment.",
                "marking_points": [
                    {"id": "p2m1", "point": "TB regimen: 2RHZE / 4RH + Pyridoxine (Vitamin B6) + Cotrimoxazole 960 mg daily", "marks": 3, "keywords": ["2rhze", "4rh", "pyridoxine", "b6", "cotrimoxazole"]},
                    {"id": "p2m2", "point": "Delay ART 4–6 weeks in Cryptococcal/TB meningitis to prevent fatal CNS IRIS", "marks": 2, "keywords": ["delay", "4", "6", "iris"]},
                    {"id": "p2m3", "point": "DOUBLE Dolutegravir to 50 mg TWICE DAILY (BD) during Rifampicin therapy due to CYP/UGT induction", "marks": 3, "keywords": ["double", "50", "twice", "bd", "dolutegravir", "dtg"]}
                ],
                "model_answer": "Start TB 2RHZE/4RH + Pyridoxine (Vit B6) + Cotrimoxazole 960 mg daily + Cryptococcal induction FIRST. Delay ART (TDF+3TC+DTG) by 4–6 weeks to prevent fatal CNS IRIS. Because Rifampicin induces UGT1A1/CYP3A4, DOUBLE Dolutegravir to 50 mg BD throughout Rifampicin treatment."
            }
        ]
    },
    {
        "id": "meq-2nd-anat-plexus-inguinal-willis",
        "title": "2nd MB Anatomy MEQ: Inguinal Canal, Diaphragm & Circle of Willis",
        "subject": "Anatomy",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_2nd"],
        "vignette": "A 45-year-old man presents with a reducible groin swelling descending into the scrotum lateral to the inferior epigastric vessels. Later in the neuroanatomy viva, you are shown an arterial circle at the base of the brain.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Classify the groin hernia, list the 4 boundaries (walls) of the Inguinal Canal, and state the three major openings of the Diaphragm with their vertebral levels.",
                "marking_points": [
                    {"id": "p1m1", "point": "Indirect Inguinal Hernia (passes through deep ring LATERAL to inferior epigastric vessels)", "marks": 2, "keywords": ["indirect", "lateral", "deep ring"]},
                    {"id": "p1m2", "point": "Inguinal Canal walls (MALT): Roof=Internal oblique/Transversus abdominis; Anterior=External oblique aponeurosis; Floor=Inguinal/Lacunar ligament; Posterior=Transversalis fascia & conjoint tendon", "marks": 4, "keywords": ["external oblique", "transversalis", "inguinal ligament", "conjoint", "internal oblique"]},
                    {"id": "p1m3", "point": "Diaphragm openings: T8 (IVC + right phrenic), T10 (Oesophagus + vagi), T12 (Aorta + thoracic duct + azygos)", "marks": 3, "keywords": ["t8", "t10", "t12", "ivc", "oesophagus", "esophagus", "aorta"]}
                ],
                "model_answer": "Indirect Inguinal Hernia (lateral to inferior epigastric vessels). Inguinal Canal (MALT): Roof = internal oblique & transversus abdominis; Anterior = external oblique aponeurosis; Floor = inguinal & lacunar ligaments; Posterior = transversalis fascia & conjoint tendon. Diaphragm: T8 (IVC), T10 (Oesophagus + vagi), T12 (Aorta + thoracic duct + azygos)."
            },
            {
                "id": "p2",
                "prompt": "(b) Name the artery in the Circle of Willis that is the #1 site of berry aneurysms AND the artery whose aneurysm causes a painful CN III palsy with a blown pupil.",
                "marking_points": [
                    {"id": "p2m1", "point": "Most common berry aneurysm site: Anterior Communicating Artery (AComA)", "marks": 2, "keywords": ["anterior communicating", "acoma"]},
                    {"id": "p2m2", "point": "Painful pupil-involving CN III palsy: Posterior Communicating Artery (PComA) aneurysm compressing outer parasympathetic fibres", "marks": 3, "keywords": ["posterior communicating", "pcoma", "parasympathetic"]}
                ],
                "model_answer": "#1 berry aneurysm site = Anterior Communicating Artery (AComA). Painful CN III palsy with blown dilated pupil = Posterior Communicating Artery (PComA) aneurysm compressing superficial parasympathetic fibres."
            }
        ]
    },
    {
        "id": "meq-2nd-biochem-vitamins-kinetics",
        "title": "2nd MB Biochemistry MEQ: Enzyme Kinetics, Urea Cycle & Clinical Vitamin Deficiencies",
        "subject": "Biochemistry",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_2nd"],
        "vignette": "A maize-dependent rural patient develops symmetric photosensitive 'Casal necklace' dermatitis, chronic diarrhoea, and confusion. Separately, a chronic alcoholic receives IV 50% Dextrose and acutely develops ophthalmoplegia and ataxia.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Name BOTH vitamin deficiencies, their active coenzymes, the classic clinical names, and why IV Thiamine must precede Glucose.",
                "marking_points": [
                    {"id": "p1m1", "point": "Niacin (Vitamin B3 / NAD-NADP) deficiency -> Pellagra (4 Ds: Dermatitis, Diarrhoea, Dementia, Death)", "marks": 3, "keywords": ["niacin", "b3", "pellagra", "nad"]},
                    {"id": "p1m2", "point": "Thiamine (Vitamin B1 / TPP) deficiency -> Wernicke's Encephalopathy (ophthalmoplegia, ataxia, confusion)", "marks": 3, "keywords": ["thiamine", "b1", "wernicke", "tpp"]},
                    {"id": "p1m3", "point": "Glucose consumes remaining TPP cofactor (PDH / alpha-KGDH) precipitating acute ATP depletion & brain necrosis -> give IV Thiamine BEFORE Dextrose", "marks": 2, "keywords": ["before", "pdh", "pyruvate", "deplete", "glucose"]}
                ],
                "model_answer": "Patient 1: Niacin (Vitamin B3; coenzymes NAD+/NADP+) deficiency -> Pellagra (Dermatitis, Diarrhoea, Dementia, Death). Patient 2: Thiamine (Vitamin B1; coenzyme TPP) deficiency -> Wernicke's Encephalopathy. Always give IV Thiamine BEFORE IV Dextrose because glucose metabolism rapidly depletes residual TPP needed for Pyruvate Dehydrogenase."
            },
            {
                "id": "p2",
                "prompt": "(b) Contrast Competitive vs Non-Competitive Enzyme Inhibition in terms of Km and Vmax.",
                "marking_points": [
                    {"id": "p2m1", "point": "Competitive inhibition: INCREASES apparent Km, Vmax UNCHANGED (overcome by high substrate)", "marks": 3, "keywords": ["competitive", "increase", "km", "vmax unchanged", "same vmax"]},
                    {"id": "p2m2", "point": "Non-competitive inhibition: DECREASES Vmax, Km UNCHANGED (cannot be overcome by excess substrate)", "marks": 3, "keywords": ["non-competitive", "decrease", "vmax", "km unchanged", "same km"]}
                ],
                "model_answer": "Competitive inhibitor binds active site -> increases apparent Km while Vmax stays unchanged (overcome by excess substrate). Non-competitive inhibitor binds allosteric site -> decreases Vmax while Km stays unchanged."
            }
        ]
    }
]


def main() -> None:
    existing = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in existing}
    for m in NEW_MEQS:
        by_id[m["id"]] = m
    merged = list(by_id.values())
    SEED_PATH.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(merged)} full MBBS MEQ/Essay cases to {SEED_PATH}")


if __name__ == "__main__":
    main()
