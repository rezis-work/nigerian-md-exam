#!/usr/bin/env python3
"""
Fill the remaining clinical & dental specialty rotations so ALL 25 subjects across
MDCN (Medical & Dental), MBBS (2nd, 3rd, Final MB), and Residency Primaries
(WACS, WACP, NPMCN) have dedicated monographs, MCQs, MEQs, and OSCE coverage.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED_DIR = ROOT / "data" / "seed"


NEW_MONOGRAPHS = [
    {
        "id": "doc-derm-nigeria-complete",
        "title": "Nigerian & Tropical Dermatology: SJS/TEN, Leprosy, Blistering Diseases, Mycoses & Kaposi Sarcoma",
        "subject": "Dermatology",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "source_authority": "fmoh_nstg",
        "content": (
            "NIGERIAN & TROPICAL DERMATOLOGY HIGH-YIELD (MDCN & FINAL MB)\n\n"
            "1. SEVERE CUTANEOUS ADVERSE DRUG REACTIONS (SJS / TEN):\n"
            "- Common triggers in Nigeria: Cotrimoxazole (Septrin), Sulfadoxine-Pyrimethamine (Fansidar), Nevirapine, Carbamazepine, Phenytoin, Allopurinol, NSAIDs (Piroxicam).\n"
            "- Classification by epidermal detachment (% Body Surface Area): Stevens-Johnson Syndrome (SJS) <10% BSA; SJS/TEN Overlap 10–30% BSA; Toxic Epidermal Necrolysis (TEN) >30% BSA.\n"
            "- Classic signs: Prodromal fever/malaise, atypical target lesions, painful haemorrhagic mucosal erosions (oral, ocular, genital), POSITIVE Nikolsky sign (epidermal sloughing with lateral pressure).\n"
            "- Management: IMMEDIATE withdrawal of offending drug (most important intervention), treat in Burns/ICU unit, aggressive IV fluid & electrolyte resuscitation, sterile non-adherent dressings, URGENT Ophthalmology review (prevent symblepharon & blindness), SCORTEN prognosis score. Avoid routine prophylactic systemic antibiotics unless sepsis develops.\n\n"
            "2. LEPROSY (HANSEN'S DISEASE — Mycobacterium leprae):\n"
            "- Cardinal diagnostic signs (WHO/FMOH Nigeria): (1) Hypopigmented or reddish skin patch with DEFINITE LOSS OF SENSATION (temperature/pain/light touch); (2) Thickened peripheral nerve (ulnar, common peroneal, greater auricular, posterior tibial) with sensory/motor loss (claw hand, foot drop); (3) Acid-fast bacilli (AFB) on slit-skin smear.\n"
            "- WHO Operational Classification & Multi-Drug Therapy (MDT):\n"
            "  * Paucibacillary (PB: <=5 skin lesions, negative slit-skin smear): Rifampicin (monthly supervised) + Dapsone (daily) for 6 months (WHO 2018 unified regimen also permits Clofazimine).\n"
            "  * Multibacillary (MB: >5 skin lesions or positive smear; lepromatous leonine facies, madarosis): Rifampicin + Clofazimine + Dapsone for 12 months.\n"
            "- Lepra Reactions (NEVER stop MDT during reactions!):\n"
            "  * Type 1 (Reversal reaction — Type IV cell-mediated, borderline leprosy): Acute inflammation of existing patches + acute neuritis -> Treat with Oral Prednisolone.\n"
            "  * Type 2 (Erythema Nodosum Leprosum / ENL — Type III immune complex, lepromatous leprosy): Tender red nodules, fever, iridocyclitis, orchitis -> Treat with Prednisolone, Clofazimine, or Thalidomide (strictly contraindicated in pregnancy — teratogenic).\n\n"
            "3. AUTOIMMUNE BLISTERING DISORDERS:\n"
            "- Pemphigus Vulgaris: Autoantibodies against Desmoglein 1 & 3 (intraepidermal acantholysis). Flaccid bullae that rupture easily leaving painful erosions, PROMINENT ORAL MUCOSAL involvement, POSITIVE Nikolsky sign. Direct immunofluorescence (DIF): intercellular 'chicken-wire' IgG.\n"
            "- Bullous Pemphigoid: Elderly patients, autoantibodies against hemidesmosomes (BP180/BP230, subepidermal). TENSE pruritic bullae, oral mucosa usually SPARED, NEGATIVE Nikolsky sign. DIF: linear IgG/C3 along basement membrane zone.\n\n"
            "4. SUPERFICIAL FUNGAL INFECTIONS, ECZEMA, PSORIASIS & INFESTATIONS:\n"
            "- Tinea Capitis (children — Trichophyton tonsurans / Microsporum): Scaly alopecia, black dots, or boggy inflammatory Kerion -> MUST treat with SYSTEMIC antifungals (Oral Griseofulvin or Terbinafine for 6–8 weeks; topical creams alone fail to penetrate hair shaft).\n"
            "- Pityriasis Versicolor (Malassezia furfur): Hypo/hyperpigmented finely scaly macules on upper trunk; KOH mount shows 'spaghetti and meatballs' hyphae & spores -> Topical Selenium sulfide / Ketoconazole shampoo.\n"
            "- Psoriasis: Well-demarcated erythematous plaques with silvery-white scales on extensors (elbows/knees); Auspitz sign (pinpoint bleeding on scraping scale), Koebner phenomenon (lesions at sites of trauma), nail pitting, psoriatic arthritis. First-line: topical potent corticosteroids + vitamin D analogues (Calcipotriol).\n"
            "- Scabies (Sarcoptes scabiei): Intense nocturnal pruritus, burrows in interdigital web spaces, wrists, axillae, genitalia -> 5% Permethrin cream (whole body neck-down, repeat in 7 days) or Oral Ivermectin (especially in crusted/Norwegian scabies); treat ALL household contacts simultaneously.\n\n"
            "5. TROPICAL & HIV-ASSOCIATED SKIN CONDITIONS IN NIGERIA:\n"
            "- Onchocerciasis (Onchocerca volvulus, Simulium blackfly): Severe pruritus, 'leopard skin' depigmentation on shins, lizard skin, subcutaneous nodules, river blindness -> Oral Ivermectin (Mectizan) every 6–12 months.\n"
            "- Buruli Ulcer (Mycobacterium ulcerans): Painless undermined necrotic ulcer on limbs in riverine areas -> Oral Rifampicin + Clarithromycin for 8 weeks + surgical debridement/skin grafting.\n"
            "- Kaposi Sarcoma (HHV-8 in advanced HIV): Violaceous/purple plaques or nodules on skin, hard palate, lymph nodes -> Start cART immediately (+/- liposomal doxorubicin/paclitaxel for visceral/extensive disease)."
        ),
    },
    {
        "id": "doc-anaesth-critical-care",
        "title": "Anaesthesia, Airway Management & Critical Care: ASA, Mallampati, RSI, LAST, Malignant Hyperthermia & ICU Shock",
        "subject": "Anaesthesia & Critical Care",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "source_authority": "west_african_text",
        "content": (
            "ANAESTHESIA, AIRWAY & CRITICAL CARE HIGH-YIELD (MDCN, FINAL MB & WACS PRIMARIES)\n\n"
            "1. PRE-OPERATIVE ASSESSMENT & ASA PHYSICAL STATUS:\n"
            "- ASA I: Normal healthy patient.\n"
            "- ASA II: Mild systemic disease without functional limitation (well-controlled HTN/DM, pregnancy, BMI 30–39, current smoker).\n"
            "- ASA III: Severe systemic disease with substantive functional limitation (poorly controlled DM/HTN, COPD, ESRD on dialysis, prior MI >3 months).\n"
            "- ASA IV: Severe systemic disease that is a constant threat to life (recent MI/CVA <3 months, ongoing cardiac ischaemia, sepsis, severe valvular dysfunction).\n"
            "- ASA V: Moribund patient not expected to survive without operation (ruptured AAA, massive trauma).\n"
            "- ASA VI: Brain-dead organ donor. Suffix 'E' denotes Emergency surgery.\n"
            "- Fasting guidelines (NPO): Clear fluids 2 hours; Breast milk 4 hours; Infant formula / light meal 6 hours; Fried/fatty meal 8 hours.\n\n"
            "2. AIRWAY ASSESSMENT & RAPID SEQUENCE INDUCTION (RSI):\n"
            "- Modified Mallampati Score (seated, mouth wide open, tongue protruded without phonation): Class I (soft palate, fauces, uvula, pillars visible); Class II (soft palate, fauces, uvula); Class III (soft palate, base of uvula only); Class IV (hard palate only — predicts difficult intubation).\n"
            "- Other difficult airway predictors (LEMON): Thyromental distance <6 cm (<3 fingerbreadths), inter-incisor gap <3 cm, limited neck extension, morbid obesity, Ludwig's angina / retrosternal goitre.\n"
            "- Rapid Sequence Induction (RSI — for full stomach, emergency caesarean, intestinal obstruction, trauma): Pre-oxygenate 100% O2 for 3–5 min -> Induction agent (Propofol/Ketamine/Etomidate) + rapid-onset paralytic (Suxamethonium 1–1.5 mg/kg OR Rocuronium 1.2 mg/kg) -> NO bag-mask ventilation -> Endotracheal intubation -> Confirm placement via CONTINUOUS WAVEFORM CAPNOGRAPHY (gold standard, EtCO2).\n"
            "- Suxamethonium (Succinylcholine) absolute contraindications: Hyperkalaemia (K+ >5.5 mmol/L), severe burns (>24–48h post-burn), crush injury/denervation/spinal cord injury, personal/family history of Malignant Hyperthermia, pseudocholinesterase deficiency.\n\n"
            "3. LOCAL ANAESTHETIC SYSTEMIC TOXICITY (LAST):\n"
            "- Maximum safe doses: Lidocaine plain 3–4.5 mg/kg; Lidocaine with adrenaline 7 mg/kg; Bupivacaine 2 mg/kg (most cardiotoxic — causes refractory ventricular arrhythmias!).\n"
            "- Early CNS signs: Circumoral numbness, metallic taste, tinnitus, slurred speech, agitation -> Generalized tonic-clonic seizures -> Cardiovascular collapse/asystole.\n"
            "- Emergency treatment: STOP injection immediately, 100% O2 + airway protection, Benzodiazepines for seizures (avoid Propofol in cardiovascular instability), AND IV 20% INTRALIPID (Lipid Emulsion) bolus 1.5 mL/kg over 1 min followed by infusion 0.25 mL/kg/min.\n\n"
            "4. MALIGNANT HYPERTHERMIA (MH):\n"
            "- Autosomal dominant RYR1 (ryanodine receptor) mutation triggered by VOLATILE anaesthetics (Halothane, Sevoflurane, Isoflurane) and SUXAMETHONIUM.\n"
            "- Earliest reliable sign: UNEXPLAINED RAPID RISE IN END-TIDAL CO2 (EtCO2), followed by masseter muscle spasm, tachycardia, generalized rigidity, hyperkalaemia, metabolic acidosis, rhabdomyolysis, and late severe hyperthermia (>40 °C).\n"
            "- Definitive antidote: IV DANTROLENE SODIUM 2.5 mg/kg bolus (blocks Ca2+ release from sarcoplasmic reticulum), immediately stop triggers, hyperventilate with 100% O2, active cooling, treat hyperkalaemia.\n\n"
            "5. SPINAL (SUBARACHNOID) ANAESTHESIA & CRITICAL CARE:\n"
            "- Spinal block complications: Hypotension (sympathetic blockade -> IV crystalloid + Ephedrine/Phenylephrine + left lateral tilt in pregnancy), Post-Dural Puncture Headache (PDPH — positional, worse upright, better supine -> hydration, caffeine, autologous epidural blood patch), High/Total Spinal (apnoea, bradycardia, loss of consciousness -> immediate intubation + vasopressors).\n"
            "- Critical Care Shock Classification & Vasopressors:\n"
            "  * Septic shock (distributive, warm peripheries early, low SVR): 30 mL/kg balanced crystalloid + first-line vasopressor NORADRENALINE (Norepinephrine) targeting MAP >=65 mmHg + broad-spectrum IV antibiotics within 1 hour.\n"
            "  * Anaphylactic shock: IM Adrenaline 0.5 mg (1:1000) anterolateral thigh.\n"
            "  * ARDS Ventilation (Berlin Criteria: PaO2/FiO2 <=300 mmHg, bilateral opacities, non-cardiogenic): Lung-protective low tidal volume 6 mL/kg predicted body weight, plateau pressure <=30 cmH2O, adequate PEEP, prone positioning for severe ARDS."
        ),
    },
    {
        "id": "doc-radiology-imaging-principles",
        "title": "Diagnostic Radiology & Imaging Principles: CXR, Acute Abdomen X-Ray, Head CT, FAST Ultrasound & Safety",
        "subject": "Radiology & Imaging",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "source_authority": "west_african_text",
        "content": (
            "DIAGNOSTIC RADIOLOGY & IMAGING PRINCIPLES (MDCN & FINAL MB)\n\n"
            "1. SYSTEMATIC CHEST X-RAY (CXR) INTERPRETATION (RIPE + ABCDE):\n"
            "- Technical quality (RIPE): Rotation (clavicular heads equidistant from spinous processes), Inspiration (5–7 anterior ribs or 9–10 posterior ribs above diaphragm), Projection (PA vs AP — AP magnifies heart!), Exposure (thoracic spine barely visible behind heart).\n"
            "- Cardiomegaly: Cardiothoracic Ratio (CTR) >0.50 on an erect PA film.\n"
            "- Classic Nigerian CXR Patterns:\n"
            "  * Tension Pneumothorax: Hyperlucent hemithorax, absent lung markings beyond visceral pleural edge, contralateral mediastinal & tracheal shift, depressed hemidiaphragm (CLINICAL diagnosis — do NOT delay needle decompression for CXR!).\n"
            "  * Pleural Effusion: Homogeneous basal opacity with concave upper border (Ellis meniscus sign) obliterating costophrenic angle.\n"
            "  * Pulmonary TB: Upper lobe cavitary infiltrates (post-primary), hilar lymphadenopathy (primary), or uniform 1–2 mm 'millet seed' nodules throughout both lungs (Miliary TB).\n"
            "  * Acute Pulmonary Oedema (LVF — ABCDE): Alveolar 'bat-wing' shadowing, Kerley B lines (short horizontal septal lines at lung bases), Cardiomegaly, upper lobe venous Diversion, pleural Effusions.\n"
            "  * Silhouette Sign: Loss of right heart border = Right Middle Lobe consolidation; loss of left heart border = Lingula; loss of hemidiaphragm = Lower lobe.\n\n"
            "2. ACUTE ABDOMEN X-RAY & GI IMAGING:\n"
            "- Pneumoperitoneum (perforated viscus — e.g., typhoid ileal perforation or perforated peptic ulcer): Crescent of FREE AIR UNDER THE RIGHT HEMIDIAPHRAGM on an ERECT CHEST X-RAY (most sensitive plain film; Rigler's double-wall sign on supine AXR).\n"
            "- Small Bowel Obstruction (SBO) vs Large Bowel Obstruction (LBO):\n"
            "  * SBO: CENTRAL dilated loops (>3 cm), valvulae conniventes completely crossing the lumen ('stacked coins' / concertina appearance), multiple step-ladder air-fluid levels on erect AXR.\n"
            "  * LBO: PERIPHERAL dilated loops (>6 cm; caecum >9 cm = high perforation risk!), haustra crossing only partially across lumen.\n"
            "- Sigmoid Volvulus: Huge dilated inverted-U bowel loop arising from pelvis toward RUQ ('coffee-bean' / omega sign).\n"
            "- Intussusception (infants): Ultrasound is gold standard — 'target / doughnut sign' (transverse) and 'pseudokidney sign' (longitudinal); air or hydrostatic enema is both diagnostic and therapeutic unless peritonitis is present.\n\n"
            "3. NEUROIMAGING — NON-CONTRAST CT HEAD IN TRAUMA & STROKE:\n"
            "- Acute blood appears HYPERDENSE (bright white) on non-contrast CT head — FIRST-LINE emergency test in acute stroke (rules out haemorrhage before thrombolysis) and head trauma.\n"
            "- Extradural (Epidural) Haematoma (EDH): BICONVEX (lentiform) hyperdensity that DOES NOT cross suture lines; classically Middle Meningeal Artery rupture after temporal bone fracture (pterion) with 'lucid interval'.\n"
            "- Subdural Haematoma (SDH): CONCAVE (crescent-shaped) hyperdensity (acute) or hypodensity (chronic) that CROSSES suture lines but NOT the falx/tentorium; bridging cortical vein tear (elderly, alcoholics, anticoagulated).\n"
            "- Subarachnoid Haemorrhage (SAH): Hyperdense blood filling basal cisterns ('star sign') and Sylvian fissures; ruptured berry aneurysm (AComA #1).\n\n"
            "4. ULTRASOUND (eFAST), MRI & CONTRAST / RADIATION SAFETY:\n"
            "- eFAST (Extended Focused Assessment with Sonography for Trauma): Rapid bedside scan of 4 abdominal/cardiac windows (Hepatorenal/Morison's pouch — most dependent site supine, Splenorenal, Pelvic/Pouch of Douglas, Subxiphoid pericardial) + bilateral anterior chest for pneumothorax/haemothorax.\n"
            "- Ultrasound & MRI use NO ionizing radiation (preferred in pregnancy and children). MRI contraindications: non-MRI-conditional pacemakers, cochlear implants, metallic intraocular foreign bodies, ferromagnetic aneurysm clips.\n"
            "- IV Iodinated Contrast Nephropathy (CIN): High risk in eGFR <30–45 mL/min, diabetes, dehydration -> Pre-hydrate with IV 0.9% Normal Saline, hold Metformin for 48 hours if eGFR reduced (lactic acidosis risk). Gadolinium (MRI contrast) in severe renal failure (eGFR <30) risks Nephrogenic Systemic Fibrosis (NSF)."
        ),
    },
    {
        "id": "doc-dental-preventive-perio",
        "title": "Preventive Dentistry, Community Oral Health & Periodontology (MDCN Dental BDS)",
        "subject": "Preventive Dentistry & Periodontology",
        "exam_tracks": ["mdcn"],
        "sub_tracks": ["mdcn_dental"],
        "source_authority": "west_african_text",
        "content": (
            "PREVENTIVE DENTISTRY, COMMUNITY ORAL HEALTH & PERIODONTOLOGY (MDCN DENTAL)\n\n"
            "1. DENTAL PLAQUE BIOFILM & PERIODONTAL DISEASE CLASSIFICATION:\n"
            "- Dental Plaque: Organized microbial biofilm embedded in extracellular polysaccharide matrix. Supragingival plaque (aerobic Gram-positive cocci: Streptococcus mutans, S. sanguinis) -> caries & gingivitis. Subgingival plaque (anaerobic Gram-negative rods & spirochaetes — 'Red Complex': Porphyromonas gingivalis, Tannerella forsythia, Treponema denticola) -> periodontitis.\n"
            "- Gingivitis vs Periodontitis:\n"
            "  * Plaque-induced Gingivitis: Reversible inflammation limited to gingiva (erythema, oedema, bleeding on probing), NO clinical attachment loss (CAL), NO alveolar bone loss on radiograph.\n"
            "  * Periodontitis: Irreversible destruction of periodontal ligament and alveolar bone (CAL >=1–2 mm, periodontal pockets >=4 mm, radiographic horizontal/vertical bone loss, tooth mobility). Classified by 2017 AAP/EFP system into Stages I–IV (severity/complexity) and Grades A–C (rate of progression; modified by smoking and HbA1c in diabetes).\n"
            "- Necrotizing Ulcerative Gingivitis (NUG / Vincent's infection): Painful punched-out necrotic interdental papillae, spontaneous bleeding, fetid halitosis (Borrelia vincentii + Fusobacterium) -> Associated with malnutrition, HIV, stress -> Debridement + Oral Metronidazole + Chlorhexidine mouthwash + nutritional support (critical in Nigeria to prevent progression to Noma / Cancrum Oris!).\n\n"
            "2. PERIODONTAL MANAGEMENT:\n"
            "- Phase I (Cause-Related / Non-Surgical Therapy): Oral hygiene instruction (Modified Bass brushing technique + interdental flossing/brushes), risk factor control (smoking cessation, glycaemic control), Scaling and Root Planing (SRP), 0.12–0.2% Chlorhexidine gluconate mouthwash (short-term; side effects: brown tooth staining, altered taste, supragingival calculus).\n"
            "- Phase II (Surgical): Open flap debridement, guided tissue regeneration (GTR), osseous surgery for residual deep pockets (>=6 mm).\n"
            "- Drug-Induced Gingival Overgrowth (classic MDCN exam triad): Phenytoin, Cyclosporine, and Calcium Channel Blockers (Nifedipine, Amlodipine).\n\n"
            "3. PREVENTIVE DENTISTRY & FLUORIDE PROTOCOLS:\n"
            "- Levels of Prevention: Primary (water fluoridation, pit & fissure sealants, diet counselling, oral hygiene); Secondary (early caries detection/restoration, SRP); Tertiary (prostheses, implants, rehabilitation).\n"
            "- Optimal community water fluoridation level: 0.7–1.0 ppm (parts per million). Mechanism: converts hydroxyapatite to acid-resistant fluorapatite, enhances remineralization, inhibits bacterial enolase.\n"
            "- Excess systemic fluoride (>2 ppm during tooth development) causes Dental Fluorosis (mottled enamel); acute fluoride toxicity probable toxic dose = 5 mg F/kg (first aid: milk/calcium to bind fluoride).\n"
            "- Pit and Fissure Sealants: Most effective preventive measure for occlusal pits/fissures of newly erupted first permanent molars.\n\n"
            "4. EPIDEMIOLOGICAL ORAL HEALTH INDICES & ORAL CANCER SCREENING:\n"
            "- DMFT Index (Klein, Palmer & Knutson): Decayed, Missing, Filled permanent Teeth (max score 28 or 32; primary teeth = dmft). Measures cumulative lifetime caries experience.\n"
            "- OHI-S (Simplified Oral Hygiene Index — Greene & Vermillion): Debris Index (DI-S) + Calculus Index (CI-S) on 6 index teeth (16, 11, 26, 36, 31, 46).\n"
            "- CPITN / CPI (Community Periodontal Index): Uses WHO periodontal probe (0.5 mm ball tip, 3.5–5.5 mm black band); codes 0 (healthy) to 4 (pocket >=6 mm).\n"
            "- Oral Cancer Screening: Major risk factors (tobacco smoking/chewing, alcohol synergy, betel quid, HPV-16). Potentially malignant disorders: Erythroplakia (highest malignant transformation risk!), non-homogeneous Leukoplakia, Oral Submucous Fibrosis. Any unexplained oral ulcer persisting >2 weeks MUST be biopsied to rule out Oral Squamous Cell Carcinoma (lateral border of tongue & floor of mouth most common)."
        ),
    },
    {
        "id": "doc-mdcn-ethics-jurisprudence",
        "title": "MDCN Code of Medical Ethics, Clinical Governance, Negligence & Medical Jurisprudence in Nigeria",
        "subject": "Medical Ethics & Jurisprudence",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mdcn_dental", "mbbs_final"],
        "source_authority": "mdcn_ethics",
        "content": (
            "MDCN CODE OF MEDICAL ETHICS & MEDICAL JURISPRUDENCE IN NIGERIA (RED BOOK)\n\n"
            "1. FOUR PILLARS OF BIOMEDICAL ETHICS (BEAUCHAMP & CHILDRESS):\n"
            "- Autonomy: Respecting a competent adult patient's right to make informed decisions about their own body — including refusing life-saving treatment (e.g., adult Jehovah's Witness refusing blood transfusion after full explanation of death risk).\n"
            "- Beneficence: Acting in the patient's best clinical interest.\n"
            "- Non-Maleficence ('Primum non nocere'): Do no harm — avoiding negligent, incompetent, or futile harmful interventions.\n"
            "- Justice: Fair, equitable allocation of healthcare resources without discrimination.\n\n"
            "2. INFORMED CONSENT & CAPACITY IN NIGERIA:\n"
            "- Valid Informed Consent requires 3 elements: (1) Competence/Capacity (understand, retain, weigh information, and communicate a decision), (2) Voluntariness (free from coercion), and (3) Full Disclosure (diagnosis, proposed procedure, material risks, benefits, and alternatives including doing nothing).\n"
            "- Emergencies (Doctrine of Necessity): When an unconscious or incapacitated patient faces imminent death or permanent disability and no legal surrogate is immediately available, the doctor acts in their best interest to save life.\n"
            "- Children & Blood Transfusion (Supreme Court of Nigeria — Esabunor v. Faweya, 2019): While a competent adult may refuse blood transfusion on religious grounds, parents CANNOT refuse life-saving blood transfusion for a minor; the doctor must seek an emergency court order / act under parens patriae to save the child's life!\n\n"
            "3. CONFIDENTIALITY & LAWFUL EXCEPTIONS:\n"
            "- Patient medical information is strictly confidential even after death.\n"
            "- Statutory/Ethical Exceptions where disclosure is permitted/required in Nigeria:\n"
            "  * Express written consent of the patient.\n"
            "  * Notifiable infectious diseases (Lassa fever, Cholera, Yellow Fever, CSM, Ebola — mandatory IDSR reporting to NCDC/State Epidemiologist).\n"
            "  * Statutory gunshot wound / violent crime reporting (Compulsory Treatment and Care for Victims of Gunshot Act 2017 — CRITICAL NIGERIAN LAW: hospitals MUST treat gunshot victims IMMEDIATELY WITHOUT demanding a police report first, then notify police within 2 hours of commencing treatment!).\n"
            "  * Order of a competent Court of Law (subpoena).\n"
            "  * Overriding public interest / imminent serious harm to an identifiable third party (e.g., HIV-positive patient refusing partner disclosure despite counselling).\n\n"
            "4. MEDICAL NEGLIGENCE, VICARIOUS LIABILITY & MDCN DISCIPLINARY TRIBUNAL:\n"
            "- Four legal elements required to prove Medical Negligence (4 D's): (1) Duty of care owed, (2) Dereliction/Breach of standard of care (Bolam test & Bolitho logical-basis test), (3) Direct Causation (but-for test), (4) Damages/Harm suffered.\n"
            "- Res Ipsa Loquitur ('the thing speaks for itself'): Burden shifts to the doctor when harm obviously implies negligence (e.g., retained surgical sponge/instrument, wrong-site surgery).\n"
            "- Vicarious Liability: Hospital/employer is legally liable for negligent acts of its employed doctors/nurses committed in the course of employment.\n"
            "- MDCN Disciplinary Process: Investigative Panel (preliminary inquiry) -> Medical and Dental Practitioners Disciplinary Tribunal (MDPDT — status of a High Court; appeals go directly to the Court of Appeal). Sanctions: Admonition, Suspension (up to 6 months), or Erasure (striking name off the Medical Register).\n\n"
            "5. BREAKING BAD NEWS (SPIKES), DEATH CERTIFICATION & NIGERIAN ABORTION LAW:\n"
            "- SPIKES Protocol: Setting up -> Perception -> Invitation -> Knowledge -> Emotions (empathy) -> Strategy & Summary.\n"
            "- Coroner's Cases (mandatory referral — DO NOT sign routine Medical Certificate of Cause of Death): Unnatural/violent deaths (RTA, homicide, suicide, poisoning), deaths within 24 hours of admission without clear diagnosis, perioperative/anaesthetic deaths, deaths in police/prison custody.\n"
            "- Nigerian Abortion Law (Criminal Code South / Penal Code North): Therapeutic termination of pregnancy is ONLY legally permitted to save the life of the mother (requiring corroboration by another senior practitioner); Criminal abortion is a felony."
        ),
    },
]

NEW_MEQS = [
    {
        "id": "meq-final-psych-nms-suicide",
        "title": "Final MB / MDCN Psychiatry MEQ: Acute Psychosis, Neuroleptic Malignant Syndrome & Suicide Risk",
        "subject": "Psychiatry",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": (
            "A 26-year-old man admitted to the psychiatric ward in Yaba for first-episode schizophrenia receives "
            "high-dose IM Haloperidol over 48 hours. On day 3 he develops fever of 40.2 °C, severe generalized "
            "'lead-pipe' muscular rigidity, fluctuating BP (170/105 to 95/60 mmHg), diaphoresis, mutism, and "
            "serum Creatine Kinase (CK) of 18,500 U/L with dark tea-coloured urine."
        ),
        "total_marks": 16,
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) State your immediate diagnosis, list the FOUR classic clinical features (FEVER), and explain the mechanism of his dark urine.",
                "max_marks": 8,
            },
            {
                "id": "p2",
                "prompt": "(b) Outline his immediate emergency management (including the TWO specific pharmacological agents) and differentiate this condition from Serotonin Syndrome.",
                "max_marks": 8,
            },
        ],
        "model_answers": {
            "p1": (
                "Diagnosis: Neuroleptic Malignant Syndrome (NMS) — life-threatening idiosyncratic dopamine (D2) receptor blockade reaction to Haloperidol. "
                "Four classic features (FEVER): Fever (>38–40 °C), Encephalopathy (confusion/mutism/stupor), Vitals unstable (autonomic instability — labile BP, tachycardia, diaphoresis), Elevated enzymes (markedly raised CK) & Rigidity ('lead-pipe' rigidity). "
                "Dark tea-coloured urine: Myoglobinuria secondary to severe rhabdomyolysis from sustained muscle rigidity, putting him at high risk for Acute Kidney Injury (AKI)."
            ),
            "p2": (
                "Emergency management: (1) IMMEDIATELY STOP Haloperidol (and all dopamine antagonists); (2) Admit to ICU/HDU, airway/oxygen, aggressive IV crystalloid hydration to prevent myoglobinuric AKI & alkalinize urine if needed, active external cooling; "
                "(3) Specific drugs: Bromocriptine (central dopamine D2 agonist) and/or Dantrolene sodium (skeletal muscle relaxant inhibiting sarcoplasmic Ca2+ release) plus IV Benzodiazepines (Lorazepam) for agitation/rigidity. "
                "Differentiation from Serotonin Syndrome: Serotonin Syndrome has rapid onset (<24h after SSRIs/MAOI/Tramadol), HYPERREFLEXIA and inducible CLONUS (especially ankle clonus), and dilated pupils — whereas NMS evolves over days with LEAD-PIPE rigidity and HYPOreflexia/bradykinesia."
            ),
        },
        "marking_rubric": [
            "Identifies Neuroleptic Malignant Syndrome (NMS) secondary to Haloperidol (2 marks)",
            "Lists Fever, Lead-pipe rigidity, Autonomic instability, Altered mental status/Encephalopathy, Elevated CK (3 marks)",
            "Links dark urine to rhabdomyolysis / myoglobinuria & AKI risk (3 marks)",
            "Immediate withdrawal of Haloperidol + IV fluid resuscitation + active cooling (3 marks)",
            "Names Bromocriptine and Dantrolene as specific therapy (3 marks)",
            "Contrasts NMS (lead-pipe rigidity, slow onset) vs Serotonin Syndrome (clonus, hyperreflexia, rapid onset) (2 marks)",
        ],
    },
    {
        "id": "meq-final-trauma-ct-airway",
        "title": "Final MB / MDCN Radiology & Anaesthesia MEQ: Head Trauma CT (EDH), Rapid Sequence Induction & LAST",
        "subject": "Radiology & Imaging",
        "exam_tracks": ["mbbs", "mdcn"],
        "sub_tracks": ["mbbs_final", "mdcn_medical"],
        "vignette": (
            "A 31-year-old okada rider sustains a temporal skull impact in an RTA. After briefly losing consciousness, "
            "he talks coherently for 45 minutes in A&E before rapidly deteriorating to GCS 7/15 with a fixed, dilated "
            "right pupil and left hemiparesis. Emergency non-contrast CT head shows a bright, biconvex (lentiform) "
            "right temporoparietal collection that does NOT cross suture lines with 10 mm midline shift."
        ),
        "total_marks": 16,
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) State the exact CT diagnosis, the vessel most likely torn, the anatomical cause of his right fixed dilated pupil, and the definitive surgical treatment.",
                "max_marks": 8,
            },
            {
                "id": "p2",
                "prompt": "(b) Because his GCS is 7/15, he requires emergency intubation. Outline the steps of Rapid Sequence Induction (RSI), name the gold-standard method to confirm tracheal tube placement, and state TWO neuroprotective measures to lower ICP while awaiting theatre.",
                "max_marks": 8,
            },
        ],
        "model_answers": {
            "p1": (
                "CT Diagnosis: Acute Right Extradural (Epidural) Haematoma (EDH) — classic lucid interval + biconvex/lentiform hyperdensity bounded by suture lines. "
                "Torn vessel: Middle Meningeal Artery (branch of maxillary artery beneath the pterion). "
                "Right fixed dilated pupil: Ipsilateral uncal (transtentorial) herniation compressing parasympathetic fibres of Oculomotor Nerve (CN III) alongside compression of cerebral peduncle causing contralateral (left) hemiparesis. "
                "Definitive treatment: Emergency neurosurgical craniotomy and clot evacuation (with vessel ligation)."
            ),
            "p2": (
                "RSI Steps (with manual in-line cervical spine stabilization): Pre-oxygenate 100% O2 -> IV induction agent (e.g., Etomidate/Propofol/Ketamine maintaining CPP) + rapid paralytic (Rocuronium 1.2 mg/kg or Suxamethonium if no contraindication) -> No routine bag-mask ventilation -> Endotracheal intubation. "
                "Gold-standard tube confirmation: Continuous waveform capnography (EtCO2). "
                "Neuroprotective ICP measures: 30° head-up tilt (neutral neck alignment for venous drainage), IV Osmotic therapy (Mannitol 0.5–1 g/kg or Hypertonic Saline 3%), maintain normocapnia (PaCO2 35–40 mmHg, avoid hypercarbia/hypoxia), maintain MAP/CPP >60–70 mmHg."
            ),
        },
        "marking_rubric": [
            "Identifies Acute Right Extradural (Epidural) Haematoma (2 marks)",
            "Names Middle Meningeal Artery (2 marks)",
            "Explains uncal herniation compressing CN III (2 marks)",
            "States emergency craniotomy & evacuation (2 marks)",
            "Outlines RSI with C-spine immobilization + pre-oxygenation + induction/paralytic (3 marks)",
            "Names continuous waveform capnography (EtCO2) as gold standard (2 marks)",
            "Lists >=2 ICP lowering measures (30° head elevation, Mannitol/Hypertonic saline, normoxia/normocapnia) (3 marks)",
        ],
    },
]

NEW_OSCE_STATIONS = [
    {
        "id": "osce-derm-sjs-cotrimoxazole-counsel",
        "title": "Stevens-Johnson Syndrome (SJS) Drug Reaction Emergency & Patient Counselling",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "station_type": "Emergency & Data",
        "subject": "Dermatology",
        "difficulty": "clinical",
        "duration_seconds": 300,
        "candidate_instructions": (
            "You are the Medical Officer in A&E. A 29-year-old woman started Cotrimoxazole (Septrin) 10 days ago "
            "for a urinary tract infection. She presents with high fever, painful red eyes, haemorrhagic lip/oral "
            "ulcers, and blistering rash peeling off 8% of her trunk (positive Nikolsky sign). "
            "Take a focused drug/allergy history, explain the life-threatening diagnosis calmly, and outline your "
            "immediate emergency management and lifelong drug-avoidance safety plan."
        ),
        "patient_persona": (
            "You are Chidinma, 29, terrified because your skin is peeling and your mouth and eyes burn badly. "
            "You took Septrin bought from a pharmacy 10 days ago. Ask: 'Doctor, should I finish my Septrin dose "
            "so the infection doesn't come back? Will I go blind?' Respond with relief when the doctor reassures "
            "you, stops the drug immediately, and explains eye specialist care."
        ),
        "checklist": [
            {"id": "c1", "item": "Greets patient warmly, acknowledges severe pain/distress, and asks focused drug exposure timeline (Septrin/sulfonamides)", "weight": 2, "critical_safety": False},
            {"id": "c2", "item": "Clearly identifies Stevens-Johnson Syndrome (SJS) as a severe immune drug reaction", "weight": 2, "critical_safety": False},
            {"id": "c3", "item": "IMMEDIATELY stops Cotrimoxazole (Septrin) and warns NEVER to take sulfonamide drugs again (critical safety)", "weight": 4, "critical_safety": True},
            {"id": "c4", "item": "Initiates emergency hospital/Burns-unit supportive care: IV fluids, analgesia, sterile non-adherent wound dressings & infection monitoring", "weight": 3, "critical_safety": False},
            {"id": "c5", "item": "Requests URGENT Ophthalmology review to protect corneas and prevent blindness/symblepharon (critical safety)", "weight": 4, "critical_safety": True},
            {"id": "c6", "item": "Counsels on wearing a MedicAlert bracelet / carrying written allergy card and avoiding all sulfonamides (e.g., Fansidar)", "weight": 2, "critical_safety": False},
        ],
        "examiner_viva_notes": "Failure to stop Cotrimoxazole immediately or failure to refer urgently to Ophthalmology in SJS with ocular involvement is a critical safety omission in MDCN OSCE.",
    },
    {
        "id": "osce-anaesth-preop-consent-airway",
        "title": "Pre-Operative Anaesthesia Assessment, Fasting & Informed Consent (Elective Herniorrhaphy)",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "station_type": "Counseling & Ethics",
        "subject": "Anaesthesia & Critical Care",
        "difficulty": "foundation",
        "duration_seconds": 300,
        "candidate_instructions": (
            "You are assessing Mr. Ibrahim, a 52-year-old man with well-controlled hypertension (on Amlodipine) "
            "scheduled for elective right inguinal hernia repair tomorrow morning. Conduct a focused pre-anaesthetic "
            "evaluation (medical/allergy/airway/prior anaesthesia history), explain fasting rules, discuss Spinal vs "
            "General Anaesthesia risks/benefits, and obtain valid informed consent."
        ),
        "patient_persona": (
            "You are Mr. Ibrahim, 52. You take Amlodipine 5 mg every morning for mild hypertension, have no drug "
            "allergies, and have never had surgery before. You are anxious about 'not waking up' if put to sleep. "
            "Ask: 'Can I drink water in the morning to swallow my blood pressure tablet? What are the risks of spinal injection?'"
        ),
        "checklist": [
            {"id": "c1", "item": "Introduces self, confirms identity/procedure, and takes focused pre-op history (medications, allergies, exercise tolerance, prior anaesthesia/family MH)", "weight": 2, "critical_safety": False},
            {"id": "c2", "item": "Performs airway assessment check (mouth opening/Mallampati, loose teeth/dentures, neck mobility) and assigns ASA Class II", "weight": 3, "critical_safety": False},
            {"id": "c3", "item": "Gives accurate fasting (NPO) instructions: no solid food for 6 hours, clear water permitted up to 2 hours pre-op — AND advises taking morning Amlodipine with a small sip of water (critical safety)", "weight": 4, "critical_safety": True},
            {"id": "c4", "item": "Explains Spinal vs General Anaesthesia clearly in plain language without jargon", "weight": 2, "critical_safety": False},
            {"id": "c5", "item": "Discloses material risks (hypotension, post-dural puncture headache, rare nerve injury/infection for spinal; sore throat, nausea, aspiration for GA) honestly (critical safety)", "weight": 3, "critical_safety": True},
            {"id": "c6", "item": "Checks patient understanding, answers fears empathetically, and confirms voluntary informed consent", "weight": 2, "critical_safety": False},
        ],
        "examiner_viva_notes": "MDCN ethics & pre-op stations test structured ASA/airway assessment, safe fasting + antihypertensive continuation, and honest disclosure of material risks without coercion.",
    },
]


def main() -> None:
    # 1. Update knowledge_guidelines.json
    kb_path = SEED_DIR / "knowledge_guidelines.json"
    docs = json.loads(kb_path.read_text(encoding="utf-8"))

    # Re-tag existing sub-specialty monographs into their standalone subjects
    retagged = 0
    for d in docs:
        t = d["title"].lower()
        if "psychiatry:" in t:
            d["subject"] = "Psychiatry"
            d["exam_tracks"] = sorted(set(d.get("exam_tracks", []) + ["mdcn", "mbbs"]))
            d["sub_tracks"] = sorted(set(d.get("sub_tracks", []) + ["mdcn_medical", "mbbs_final"]))
            retagged += 1
        elif "ophthalmology & ent" in t:
            d["subject"] = "Ophthalmology & ENT"
            d["exam_tracks"] = sorted(set(d.get("exam_tracks", []) + ["mdcn", "mbbs"]))
            d["sub_tracks"] = sorted(set(d.get("sub_tracks", []) + ["mdcn_medical", "mbbs_final"]))
            retagged += 1
        elif "orthopaedics & trauma" in t:
            d["subject"] = "Orthopaedics & Trauma"
            d["exam_tracks"] = sorted(set(d.get("exam_tracks", []) + ["mdcn", "mbbs", "primaries"]))
            d["sub_tracks"] = sorted(set(d.get("sub_tracks", []) + ["mdcn_medical", "mbbs_final", "primary_wacs"]))
            retagged += 1
        elif d.get("subject") in ("Chemical Pathology", "Haematology"):
            d["exam_tracks"] = sorted(set(d.get("exam_tracks", []) + ["mbbs", "primaries"]))
            d["sub_tracks"] = sorted(set(d.get("sub_tracks", []) + ["mbbs_3rd", "primary_wacp", "primary_npmcn"]))

    existing_ids = {d["id"] for d in docs}
    added_docs = 0
    for nd in NEW_MONOGRAPHS:
        if nd["id"] not in existing_ids:
            docs.append(nd)
            added_docs += 1
    kb_path.write_text(json.dumps(docs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[KB] Retagged {retagged} specialty docs, added {added_docs} new monographs -> total={len(docs)}")

    # 2. Cross-tag Chemical Pathology & Haematology MCQs into primaries too
    qb_path = SEED_DIR / "question_bank.json"
    qs = json.loads(qb_path.read_text(encoding="utf-8"))
    q_updated = 0
    for q in qs:
        if q.get("subject") in ("Chemical Pathology", "Haematology"):
            et = set(q.get("exam_tracks", []))
            st = set(q.get("sub_tracks", []))
            et.update(["mbbs", "primaries"])
            st.update(["mbbs_3rd", "primary_wacp", "primary_npmcn"])
            q["exam_tracks"] = sorted(et)
            q["sub_tracks"] = sorted(st)
            q_updated += 1
    qb_path.write_text(json.dumps(qs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[QB] Cross-tagged {q_updated} ChemPath/Haem MCQs into WACP/NPMCN primaries -> total={len(qs)}")

    # 3. Append new MEQ cases
    meq_path = SEED_DIR / "meq_cases.json"
    meqs = json.loads(meq_path.read_text(encoding="utf-8"))
    meq_ids = {m["id"] for m in meqs}
    added_meqs = 0
    for nm in NEW_MEQS:
        if nm["id"] not in meq_ids:
            meqs.append(nm)
            added_meqs += 1
    meq_path.write_text(json.dumps(meqs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MEQ] Added {added_meqs} new MEQ cases -> total={len(meqs)}")

    # 4. Append new OSCE stations
    osce_path = SEED_DIR / "osce_stations.json"
    osces = json.loads(osce_path.read_text(encoding="utf-8"))
    osce_ids = {o["id"] for o in osces}
    added_osce = 0
    for no in NEW_OSCE_STATIONS:
        if no["id"] not in osce_ids:
            osces.append(no)
            added_osce += 1
    osce_path.write_text(json.dumps(osces, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OSCE] Added {added_osce} new OSCE stations -> total={len(osces)}")


if __name__ == "__main__":
    main()
