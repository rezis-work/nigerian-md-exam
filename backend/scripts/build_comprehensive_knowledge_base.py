#!/usr/bin/env python3
"""
Build the comprehensive 50-monograph Nigerian Medical Exam Knowledge Base
(data/seed/knowledge_guidelines.json) covering every core subject across:
  - MDCN Licensing Assessment (Medical & Dental)
  - MBBS Professional Exams (2nd MB, 3rd MB, Final MB)
  - Postgraduate Residency Primaries (WACS, WACP, NPMCN)
"""
import json
from pathlib import Path

SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed" / "knowledge_guidelines.json"

NEW_MONOGRAPHS = [
    # =========================================================================
    # 1. INTERNAL MEDICINE (+7 -> 9 total)
    # =========================================================================
    {
        "id": "ng-med-cardiology-acs-hf-rhd",
        "title": "Cardiology Mastery: ACS/STEMI, Heart Failure, Rheumatic Heart Disease & Arrhythmias",
        "source_citation": "Nigerian Cardiac Society / FMOH STG / ESC-AHA Clinical Guidelines",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "ACS, Heart Failure, Rheumatic Heart Disease, Endocarditis & Arrhythmias",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In Nigeria, Hypertensive Heart Disease and Rheumatic Heart Disease (Mitral Stenosis/Regurgitation) are top causes of Heart Failure & Valvular AF; NEVER use DOACs in moderate-to-severe Mitral Stenosis—prescribe Warfarin (INR 2.0–3.0)!",
        "content": (
            "ACUTE CORONARY SYNDROME (ACS): Perform 12-lead ECG within 10 minutes. STEMI criteria: >=1 mm ST elevation in >=2 contiguous limb leads (or >=2 mm V2–V3 in men, >=1.5 mm in women) or new LBBB. "
            "Immediate management: chewed Aspirin 300 mg + P2Y12 inhibitor (Clopidogrel 300–600 mg loading), IV analgesia, O2 ONLY if SpO2 <94%, urgent reperfusion (Primary PCI within 120 min or Thrombolysis e.g. Streptokinase/Tenecteplase within 12h if PCI unavailable). "
            "INFERIOR STEMI (II, III, aVF; RCA occlusion): Check right-sided V4R before giving GTN/Nitrates—avoid nitrates in RV infarction (preload-dependent hypotension; treat with IV 0.9% NaCl). "
            "HEART FAILURE (HFrEF EF <=40%): Four pillars reducing mortality: ACEi/ARB/ARNI, Beta-blocker (Bisoprolol/Carvedilol/Metoprolol succinate), MRA (Spironolactone), and SGLT2 inhibitor (Dapagliflozin/Empagliflozin); Loop diuretic (Frusemide) relieves congestion. "
            "RHEUMATIC FEVER & RHD (Modified Jones Criteria): Major (JONES): Joints (migratory polyarthritis), Carditis, Nodules (subcutaneous), Erythema marginatum, Sydenham chorea; Minor: fever, arthralgia, raised ESR/CRP, prolonged PR + evidence of Group A Strep (ASO titre). "
            "Secondary prophylaxis: IM Benzathine Penicillin G 1.2 MU every 3–4 weeks. Mitral Stenosis: tapping undisplaced apex, loud S1, opening snap, low-pitched rumbling mid-diastolic murmur best heard with BELL in left lateral expiration; causes Valvular AF -> Warfarin (DOACs contraindicated). "
            "INFECTIVE ENDOCARDITIS (Modified Duke Criteria): Native valve subacute = Strep. viridans; IVDU/prosthetic = Staph. aureus (tricuspid); IV Ceftriaxone/Gentamicin or Vancomycin + Gentamicin for 4–6 weeks. "
            "ARRHYTHMIAS: Unstable VT with pulse -> Synchronized DC Cardioversion (100–150 J); Pulseless VT/VF -> Unsynchronized Defibrillation + CPR; Stable VT -> IV Amiodarone 300 mg (NEVER Verapamil in broad-complex tachycardia!). Complete (3rd-degree) AV block -> Atropine trial, transcutaneous pacing, permanent pacemaker."
        ),
    },
    {
        "id": "ng-med-endocrinology-dka-thyroid-adrenal",
        "title": "Endocrinology Emergencies: Diabetes, DKA, HHS, Thyroid Storm & Adrenal Crisis",
        "source_citation": "FMOH Nigeria STG / Davidson's Principles & Practice of Medicine",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "DKA, HHS, Hypoglycaemia, Thyroid & Adrenal Emergencies",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In DKA, ALWAYS start IV 0.9% Normal Saline FIRST and check serum K+ before insulin—if K+ <3.3 mmol/L, HOLD insulin and replace K+ first to prevent fatal hypokalaemic cardiac arrest!",
        "content": (
            "DIABETES MELLITUS DIAGNOSIS: Fasting Plasma Glucose >=7.0 mmol/L (126 mg/dL), 2-hr OGTT >=11.1 mmol/L (200 mg/dL), HbA1c >=6.5%, or classic symptoms + Random BG >=11.1 mmol/L. First-line T2DM drug: Metformin (contraindicated if eGFR <30 mL/min due to lactic acidosis). "
            "DIABETIC KETOACIDOSIS (DKA): Triad of hyperglycaemia (>11–13.9 mmol/L), ketonaemia/ketonuria (>=2+), and High Anion Gap Metabolic Acidosis (pH <7.3, HCO3- <15 mmol/L). "
            "Management: (1) IV 0.9% Normal Saline FIRST (1 L/1st hr, 1 L/2h, 1 L/2h, 1 L/4h). (2) Potassium rule: K+ >5.2 -> no K+; K+ 3.3–5.2 -> add 20–40 mmol KCl per litre once urine output established; K+ <3.3 -> HOLD insulin and replace K+ first! "
            "(3) Fixed-rate IV Soluble Insulin 0.1 U/kg/hr (no bolus). (4) When BG drops <=14 mmol/L (250 mg/dL), add 5% or 10% Dextrose and CONTINUE IV insulin until ketones clear and anion gap normalizes. Avoid routine NaHCO3 unless pH <6.9. "
            "HYPEROSMOLAR HYPERGLYCAEMIC STATE (HHS): Elderly T2DM, severe hyperglycaemia (>30 mmol/L), serum osmolality >320 mOsm/kg, NO significant ketosis/acidosis (pH >7.3). Treat primarily with cautious IV 0.9% NaCl + low-dose insulin (0.05 U/kg/hr) only after fluid rehydration + LMWH thromboprophylaxis (high VTE risk). "
            "THYROID DISORDERS: Graves' disease (TSH-receptor stimulating Ab, exophthalmos, pretibial myxoedema) -> Carbimazole (agranulocytosis warning: sore throat/fever -> check FBC!; in 1st trimester pregnancy use Propylthiouracil [PTU]). Thyroid Storm: Propranolol + PTU (blocks T4->T3) + Lugol's Iodine (give 1 hr AFTER PTU!) + IV Hydrocortisone + cooling. "
            "ADRENAL CRISIS (Addison's): Hyponatraemia, Hyperkalaemia, Hypoglycaemia, Hypotension, hyperpigmentation. Immediate IV Hydrocortisone 100 mg stat (then 50–100 mg q6h) + rapid IV 0.9% NaCl + dextrose—NEVER delay steroids for Synacthen test!"
        ),
    },
    {
        "id": "ng-med-nephrology-aki-ckd-electrolytes",
        "title": "Nephrology & Electrolytes: AKI, CKD, Nephrotic/Nephritic Syndromes & Hyperkalaemia",
        "source_citation": "Nigerian Association of Nephrology / KDIGO / FMOH STG",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "AKI, CKD, Glomerulonephritis, Hyperkalaemia & Hyponatraemia",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In Nigeria, chronic glomerulonephritis, hypertension, diabetic nephropathy, herbal nephrotoxins, and obstructive uropathy are leading causes of CKD; severe hyperkalaemia with ECG changes demands immediate 10 mL 10% IV Calcium Gluconate FIRST!",
        "content": (
            "ACUTE KIDNEY INJURY (KDIGO): Rise in serum Cr >=26.5 µmol/L (0.3 mg/dL) in 48h, >=1.5x baseline in 7d, or urine output <0.5 mL/kg/hr for >=6h. "
            "Pre-renal (hypovolaemia, sepsis: FENa <1%, BUN:Cr >20:1, hyaline casts) vs Intrinsic ATN (ischaemia, gentamicin, contrast, herbal toxins: FENa >2%, muddy brown granular casts) vs Post-renal (BPH, stones -> renal ultrasound + catheter). "
            "URGENT DIALYSIS INDICATIONS (AEIOU): Acidosis (refractory pH <7.1), Electrolytes (refractory K+ >6.5), Intoxications (methanol, ethylene glycol, lithium, salicylates), Overload (refractory pulmonary oedema), Uraemia (pericarditis, encephalopathy, bleeding). "
            "SEVERE HYPERKALAEMIA (K+ >=6.5 or ECG peaked T waves / flat P / wide QRS): (1) Membrane stabilization: 10 mL 10% IV Calcium Gluconate over 2–5 min (works in 1–3 min, does NOT lower K+). (2) Intracellular shift: 10 U Soluble Insulin in 50 mL 50% Dextrose IV + nebulised Salbutamol 10–20 mg. (3) Elimination: Calcium Resonium, Frusemide if passing urine, urgent haemodialysis. "
            "NEPHROTIC SYNDROME: Heavy proteinuria (>3.5 g/24h), hypoalbuminaemia (<25 g/L), severe oedema, hyperlipidaemia; hypercoagulable (renal vein thrombosis via loss of Antithrombin III). Children: Minimal Change Disease (steroid-sensitive). Adults: FSGS (common in Africans/HIVAN), Membranous. "
            "NEPHRITIC SYNDROME: Haematuria (red cell casts, dysmorphic RBCs), hypertension, oliguria, mild proteinuria (e.g. Post-Strep GN: low C3, elevated ASO, 1–3 wks post-pharyngitis/impetigo). "
            "HYPONATRAEMIA: Avoid correcting chronic hyponatraemia faster than 8–10 mmol/L per 24h to prevent Osmotic Demyelination Syndrome (Central Pontine Myelinolysis). Severe symptomatic seizures -> 100–150 mL 3% hypertonic saline IV bolus."
        ),
    },
    {
        "id": "ng-med-respiratory-asthma-pneumonia-pe",
        "title": "Respiratory Medicine: Asthma, Pneumonia (CURB-65), COPD, PE & Pleural Effusion",
        "source_citation": "FMOH Nigeria STG / BTS-GINA Guidelines / Davidson's Medicine",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "Acute Severe Asthma, CAP, COPD, Pulmonary Embolism & Pleural Effusion",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In Nigerian exams, always consider Pulmonary TB in any unilateral lymphocytic exudative pleural effusion or chronic cough >2 weeks; in Life-Threatening Asthma, a NORMAL or rising PaCO2 is an ominous sign of impending respiratory arrest!",
        "content": (
            "ACUTE SEVERE ASTHMA: Inability to complete sentences, RR >=25/min, HR >=110/min, PEFR 33–50% predicted. "
            "LIFE-THREATENING ASTHMA: PEFR <33%, SpO2 <92%, Silent Chest, Cyanosis, Exhaustion, Confusion, Bradycardia/Hypotension, or NORMAL/HIGH PaCO2! "
            "Management: High-flow O2 (target 94–98%), O2-driven nebulised Salbutamol 5 mg (back-to-back) + Ipratropium bromide 0.5 mg, systemic steroid (IV Hydrocortisone 100–200 mg or oral Prednisolone 40–50 mg), single-dose IV Magnesium Sulfate 2 g over 20 min if poor response; ICU/intubation if deteriorating. "
            "COMMUNITY-ACQUIRED PNEUMONIA (CURB-65): Confusion (AMT <=8), Urea >7 mmol/L, RR >=30, BP <90/60, Age >=65 (1 pt each). 0–1: outpatient Amoxicillin (or Doxycycline/Azithromycin); 2: hospital Amoxicillin + Macrolide; 3–5 (Severe): IV Co-amoxiclav or Ceftriaxone + Azithromycin/Clarithromycin. "
            "COPD EXACERBATION: Controlled O2 via Venturi mask targeting SpO2 88–92% (avoid hyperoxic CO2 narcosis!), nebulised Salbutamol + Ipratropium, oral Prednisolone 30–40 mg x 5d, antibiotics if purulent sputum, NIV (BiPAP) if respiratory acidosis pH 7.25–7.35. "
            "PULMONARY EMBOLISM (PE): Wells Score >4 -> CTPA (gold standard) + immediate anticoagulation (LMWH/DOAC; IV Thrombolysis Alteplase if massive PE with shock BP <90). Classic ECG: Sinus tachycardia (most common), S1Q3T3 (specific but uncommon). "
            "PLEURAL EFFUSION (Light's Criteria for EXUDATE — any 1): Pleural/Serum Protein >0.5, Pleural/Serum LDH >0.6, or Pleural LDH >2/3 upper limit of normal serum LDH. Transudates = HF, cirrhosis, nephrotic; Exudates = TB (lymphocytic, high ADA), parapneumonic/empyema (pH <7.2 -> chest tube!), malignancy."
        ),
    },
    {
        "id": "ng-med-neurology-stroke-meningitis-epilepsy",
        "title": "Neurology Mastery: Stroke, Meningitis Belt (NCDC), Status Epilepticus, GBS & Myasthenia",
        "source_citation": "NCDC Cerebrospinal Meningitis Guidelines / FMOH STG / Neurology Blueprint",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "Stroke, Bacterial Meningitis, Status Epilepticus, GBS & Myasthenia Gravis",
        "source_authority": "ncdc",
        "nigeria_vs_international_note": "In Nigeria's Meningitis Belt (Northern states, Jan–May Harmattan), Neisseria meningitidis is epidemic-prone: give IV Ceftriaxone immediately, single-dose oral Ciprofloxacin 500 mg prophylaxis to close contacts, and NOTIFY LGA DSNO/NCDC immediately!",
        "content": (
            "ACUTE STROKE: Check Random Blood Glucose FIRST (exclude hypoglycaemia mimic!). Urgent Non-Contrast Brain CT BEFORE Aspirin 300 mg to exclude intracerebral haemorrhage. "
            "Ischaemic stroke within 4.5h (no contraindications) -> IV Alteplase thrombolysis (BP must be <185/110); otherwise Aspirin 300 mg x 14 days (after CT rules out bleed), NPO until swallow screen, do NOT aggressively drop BP unless >220/120 (or >185/110 for thrombolysis). "
            "Localization: MCA -> contralateral face & arm > leg weakness + aphasia (dominant); ACA -> contralateral leg > arm + urinary incontinence; PCA -> contralateral homonymous hemianopia with macular sparing. UMN CN VII spares forehead; LMN Bell's palsy involves forehead! "
            "BACTERIAL MENINGITIS (NCDC Nigeria): Triad of fever, neck stiffness, altered mental status (+ Kernig's/Brudzinski's signs, purpuric rash in meningococcaemia). CSF: turbid, PMN predominance, high protein, LOW glucose (<40% serum). "
            "NEVER delay antibiotics for LP/CT! First-line: IV Ceftriaxone 2 g q12h (+ IV Dexamethasone before/with 1st dose in pneumococcal; add Ampicillin if >50y/pregnant/immunocompromised for Listeria). Do CT BEFORE LP if papilloedema, focal deficit, GCS <12, or new seizures. Close contact prophylaxis for N. meningitidis: single oral Ciprofloxacin 500 mg (or IM Ceftriaxone in pregnancy) + mandatory NCDC IDSR notification! "
            "STATUS EPILEPTICUS (>5 min continuous seizure or >=2 seizures without recovery): ABC + O2 + check glucose (50 mL 50% dextrose + Thiamine if alcoholic). 0–5 min: IV Lorazepam 4 mg (or IV Diazepam 10 mg / IM Midazolam 10 mg). 10–20 min: IV Phenytoin 20 mg/kg (or Levetiracetam / Valproate). Refractory (>30 min): ICU intubation + Propofol/Midazolam infusion. "
            "GUILLAIN-BARRE SYNDROME: Ascending symmetric flaccid paralysis + areflexia post-Campylobacter/URI; CSF shows albuminocytological dissociation (high protein, normal WBC). Monitor Forced Vital Capacity (FVC) closely; treat with IVIG or Plasmapheresis (steroids do NOT work!). "
            "MYASTHENIA GRAVIS: Fatigable ptosis/diplopia/bulbar weakness (anti-AChR Ab; thymoma association). Treat with Pyridostigmine + steroids/azathioprine; Myasthenic crisis -> ICU + IVIG/Plasmapheresis (avoid aminoglycosides, MgSO4, beta-blockers)."
        ),
    },
    {
        "id": "ng-med-gi-hepatology-hbv-cirrhosis-ugib",
        "title": "Gastroenterology & Hepatology: Upper GI Bleed, Hepatitis B, Cirrhosis, SBP & HCC",
        "source_citation": "FMOH Nigeria Viral Hepatitis Guidelines / SOGHIN / Davidson's Medicine",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "Upper GI Bleeding, Hepatitis B Serology, Cirrhosis, SBP & Hepatocellular Carcinoma",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "Hepatitis B virus (HBV) + dietary Aflatoxin B1 synergy is the #1 driver of Liver Cirrhosis and Hepatocellular Carcinoma (HCC) in Nigeria; always screen HBsAg and vaccinate at birth (HepB0 within 24h)!",
        "content": (
            "UPPER GI BLEEDING (Haematemesis/Melaena): Resuscitate FIRST (2x16G IV lines, crystalloids, G&XM blood; transfuse if Hb <7 g/dL). Suspected variceal bleed -> IV Terlipressin/Octreotide + IV Ceftriaxone (SBP prophylaxis!) + urgent OGD (<12h) for endoscopic band ligation. Peptic ulcer bleed -> IV PPI (Omeprazole) + OGD (<24h) + H. pylori triple therapy (PPI + Amoxicillin + Clarithromycin/Metronidazole x 14d). "
            "HEPATITIS B SEROLOGY (High-Yield Exam Grid): HBsAg+ = active infection (>6m = chronic); Anti-HBs+ ONLY = vaccinated; Anti-HBs+ & Anti-HBc(IgG)+ = resolved past infection; Anti-HBc IgM+ = acute infection (sole marker in 'window period'!); HBeAg+ = high infectivity/replication. First-line Nigerian chronic HBV drug: Tenofovir (TDF) or Entecavir. "
            "LIVER CIRRHOSIS & COMPLICATIONS: Portal hypertension -> Ascites (SAAG >=1.1 g/dL; treat with low-salt diet + Spironolactone + Frusemide + therapeutic paracentesis with IV Albumin if >5 L removed). "
            "SPONTANEOUS BACTERIAL PERITONITIS (SBP): Diagnostic paracentesis ascitic PMN >=250 cells/mm³ (E. coli most common) -> IV Ceftriaxone or Cefotaxime x 5d + IV Albumin (prevents hepatorenal syndrome!). "
            "HEPATIC ENCEPHALOPATHY: Asterixis (flapping tremor), confusion/coma precipitated by GI bleed, infection, constipation, hypokalaemia, sedatives. Treat precipitant + Oral Lactulose (target 2–3 soft stools/day; traps NH4+) + Rifaximin. "
            "HEPATOCELLULAR CARCINOMA (HCC): Hard, nodular, tender hepatomegaly with hepatic bruit in HBV/cirrhosis patient; markedly elevated Alpha-Fetoprotein (AFP >400 ng/mL) + triphasic CT showing arterial hyperenhancement & portal-venous washout."
        ),
    },
    {
        "id": "ng-med-haem-rheum-snakebite-anaphylaxis",
        "title": "Haematology, Rheumatology, Nigerian Snakebite (Echis ocellatus) & Anaphylaxis",
        "source_citation": "FMOH Nigeria Snakebite Guidelines / NCDC / British Society for Haematology",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Internal Medicine",
        "subtopic": "Anaemias, Haematological Malignancies, SLE/RA, Carpet Viper Snakebite & Anaphylaxis",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In Northern/Middle-Belt Nigeria (Gombe, Plateau, Benue), Saw-Scaled Carpet Viper (Echis ocellatus) is the leading venomous snakebite: diagnose coagulopathy with 20-Minute Whole Blood Clotting Test (20WBCT), treat with EchiTAb-G / EchiTAb-Plus antivenom, and NEVER apply tourniquets or incise the wound!",
        "content": (
            "ANAEMIAS: Microcytic (MCV <80): Iron Deficiency (low ferritin, high TIBC, koilonychia; hookworm/menorrhagia/GI malignancy), Thalassaemia (normal/high ferritin, elevated HbA2), Anaemia of Chronic Disease (high ferritin, low TIBC). Macrocytic (MCV >100): Vit B12 deficiency (subacute combined degeneration of spinal cord + hypersegmented neutrophils) vs Folate deficiency (NEVER give Folate alone without ruling out B12 deficiency—worsens neuropathy!). "
            "HAEMATOLOGICAL MALIGNANCIES: CML = Philadelphia chromosome t(9;22) BCR-ABL, massive splenomegaly, basophilia -> Imatinib (tyrosine kinase inhibitor). AML = Auer rods, M3 APML t(15;17) -> ATRA (risk of DIC). Multiple Myeloma (CRAB: HyperCalcaemia, Renal failure, Anaemia, lytic Bone lesions/Bence-Jones protein). Tumour Lysis Syndrome -> High K+, High PO4, High Uric acid, LOW Ca2+ -> hydrate + Allopurinol/Rasburicase. "
            "RHEUMATOLOGY: SLE (malar rash, discoid rash, photosensitivity, oral ulcers, arthritis, serositis, nephritis; ANA sensitive, anti-dsDNA & anti-Smith specific -> Hydroxychloroquine + steroids/MMF). Rheumatoid Arthritis (symmetric MCP/PIP morning stiffness >1h, spares DIPs; anti-CCP specific -> Methotrexate + folic acid). Acute Gout (negatively birefringent needle-shaped monosodium urate crystals -> NSAIDs/Colchicine; start Allopurinol AFTER acute attack settles). "
            "NIGERIAN CARPET VIPER SNAKEBITE (Echis ocellatus): Causes local swelling/necrosis + consumptive coagulopathy (bleeding gums, haematuria, non-clotting blood). Bedside test: 20-Minute Whole Blood Clotting Test (20WBCT) in clean dry glass tube—unclotted at 20 min = systemic envenomation! Specific treatment: IV EchiTAb-G (monospecific) or EchiTAb-Plus (polyspecific) antivenom + tetanus prophylaxis + analgesia (avoid NSAIDs/aspirin). NEVER apply tight tourniquets, cut/suck wounds, or apply black stone! "
            "ANAPHYLAXIS: STOP trigger immediately, high-flow O2, lay flat + legs up, IMMEDIATE IM Adrenaline 0.5 mg (0.5 mL of 1:1,000) into anterolateral mid-thigh (repeat q5min; NEVER undiluted IV 1:1,000!), then IV 0.9% NaCl bolus + IV Hydrocortisone 200 mg + IV Chlorpheniramine 10 mg; observe 6–12h for biphasic reaction."
        ),
    },

    # =========================================================================
    # 2. SURGERY & SURGICAL SPECIALTIES (+6 -> 7 total)
    # =========================================================================
    {
        "id": "ng-surg-atls-trauma-shock-burns",
        "title": "Trauma (ATLS), Haemorrhagic Shock, Head Injury & Burns Resuscitation (Parkland)",
        "source_citation": "Badoe's Principles & Practice of Surgery in the Tropics / ATLS 10th Ed",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Surgery",
        "subtopic": "ATLS Primary Survey, Chest Trauma, Head Injury & Burns Parkland Formula",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Parkland Burns Formula (4 mL × weight [kg] × %TBSA Ringer's Lactate), give HALF in the first 8 hours counted FROM THE TIME OF BURN (NOT hospital arrival!), and monitor urine output >=0.5 mL/kg/hr (adults) or >=1 mL/kg/hr (children).",
        "content": (
            "ATLS PRIMARY SURVEY (ABCDE): Airway + C-spine immobilization; Breathing (identify lethal 6: Tension Pneumothorax, Open Pneumothorax, Massive Haemothorax, Flail Chest, Cardiac Tamponade, Airway obstruction); Circulation + haemorrhage control (2x16G IV lines, warmed crystalloids, Tranexamic acid 1 g IV within 3h); Disability (GCS, pupils, glucose); Exposure + prevent hypothermia. "
            "CHEST TRAUMA: Tension Pneumothorax (hypotension, distended neck veins, tracheal shift away, absent breath sounds/hyperresonance) -> CLINICAL diagnosis! Immediate needle thoracostomy (2nd ICS MCL or 4th/5th ICS AAL) BEFORE CXR, then chest tube + UWSD in 5th ICS mid-axillary line (Triangle of Safety, above superior rib border). Cardiac Tamponade (Beck's triad: hypotension, muffled heart sounds, JVP distension) -> Pericardiocentesis / thoracotomy. Massive Haemothorax (>1500 mL initial or >200 mL/hr x 2–4h) -> Emergency Thoracotomy! "
            "HAEMORRHAGIC SHOCK: Class I (<15% / <750 mL, normal vitals); Class II (15–30%, tachycardia >100, narrow pulse pressure); Class III (30–40%, hypotension, tachycardia >120, confused -> blood needed); Class IV (>40%, >2000 mL, lethal hypotension/lethargy). "
            "HEAD INJURY: GCS <=8 = intubate ('GCS 8, intubate!'). Epidural Haematoma: Biconvex (lentiform) CT hyperdensity, Middle Meningeal Artery at pterion, lucid interval, stops at sutures -> urgent craniotomy. Subdural Haematoma: Concave (crescentic/banana) CT, bridging veins, crosses sutures (elderly/alcoholics). Basal Skull Fracture: Battle's sign, raccoon eyes, CSF rhinorrhoea/otorrhoea (avoid NG tube -> pass orogastric!). "
            "BURNS RESUSCITATION: Adult Rule of Nines (Head 9%, each Arm 9%, Anterior trunk 18%, Posterior trunk 18%, each Leg 18%, Perineum 1%). Parkland Formula (burns >=15% adult or >=10% child): 4 mL × kg × %TBSA of Ringer's Lactate over 24h; 1st half in first 8h FROM TIME OF INJURY, 2nd half over next 16h. Inhalation injury (singed nasal hairs, carbonaceous sputum, hoarseness) -> early endotracheal intubation!"
        ),
    },
    {
        "id": "ng-surg-gi-hpb-hernia-obstruction",
        "title": "GI & Hepatobiliary Surgery: Appendicitis, Bowel Obstruction, Volvulus, Hernias & Pancreatitis",
        "source_citation": "Badoe's Principles & Practice of Surgery / Bailey & Love",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Surgery",
        "subtopic": "Appendicitis, SBO, Sigmoid Volvulus, Hernias, Cholecystitis & Pancreatitis",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In West Africa, obstructed/strangulated external hernia rivals adhesions as the #1 cause of mechanical intestinal obstruction—ALWAYS examine all hernial orifices in every acute abdomen!",
        "content": (
            "ACUTE APPENDICITIS: Migratory periumbilical -> RIF pain (McBurney's point), anorexia, nausea, Rovsing's sign, psoas/obturator signs (Alvarado score >=7 -> appendicectomy + IV Metronidazole + Ceftriaxone). Appendix mass -> Ochsner-Sherren conservative regime (IV fluids/antibiotics) then interval appendicectomy. "
            "INTESTINAL OBSTRUCTION: Cardinal 4: Colicky abdominal pain, vomiting, distension, obstipation. SBO erect AXR: central dilated loops (>3 cm), valvulae conniventes (full-width lines), step-ladder air-fluid levels, absent rectal gas. Initial conservative ('drip and suck': NPO, IV crystalloids + K+, NG tube, Foley) for uncomplicated adhesive SBO; IMMEDIATE laparotomy if strangulation signs (continuous pain, fever, tachycardia, guarding, leukocytosis). "
            "SIGMOID VOLVULUS: Common in Africa (high-fibre diet, long mesocolon). Supine AXR: giant ahaustral 'Coffee-Bean' / inverted-U loop pointing to RUQ. If viable/no peritonitis -> rigid/flexible sigmoidoscopy + flatus tube decompression, then elective sigmoid colectomy. If gangrenous/peritonitis -> emergency laparotomy + Hartmann's procedure! "
            "HERNIAS: Indirect inguinal passes through deep ring LATERAL to inferior epigastric vessels (most common overall); Direct passes through Hasselbach's triangle MEDIAL to inferior epigastric vessels (boundaries: rectus abdominis, inguinal ligament, inferior epigastric artery). Femoral hernia lies BELOW & LATERAL to pubic tubercle (highest strangulation risk -> urgent repair!). "
            "HEPATOBILIARY & PANCREAS: Acute Cholecystitis (Murphy's sign, RUQ USG wall >4 mm/stones -> IV antibiotics + early laparoscopic cholecystectomy). Ascending Cholangitis: Charcot's Triad (Fever/rigors, Jaundice, RUQ pain) + Reynolds' Pentad (+ Shock, Altered mental status) -> IV broad-spectrum antibiotics + urgent ERCP biliary decompression! Acute Pancreatitis (Gallstones & Alcohol; Serum Lipase >3x ULN; Glasgow/Ranson criteria; Cullen's & Grey-Turner's signs -> aggressive IV Ringer's, analgesia, early enteral nutrition, NO routine prophylactic antibiotics unless infected necrosis)."
        ),
    },
    {
        "id": "ng-surg-urology-bph-trauma-torsion",
        "title": "Urology Essentials: BPH, Urethral Trauma, Prostate Cancer, Stones & Testicular Torsion",
        "source_citation": "Badoe's Surgery in the Tropics / Nigerian Association of Urological Surgeons",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Surgery",
        "subtopic": "BPH, Acute Urinary Retention, Urethral Trauma, Prostate Cancer & Testicular Torsion",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Blood at the external urethral meatus after pelvic fracture/straddle injury is an ABSOLUTE contraindication to urethral Foley catheterization—perform Suprapubic Cystostomy and Retrograde Urethrogram (RUG)!",
        "content": (
            "BENIGN PROSTATIC HYPERPLASIA (BPH) & AUR: Smooth, firm, symmetrically enlarged prostate with preserved median sulcus on DRE. Medical therapy: Alpha-1 blocker (Tamsulosin — rapid relief) + 5-alpha-reductase inhibitor (Finasteride — shrinks prostate >40 g over months). Surgery: TURP (risk of TUR syndrome = dilutional hyponatraemia from glycine irrigation). "
            "ACUTE URINARY RETENTION: Painful suprapubic dull mass -> Aseptic 16Fr Foley catheterization with 2% Lignocaine gel, confirm urine flow BEFORE inflating balloon with 10 mL STERILE WATER (NOT saline!), ALWAYS REPLACE FORESKIN after catheterization (prevents Paraphimosis!), and watch for post-obstructive diuresis. "
            "URETHRAL TRAUMA: Pelvic fracture (posterior/membranous urethra) or straddle injury (anterior/bulbar urethra) -> Triad: blood at meatus, inability to void, high-riding boggy prostate / butterfly perineal haematoma. NEVER pass a urethral catheter blindly -> Suprapubic catheter + Retrograde Urethrogram (RUG). "
            "PROSTATE CARCINOMA: #1 cancer in Nigerian men! Hard, craggy, nodular asymmetric prostate with obliterated median sulcus, elevated PSA -> TRUS-guided biopsy (Gleason score); metastatic bone pain (osteoblastic spine/pelvis lesions) -> Androgen Deprivation Therapy (Bilateral Orchiectomy or LHRH agonist + anti-androgen flare cover). "
            "TESTICULAR TORSION: Acute severe unilateral scrotal pain in adolescent/young male, high-riding horizontal testis, ABSENT cremasteric reflex, negative Prehn's sign. Golden window <6 hours -> Immediate surgical exploration + bilateral orchidopexy (do NOT delay for Doppler USG if clinically obvious!). Contrast with Epididymo-orchitis (gradual onset, dysuria, fever, positive Prehn's relief -> antibiotics)."
        ),
    },
    {
        "id": "ng-surg-orthopaedics-fractures-compartment",
        "title": "Orthopaedics & Trauma: Open Fractures, Wrist/Forearm Eponyms, Compartment Syndrome & Osteomyelitis",
        "source_citation": "Badoe's Surgery / Apley's System of Orthopaedics",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Surgery",
        "subtopic": "Open Fractures, Colles/Smith/Monteggia/Galeazzi, Compartment Syndrome & SCD Osteomyelitis",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigerian children with Sickle Cell Disease (HbSS), Salmonella spp. (alongside Staph. aureus) is the classic causative organism of Acute Osteomyelitis—always include anti-Salmonella coverage (IV Ceftriaxone/Ciprofloxacin)!",
        "content": (
            "OPEN FRACTURES (Gustilo-Anderson): Grade I (<1 cm clean), II (1–10 cm moderate), IIIA (>10 cm adequate soft-tissue coverage), IIIB (periosteal stripping requiring flap), IIIC (major arterial injury requiring repair). Management: Immediate IV antibiotics (Ceftriaxone/Cefuroxime + Metronidazole; add Gentamicin for Grade III), Tetanus prophylaxis, sterile saline-soaked gauze, splintage, urgent surgical debridement & external fixation/stabilization. "
            "COMPARTMENT SYNDROME: Surgical emergency! Earliest & most reliable sign: SEVERE PAIN OUT OF PROPORTION aggravated by passive stretching of compartment muscles (do NOT wait for absent pulses—pulselessness is a late/irreversible sign!). Remove tight POP casts/bandages immediately; compartment pressure >30 mmHg (or delta P <30 mmHg) -> IMMEDIATE Emergency Fasciotomy! "
            "FOREARM & WRIST EPONYMS: Colles' fracture = distal radius extra-articular DORSAL displacement/tilt ('dinner-fork', FOOSH in post-menopausal woman -> closed reduction + below-elbow POP). Smith's = VOLAR displacement ('garden spade'). Monteggia = proximal ULNA fracture + radial head dislocation (MUGR). Galeazzi = distal RADIUS fracture + distal radioulnar joint (DRUJ) dislocation. Scaphoid = anatomical snuffbox tenderness (risk of proximal pole AVN -> retrograde blood supply!). "
            "OSTEOMYELITIS & SEPTIC ARTHRITIS: Acute haematogenous osteomyelitis: Staph. aureus #1 overall, Salmonella spp. classic in Sickle Cell Disease (HbSS); early X-ray is normal for 10–14 days (MRI/bone scan sensitive); Brodie's abscess/sequestrum/involucrum in chronic cases. Septic arthritis (Kocher criteria: fever, non-weight-bearing, ESR >40, WBC >12 -> urgent joint aspiration & surgical washout + IV antibiotics to prevent cartilage destruction). "
            "FAT EMBOLISM SYNDROME: 24–72h post long-bone (femur) fracture -> Triad: Hypoxaemia/tachypnoea, Neurological confusion, Petechial rash (axilla/chest/conjunctiva) -> supportive O2/ICU + early fracture fixation."
        ),
    },
    {
        "id": "ng-surg-breast-endocrine-vascular",
        "title": "Breast, Thyroid, Vascular Surgery & Post-Operative Care",
        "source_citation": "Badoe's Surgery in the Tropics / Bailey & Love",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Surgery",
        "subtopic": "Breast Triple Assessment, Thyroidectomy Complications, DVT & Post-Op Fever",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigeria, breast cancer frequently presents late in younger pre-menopausal women (often Triple-Negative); ALWAYS use Triple Assessment (Clinical + Imaging + Core Needle Biopsy) and check post-thyroidectomy airway haematoma & Chvostek/Trousseau hypocalcaemia!",
        "content": (
            "BREAST LUMP TRIPLE ASSESSMENT: (1) Clinical history & examination (skin dimpling, peau d'orange, nipple retraction, axillary nodes). (2) Imaging: Ultrasound in women <35–40 years (dense breasts); Mammography in women >=40 years (spiculated mass, pleomorphic microcalcifications). (3) Tissue diagnosis: Core needle biopsy (preferred over FNAC—gives invasive status + ER/PR/HER2 receptor status). Benign: Fibroadenoma ('breast mouse', mobile, young woman). Treatment: Surgery (lumpectomy + RT or MRM + axillary staging) + systemic chemo/endocrine (Tamoxifen pre-menopausal, Aromatase inhibitor post-menopausal)/Trastuzumab if HER2+. "
            "THYROIDECTOMY COMPLICATIONS: (1) Post-op neck haematoma with stridor/airway obstruction -> OPEN WOUND AT BEDSIDE IMMEDIATELY (remove clips/sutures to decompress trachea!), then return to theatre! (2) Hypocalcaemia (inadvertent parathyroid removal/ischaemia -> circumoral tingling, carpopedal spasm, Chvostek & Trousseau signs -> 10 mL 10% IV Calcium Gluconate). (3) Recurrent Laryngeal Nerve injury (unilateral = hoarseness; bilateral = acute stridor/airway obstruction). (4) Superior Laryngeal Nerve external branch -> loss of high-pitched voice. "
            "POST-OP FEVER (5 Ws): Wind (atelectasis, Day 1–2), Water (UTI, Day 3–5), Wound (surgical site infection, Day 5–7), Walking (DVT/PE, Day 5–10), Wonder drugs/abscess (>Day 7). "
            "ACUTE LIMB ISCHAEMIA (6 Ps: Pain, Pallor, Pulselessness, Paraesthesia, Paralysis, Perishingly cold) -> IV Heparin immediately + urgent embolectomy/revascularization (<6h window)."
        ),
    },
    {
        "id": "ng-surg-ophthalmology-ent-highyield",
        "title": "Ophthalmology & ENT High-Yield (MDCN & MBBS): Red Eye, Glaucoma, Epistaxis & Deep Neck Infections",
        "source_citation": "FMOH Nigeria Eye/ENT Manual / Kanski / Dhingra ENT",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Surgery",
        "subtopic": "Acute Glaucoma, Red Eye, Cataract, Trachoma, Epistaxis, Otitis & Quinsy",
        "source_authority": "curated_note",
        "nigeria_vs_international_note": "NEVER prescribe topical steroid eye drops for an undiagnosed red eye before fluorescein staining rules out Herpes Simplex dendritic corneal ulcer (steroids cause catastrophic corneal perforation)!",
        "content": (
            "RED EYE DIFFERENTIALS: (1) Acute Angle-Closure Glaucoma: severe ocular pain + headache/vomiting, halos around lights, hazy cornea, FIXED MID-DILATED pupil, stony-hard eyeball -> Emergency! IV Acetazolamide 500 mg + topical Pilocarpine/Timolol + IV Mannitol -> Laser Peripheral Iridotomy. (2) Anterior Uveitis (Iritis): photophobia, circumcorneal ciliary flush, SMALL constricted/irregular pupil, keratic precipitates -> topical steroids + Cyclopentolate. (3) Bacterial/Viral Conjunctivitis: normal vision, normal pupil, discharge. (4) Herpes Simplex Keratitis: branching dendritic ulcer on fluorescein -> topical Acyclovir (STEROIDS STRICTLY CONTRAINDICATED!). "
            "BLINDNESS IN NIGERIA: #1 reversible cause = Cataract (painless progressive vision loss, leukocoria -> phacoemulsification/SICS + IOL). Primary Open-Angle Glaucoma = 'silent thief of sight' (cup:disc >0.6, tunnel vision -> Latanoprost/Timolol). Trachoma (Chlamydia trachomatis A–C -> SAFE strategy: Surgery, Azithromycin, Facial cleanliness, Environmental improvement). Onchocerciasis (Simulium blackfly -> Ivermectin). "
            "ENT EMERGENCIES: Epistaxis: 90% anterior from Little's area (Kiesselbach's plexus) -> sit forward, pinch soft nasal alae x 15 min, ice pack; if persistent -> topical vasoconstrictor + silver nitrate cautery or anterior nasal packing (posterior bleed -> sphenopalatine artery -> Foley/balloon pack + admit!). "
            "Peritonsillar Abscess (Quinsy): unilateral severe throat pain, trismus, 'hot-potato' voice, uvula deviated AWAY from affected side -> needle aspiration/I&D + IV Co-amoxiclav/Ceftriaxone + Metronidazole. Acute Otitis Media -> Amoxicillin; mastoiditis (postauricular swelling pushing pinna forward/down) -> IV Ceftriaxone + cortical mastoidectomy."
        ),
    },

    # =========================================================================
    # 3. OBSTETRICS & GYNAECOLOGY (+5 -> 6 total)
    # =========================================================================
    {
        "id": "ng-og-haemorrhage-aph-pph-rupture",
        "title": "Obstetric Haemorrhage: Placenta Praevia, Abruption, Primary PPH (4 Ts) & Uterine Rupture",
        "source_citation": "FMOH Nigeria Maternal Care Guidelines / SOGON / Kwawukume Obstetrics",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Obstetrics & Gynaecology",
        "subtopic": "Antepartum Haemorrhage, Primary PPH, WOMAN Trial TXA & Uterine Rupture",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "TWO fatal MDCN O&G errors: (1) NEVER perform a Digital Vaginal Examination (DVE) in APH before Ultrasound excludes Placenta Praevia! (2) NEVER give Ergometrine in PPH if the patient has Hypertension/Pre-Eclampsia!",
        "content": (
            "ANTEPARTUM HAEMORRHAGE (Bleeding >=28 weeks in Nigeria / >=24 weeks UK): "
            "(1) PLACENTA PRAEVIA: PAINLESS, bright-red recurrent warning bleeds, soft non-tender uterus, high unengaged/malpresenting fetal pole, normal FHR; risk factors = prior C-sections (screen Placenta Accreta!), multiparity. NEVER DO DIGITAL VAGINAL EXAM! Resuscitate (2x16G IV, G&XM blood), Transabdominal USG, Dexamethasone if <34–36 wks, Anti-D if Rh-, Emergency/Elective C-section. "
            "(2) ABRUPTIO PLACENTAE: PAINFUL, dark-red bleeding (or concealed!), woody-hard tense tender uterus, shock disproportionate to visible blood loss, fetal distress/IUFD, high risk of DIC & Couvelaire uterus; risk factors = hypertension/pre-eclampsia, trauma. Immediate aggressive resuscitation + blood/FFP + expedite delivery (vaginal if IUFD & stable, Emergency C-section if live fetus & distress). "
            "PRIMARY POSTPARTUM HAEMORRHAGE (>500 mL vaginal or >1000 mL C-section within 24h): Leading cause of maternal mortality in Nigeria! "
            "4 Ts: TONE (Uterine Atony — 70%!), TISSUE (retained placenta/clots), TRAUMA (cervical/vaginal tears, uterine rupture), THROMBIN (coagulopathy). "
            "PPH Drill: Shout for help, 2x16G IV lines, warmed crystalloids, G&XM 4 units blood, empty bladder (Foley), immediate bimanual uterine massage + IV Oxytocin (10 IU + 40 IU in 500 mL saline infusion) + Misoprostol 800–1000 mcg PR/SL + IV Tranexamic Acid 1 g within 3h (WOMAN Trial!). Ergometrine 0.5 mg IM/IV ONLY if normotensive (STRICTLY CONTRAINDICATED in hypertension/cardiac disease!). Refractory: Condom/Bakri intrauterine balloon tamponade -> B-Lynch brace suture -> vessel ligation -> hysterectomy. "
            "UTERINE RUPTURE: Multipara/previous C-section scar + obstructed labour/oxytocin -> sudden severe pain, cessation of contractions, easily palpable fetal parts superficially, loss of station, haematuria, maternal shock -> Immediate laparotomy (repair vs subtotal hysterectomy)."
        ),
    },
    {
        "id": "ng-og-anc-labour-pmtct-prom",
        "title": "Antenatal Care, IPTp-SP Malaria, HIV PMTCT, Preterm Labour, PPROM & Instrumental Delivery",
        "source_citation": "FMOH Nigeria ANC & PMTCT Guidelines / SOGON",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Obstetrics & Gynaecology",
        "subtopic": "ANC, IPTp-SP, PMTCT, GDM, PPROM, Breech & Ventouse/Forceps",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "IPTp-SP (Sulfadoxine-Pyrimethamine) for malaria prevention starts ONLY in the 2nd trimester (from 13–16 weeks, monthly until delivery, >=3 doses)—NEVER in the 1st trimester (folate antagonism) and NEVER concurrently with Cotrimoxazole in HIV+ mothers!",
        "content": (
            "ANTENATAL CARE (Nigeria WHO 8-Contact Model): Booking labs: PCV/Hb, Blood group & Rh, Genotype, HIV, HBsAg, VDRL (Syphilis), Urinalysis. Supplements: Folic acid 5 mg/400 µg (prevents NTDs), Ferrous sulphate, Tetanus-Diphtheria (Td) toxoid, ITN. "
            "IPTp-SP: Monthly Sulfadoxine-Pyrimethamine starting at 13–16 weeks (2nd trimester) until delivery (avoid in 1st trimester and avoid if on Cotrimoxazole!). "
            "HIV PMTCT IN NIGERIA: Lifelong maternal ART (TDF + 3TC + DTG) for ALL HIV+ pregnant women regardless of CD4. Vaginal delivery is safe if viral load <1,000 copies/mL; Elective C-section at 38 weeks if VL >=1,000. Infant prophylaxis: Nevirapine (+/- Zidovudine if high-risk) + exclusive breastfeeding for 6 months while mother maintains viral suppression! "
            "PPROM (<37 weeks ruptured membranes): Diagnose via sterile speculum pooling (avoid digital VE to prevent chorioamnionitis!). Management: Oral Erythromycin 250 mg q6h x 10 days (ORACLE trial — AVOID Co-amoxiclav due to neonatal NEC risk!), Antenatal Corticosteroids (Dexamethasone 6 mg IM q12h x 4 doses for fetal lung maturity), MgSO4 neuroprotection if <32 wks, deliver immediately if chorioamnionitis (fever, foul liquor, fetal tachycardia). "
            "INSTRUMENTAL VAGINAL DELIVERY: Prerequisites: Full dilatation (10 cm), ruptured membranes, engaged vertex (0/5 palpable, station >=+2), empty bladder, no CPD. Ventouse (Vacuum): Contraindicated <34 weeks & in Face/Breech presentation; risk of subgaleal haemorrhage & cephalhaematoma. Forceps (Wrigley's/Simpson's): higher maternal perineal tear risk, safe <34 wks."
        ),
    },
    {
        "id": "ng-og-early-pregnancy-ectopic-molar",
        "title": "Early Pregnancy Emergencies: Miscarriage, Ruptured Ectopic Pregnancy & Hydatidiform Mole",
        "source_citation": "Kwawukume Comprehensive Gynaecology in the Tropics / RCOG",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Obstetrics & Gynaecology",
        "subtopic": "Miscarriage, Ectopic Pregnancy, Complete/Partial Mole & Choriocarcinoma",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Any woman of reproductive age in Nigeria presenting with amenorrhoea, lower abdominal pain, shoulder-tip pain, and collapse is a RUPTURED ECTOPIC PREGNANCY until proven otherwise—do a bedside urine pregnancy test immediately!",
        "content": (
            "MISCARRIAGE CLASSIFICATION (<28 wks Nigeria): Threatened (bleeding, CLOSED os, live fetus -> reassure); Inevitable (bleeding, OPEN os, products inside); Incomplete (partial passage, OPEN os -> MVA/Misoprostol); Complete (empty uterus, CLOSED os); Missed (non-viable fetus retained, CLOSED os); Septic (fever, foul discharge, tender uterus -> IV Ceftriaxone + Metronidazole + Gentamicin + urgent evacuation!). Give Anti-D to Rh-negative mothers! "
            "ECTOPIC PREGNANCY (95% Tubal — Ampulla most common; Isthmus ruptures earliest!): Risk factors: PID (Chlamydia/Gonorrhoea), prior ectopic, tubal surgery, IUCD. Presentation: 6–8 wks amenorrhoea, unilateral iliac fossa pain, dark vaginal spotting, cervical excitation tenderness, syncope/shoulder-tip pain (Kehr's sign from haemoperitoneum). "
            "Ruptured/Unstable -> Immediate resuscitation + Emergency Laparotomy & Salpingectomy (do NOT delay for ultrasound!). Unruptured stable (<3.5 cm, β-hCG <3,000–5,000, no fetal heartbeat) -> IM Methotrexate 50 mg/m²! "
            "GESTATIONAL TROPHOBLASTIC DISEASE (GTD): Complete Hydatidiform Mole (46,XX diploid paternal; NO fetus; 'Snowstorm' / bunch-of-grapes USG; uterus larger than dates, severe hyperemesis, pre-eclampsia <20 wks, bilateral theca-lutein cysts, β-hCG >100,000). Partial Mole (69,XXY triploid; abnormal fetus present). "
            "Treatment: Baseline CXR + Suction Evacuation & Curettage (Oxytocin ONLY AFTER evacuation begins; do NOT remove theca-lutein cysts!). Mandatory Follow-up: Serial serum β-hCG weekly until normal then monthly x 6–12m + strict contraception. Plateauing/rising β-hCG = Gestational Trophoblastic Neoplasia / Choriocarcinoma (low-risk -> Methotrexate; high-risk -> EMA-CO)."
        ),
    },
    {
        "id": "ng-og-gynaecology-fibroids-cervix-vvf",
        "title": "Gynaecology & Oncology: Fibroids, Cervical Cancer Screening, PID, Ovarian Cysts & VVF",
        "source_citation": "Kwawukume Gynaecology / FMOH Nigeria Cervical Cancer & VVF Guidelines",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Obstetrics & Gynaecology",
        "subtopic": "Uterine Fibroids, Cervical Cancer, PID, Ovarian Tumours & Vesicovaginal Fistula",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigeria, prolonged obstructed labour causes >90% of Vesicovaginal Fistulae (VVF); diagnose using Sims' speculum + 3-swab methylene blue dye test (NEVER Cusco's, which hides anterior/posterior vaginal walls!), and prevent early obstetric fistula with immediate continuous Foley catheter drainage for 14 days!",
        "content": (
            "UTERINE FIBROIDS (Leiomyomas): Extremely prevalent in Nigerian women; oestrogen-dependent benign smooth muscle tumours (Submucosal = heaviest menorrhagia/infertility; Intramural; Subserosal). Red degeneration in pregnancy (acute focal pain, fever -> conservative analgesia, NO myomectomy!). Management: Tranexamic acid/GnRH agonists; Myomectomy (fertility-preserving) vs Hysterectomy (completed family). "
            "CERVICAL CANCER: Caused by high-risk HPV 16 & 18 (E6 inhibits p53, E7 inhibits Rb). Screening in Nigeria: Visual Inspection with Acetic Acid (VIA -> acetowhite lesion -> cryotherapy/thermal ablation 'see-and-treat'), Pap smear, HPV DNA testing, plus HPV vaccine (Gardasil) for girls 9–14y. Presentation: post-coital bleeding, foul watery discharge. Staging: Early (<=IB2) -> Radical Wertheim Hysterectomy; Locally advanced (>=IIB) -> Concurrent Cisplatin Chemoradiation! "
            "PELVIC INFLAMMATORY DISEASE (PID): Chlamydia trachomatis & Neisseria gonorrhoeae -> lower abdominal pain, cervical motion tenderness, adnexal tenderness, mucopurulent discharge. CDC/FMOH outpatient regimen: IM Ceftriaxone 500 mg stat + Oral Doxycycline 100 mg BD x 14d + Oral Metronidazole 400 mg BD x 14d + partner treatment! Complications: Tubo-ovarian abscess, Fitz-Hugh-Curtis perihepatitis, tubal infertility, ectopic pregnancy. "
            "VESICOVAGINAL FISTULA (VVF): Continuous painless involuntary urinary leakage per vaginam starting 5–10 days after prolonged obstructed labour. Examine with Sims' speculum + Methylene Blue 3-swab test (blue stain on middle/upper swab = VVF; wet clear unstained upper swab = Ureterovaginal fistula!). Repair after 3 months tissue healing (or immediate catheter x 14 days for fresh tiny fistulae) -> future deliveries MUST be Elective Caesarean Section!"
        ),
    },
    {
        "id": "ng-og-contraception-infertility",
        "title": "Family Planning (WHO MEC & GATHER) & Infertility Workup",
        "source_citation": "FMOH Nigeria Family Planning Blueprint / WHO Medical Eligibility Criteria",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Obstetrics & Gynaecology",
        "subtopic": "WHO MEC Contraception, Postpartum LARC, Emergency Contraception & Infertility",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "WHO MEC Category 4 (Absolute Contraindications to Combined Oral Contraceptive Pills): Breastfeeding <6 weeks postpartum, Migraine with Aura, History of DVT/PE/Stroke, BP >=160/100 mmHg, Age >=35 smoking >=15 cig/day, Active Breast Cancer!",
        "content": (
            "GATHER COUNSELING: Greet, Ask, Tell, Help, Explain, Return. "
            "POSTPARTUM CONTRACEPTION: Lactational Amenorrhoea Method (LAM — 98% effective ONLY if ALL 3 met: Exclusive breastfeeding day/night, Amenorrhoeic, Baby <6 months). Safe breastfeeding options: Subdermal Progestogen Implants (Implanon 3y / Jadelle 5y), Copper IUCD (10y; also the MOST effective Emergency Contraceptive within 5 days!), Progestogen-Only Pill (POP), Injectable DMPA (3-monthly). AVOID oestrogen-containing COCPs in early breastfeeding (<6 wks–6m: suppresses milk + VTE risk). "
            "EMERGENCY CONTRACEPTION: Copper IUCD (within 120h — most effective >99%), Ulipristal acetate (within 120h), Levonorgestrel 1.5 mg single dose (within 72h). "
            "INFERTILITY (12 months unprotected intercourse without conception): Male factor ~35%, Tubal/Peritoneal ~35% (PID/unsafe abortion in Nigeria!), Ovulatory ~20% (PCOS — Rotterdam criteria: >=2 of oligo-ovulation, hyperandrogenism, polycystic ovaries -> lifestyle + Letrozole/Clomiphene), Unexplained ~10%. "
            "Essential Baseline Workup: (1) Seminal Fluid Analysis (WHO: volume >=1.5 mL, concentration >=15 million/mL, progressive motility >=32%, normal morphology >=4%) — ALWAYS test male partner FIRST! (2) Mid-luteal Day-21 Serum Progesterone (>30 nmol/L confirms ovulation). (3) Tubal patency: Hysterosalpingogram (HSG) or Laparoscopy & Dye test (gold standard)."
        ),
    },

    # =========================================================================
    # 4. PAEDIATRICS & CHILD HEALTH (+5 -> 6 total)
    # =========================================================================
    {
        "id": "ng-paeds-neonatology-resus-jaundice-sepsis",
        "title": "Neonatology Mastery: HBB Resuscitation, Neonatal Jaundice, Sepsis, Tetanus & RDS",
        "source_citation": "FMOH Nigeria Newborn Care Guidelines / Azubuike & Nkanginieme Paediatrics",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Paediatrics",
        "subtopic": "Neonatal Resuscitation, Hyperbilirubinaemia, Sepsis, Neonatal Tetanus & RDS",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "In Nigeria, G6PD deficiency (triggered by mentholatum/camphor/naphthalene balls!) + ABO/Rh incompatibility + sepsis are major causes of Acute Bilirubin Encephalopathy (Kernicterus)—ALWAYS ask about camphor/mentholatum exposure and start Phototherapy / Exchange Blood Transfusion urgently!",
        "content": (
            "NEONATAL RESUSCITATION (Golden Minute — HBB/NRP): 0–30s: Warmth, Dry thoroughly & remove wet cloth, Stimulate gently, Neutral sniffing position (suction ONLY if obstructed). At 30s if apnoeic or HR <100: Start Bag-Valve-Mask (BVM) ventilation within 60s using ROOM AIR (21% O2) for term newborns at 40–60 breaths/min checking chest rise. After 30s effective BVM if HR <60: 2-thumb encircling chest compressions at 3:1 ratio (90:30/min) + 100% O2. If still HR <60: Umbilical vein Adrenaline 0.1–0.3 mL/kg of 1:10,000! "
            "NEONATAL JAUNDICE: Pathological if appearing <24 hours of life, rising >5 mg/dL/day, persisting >14 days (term) / >21 days (preterm), or conjugated bilirubin >20% (biliary atresia -> Kasai <60 days!). Nigerian causes: G6PD deficiency (camphor/menthol/sulphonamides), ABO/Rh haemolysis, sepsis. Signs of Acute Bilirubin Encephalopathy (Kernicterus): lethargy, high-pitched cry, opisthotonus, sunsetting eyes, seizures. Treat with intensive Blue-Light Phototherapy (420–470 nm) or Double-Volume Exchange Blood Transfusion (2 × 85 mL/kg = 170 mL/kg) if above EBT threshold or any encephalopathy signs! "
            "NEONATAL SEPSIS: Early-onset (<72h: GBS, E. coli, Listeria) vs Late-onset (>72h: Staph. aureus, Klebsiella, Pseudomonas). Subtle signs: poor feeding, hypothermia/fever, apnoea, jaundice, bulging fontanelle. Empirical IV Ampicillin + Gentamicin (or Cefotaxime if meningitis). "
            "NEONATAL TETANUS: Unimmunized mother + unsterile umbilical cord cutting (day 3–14: trismus/lockjaw, inability to suck, risus sardonicus, spasms). Manage in quiet dark room: Human Tetanus Immunoglobulin (HTIG) or ATS, IV Metronidazole (preferred over Penicillin), IV Diazepam/MgSO4 for spasms, cord care, NG feeding. Prevent with maternal Td vaccination & clean cord care (Chlorhexidine 7.1% gel!). "
            "RESPIRATORY DISTRESS SYNDROME (Premature <34 wks): Surfactant deficiency -> ground-glass CXR + air bronchograms -> CPAP + exogenous surfactant + antenatal maternal Dexamethasone."
        ),
    },
    {
        "id": "ng-paeds-imci-diarrhoea-pneumonia-measles",
        "title": "WHO/FMOH IMCI: Acute Diarrhoea (Plans A/B/C), Pneumonia, Measles & Upper Airway Emergencies",
        "source_citation": "WHO / FMOH Nigeria IMCI Chart Booklet",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Paediatrics",
        "subtopic": "IMCI Dehydration, Zinc, Childhood Pneumonia, Measles Vitamin A, Croup & Epiglottitis",
        "source_authority": "who_imci",
        "nigeria_vs_international_note": "WHO IMCI Fast Breathing Cutoffs (Memorize for EVERY exam!): <2 months >=60/min; 2–12 months >=50/min; 1–5 years >=40/min! And ALWAYS give 2 high-dose oral Vitamin A capsules (Days 1 & 2) to EVERY child with Measles to prevent keratomalacia blindness!",
        "content": (
            "ACUTE DIARRHOEA & DEHYDRATION (WHO/FMOH IMCI): "
            "- Plan A (No Dehydration): Extra fluids + Low-osmolarity ORS after each loose stool + Zinc + continue breastfeeding. "
            "- Plan B (Some Dehydration — >=2 of restless/irritable, sunken eyes, drinks eagerly, skin pinch goes back slowly): Oral Low-Osmolarity ORS 75 mL/kg over 4 hours + Zinc. "
            "- Plan C (Severe Dehydration — >=2 of lethargic/unconscious, sunken eyes, unable to drink, skin pinch goes back VERY slowly >2s): IV Ringer's Lactate 100 mL/kg (<12m: 30 mL/kg in 1h then 70 mL/kg in 5h; >=12m: 30 mL/kg in 30 min then 70 mL/kg in 2.5h)! (CAUTION: In SAM children, use oral ReSoMal instead of IV boluses unless in true shock!). "
            "ZINC SUPPLEMENTATION: 10 mg/day (<6 months) or 20 mg/day (>=6 months) for 10–14 days. NEVER give Loperamide or routine antibiotics for watery non-bloody diarrhoea! Bloody diarrhoea (Shigella dysentery) -> Oral Ciprofloxacin. "
            "CHILDHOOD PNEUMONIA (IMCI): Fast breathing (<2m >=60, 2–12m >=50, 1–5y >=40) or lower chest wall indrawing -> Oral Amoxicillin (high-dose 40 mg/kg BD x 5d). Severe Pneumonia (any general danger sign: unable to drink, convulsions, lethargic, stridor at rest, SpO2 <90%) -> O2 + IV Ampicillin (or Benzylpenicillin) + IV Gentamicin (2nd-line IV Ceftriaxone). "
            "MEASLES: 3 Cs (Cough, Coryza, Conjunctivitis) + Koplik spots (buccal mucosa opposite 2nd molars) + maculopapular rash spreading cephalocaudally from hairline. Complications: pneumonia (#1 killer), diarrhoea, SSPE, Vitamin A keratomalacia blindness -> Give High-Dose Oral Vitamin A (<6m 50,000 IU; 6–11m 100,000 IU; >=12m 200,000 IU) on Day 1 & Day 2 (+ Day 14 if eye signs)! "
            "CROUP (Parainfluenza; barking cough, steeple sign CXR -> Oral Dexamethasone 0.15 mg/kg + nebulised Adrenaline) vs EPIGLOTTITIS (Hib; toxic, drooling, tripod posture, thumbprint sign -> NEVER examine throat with tongue depressor! Call anaesthetist to secure airway + IV Ceftriaxone)."
        ),
    },
    {
        "id": "ng-paeds-npi-immunization-infections",
        "title": "Nigerian NPI Immunization Schedule, Paediatric Malaria, TB & Meningitis",
        "source_citation": "NPHCDA / FMOH Nigeria Immunization & Paediatrics Guidelines",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Paediatrics",
        "subtopic": "Nigerian NPI Vaccine Schedule, Severe Malaria <20kg, Paediatric TB & Meningitis",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "Full Nigerian NPI Schedule is tested in EVERY MDCN & Final MB diet: Birth (BCG, OPV0, HepB0 within 24h), 6 wks (Penta1, OPV1, PCV1, Rota1, IPV1), 10 wks (Penta2, OPV2, PCV2, Rota2), 14 wks (Penta3, OPV3, PCV3, Rota3, IPV2), 6 mos (Vit A), 9 mos (Measles1, Yellow Fever, MenA), 15 mos (Measles2)!",
        "content": (
            "NIGERIAN NATIONAL PROGRAMME ON IMMUNIZATION (NPI) SCHEDULE: "
            "- At Birth: BCG (intradermal left upper arm), OPV0 (oral), HepB0 (IM anterolateral thigh within 24h). "
            "- 6 Weeks: Pentavalent 1 (DPT-HepB-Hib), OPV1, PCV1 (Pneumococcal), Rotavirus 1, IPV1. "
            "- 10 Weeks: Pentavalent 2, OPV2, PCV2, Rotavirus 2. "
            "- 14 Weeks: Pentavalent 3, OPV3, PCV3, Rotavirus 3, IPV2. "
            "- 6 Months: Vitamin A (100,000 IU), then 200,000 IU every 6 months until 59 months. "
            "- 9 Months: Measles 1 (SC), Yellow Fever (SC), Meningitis A conjugate vaccine. "
            "- 15 Months: Measles 2. (Girls 9–14 years: HPV vaccine). "
            "COLD CHAIN: Store vaccines at +2°C to +8°C (NEVER freeze Pentavalent/PCV/IPV/HepB — Shake Test checks freeze damage; OPV/Measles are heat-sensitive -> check Vaccine Vial Monitor [VVM] inner square vs outer circle!). "
            "PAEDIATRIC SEVERE MALARIA (<20 kg): IV Artesunate 3.0 mg/kg (NOT 2.4 mg/kg!) at 0, 12, 24h then daily until oral ACT tolerated. ALWAYS check blood glucose (<2.2 mmol/L -> 2–5 mL/kg 10% Dextrose IV), PCV (transfuse packed cells 10–15 mL/kg or whole blood 20 mL/kg if Hb <5 g/dL or PCV <15% with heart failure/respiratory distress), and IV Diazepam/Paraldehyde for seizures. "
            "PAEDIATRIC TB: Contact history + chronic cough + weight loss/failure to thrive; Mantoux TST >=10 mm (>=5 mm in HIV/SAM); GeneXpert on gastric aspirate/stool; 2RHZ(E)/4RH + INH preventive therapy (IPT) for asymptomatic under-5 contacts!"
        ),
    },
    {
        "id": "ng-paeds-nephro-cardio-rickets-dev",
        "title": "Paediatric Nephrology, Congenital Heart Disease, Nigerian Rickets & Developmental Milestones",
        "source_citation": "Azubuike & Nkanginieme Paediatrics & Child Health in a Tropical Region",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp"],
        "subject": "Paediatrics",
        "subtopic": "Nephrotic vs APSGN, TOF/VSD/PDA, Nutritional Rickets & Milestones",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigerian children, Nutritional Rickets is driven largely by low dietary CALCIUM intake (not just Vitamin D!)—always treat with BOTH Oral Calcium (500–1000 mg/day) AND Vitamin D!",
        "content": (
            "PAEDIATRIC NEPHROTIC SYNDROME vs APSGN: "
            "- Minimal Change Nephrotic Syndrome (ages 2–6y): Periorbital oedema progressing to anasarca, heavy proteinuria (3+/4+), hypoalbuminaemia, hyperlipidaemia, NORMAL BP & NORMAL C3 -> Oral Prednisolone 60 mg/m²/day x 4–6 wks then taper! Watch for Spontaneous Bacterial Peritonitis (Strep. pneumoniae!). "
            "- Acute Post-Streptococcal Glomerulonephritis (APSGN): 1–3 wks post-pharyngitis/impetigo -> Coca-Cola smoky haematuria, HYPERTENSION, periorbital oedema, oliguria, LOW C3, raised ASO -> Salt/fluid restriction, Frusemide, antihypertensives (NOT steroids!). "
            "CONGENITAL HEART DISEASE: Acyanotic (Left-to-Right): VSD (most common overall — pansystolic murmur LLSE), ASD (fixed split S2), PDA (continuous machinery murmur below left clavicle; Indomethacin closes, PGE1 keeps open). Cyanotic (Right-to-Left): Tetralogy of Fallot (PROVe: Pulmonary stenosis, RVH, Overriding aorta, VSD; 'Boot-shaped' heart CXR; hypercyanotic 'Tet spells' -> knee-chest/squatting position, O2, IV Morphine, IV fluids, Propranolol!). Transposition of Great Arteries (TGA — 'Egg-on-a-string', cyanotic at birth -> PGE1 infusion + balloon atrial septostomy). "
            "NUTRITIONAL RICKETS (Nigeria): Bowed legs (genu varum), widened wrists, rachitic rosary, frontal bossing, craniotabes; High ALP, normal/low Ca2+, low PO4. Wrist X-ray: metaphyseal CUPPING, FRAYING, SPLAYING & widened growth plate. Treat with BOTH Oral Calcium + Vitamin D! "
            "MILESTONES: Social smile 6 wks; head control 3–4m; sits unsupported 6–7m; walks alone 12–14m; pincer grasp 9–10m; first words 12m; 2-word phrases 24m. Febrile seizures (6m–5y): Simple (<15 min, generalized, once in 24h -> reassure, treat fever cause, NO maintenance anticonvulsants!)."
        ),
    },
    {
        "id": "ng-paeds-surgery-emergencies",
        "title": "Paediatric Surgery Classics: Intussusception, Pyloric Stenosis, Hirschsprung & Abdominal Wall Defects",
        "source_citation": "Badoe's Surgery / Azubuike Paediatrics",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacs"],
        "subject": "Paediatrics",
        "subtopic": "Intussusception, Pyloric Stenosis, Hirschsprung's, Omphalocele & Gastroschisis",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigerian infants with Intussusception presenting late (>24–48h) with peritonitis or shock, pneumatic/hydrostatic enema reduction is CONTRAINDICATED—resuscitate and proceed directly to laparotomy!",
        "content": (
            "INTUSSUSCEPTION (Ages 5–12 months; ileocolic most common): Paroxysmal severe screaming drawing legs up, vomiting, sausage-shaped RUQ mass, empty RIF (Sign of Dance), late 'red-currant jelly' mucoid bloody stool. USG: 'Target / Doughnut' sign. Early stable (<24h, no peritonitis) -> pneumatic/hydrostatic enema reduction. Late/peritonitis/shock -> Resuscitate + Emergency Laparotomy (manual reduction vs resection). "
            "INFANTILE HYPERTROPHIC PYLORIC STENOSIS (Ages 3–6 weeks, first-born male): Progressive non-bilious projectile vomiting right after feeds ('hungry vomiter'), visible gastric peristalsis, olive-shaped RUQ mass. Classic labs: HYPOCHLORAEMIC, HYPOKALAEMIC METABOLIC ALKALOSIS! CRITICAL RULE: Resuscitate & correct fluids/K+/Cl- FIRST (it is a medical emergency, NOT an immediate surgical rush!) -> Ramstedt's Pyloromyotomy. "
            "HIRSCHSPRUNG'S DISEASE: Congenital aganglionosis (absence of Meissner's & Auerbach's plexuses) -> failure to pass meconium within 48h of birth, chronic constipation, explosive gush of stool/gas on DRE ('squirt sign'). Gold-standard diagnosis: Rectal suction biopsy -> Pull-through surgery. "
            "OMPHALOCELE (central midline umbilical defect covered by peritoneal sac; associated with trisomies/cardiac anomalies) vs GASTROSCHISIS (defect RIGHT of umbilicus, NO covering sac, bowel exposed directly -> wrap in sterile warm saline/cling film + IV fluids + urgent surgical closure!)."
        ),
    },

    # =========================================================================
    # 5. COMMUNITY HEALTH, EPIDEMIOLOGY & BIOSTATISTICS (+2 -> 4 total)
    # =========================================================================
    {
        "id": "ng-comm-epidemiology-biostats",
        "title": "Epidemiology & Biostatistics Mastery: Study Designs, 2x2 Screening Tables, Bias & Vital Rates",
        "source_citation": "Lucas & Gilles Short Textbook of Public Health Medicine for the Tropics / Park's PSM",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_final", "primary_wacp", "primary_npmcn"],
        "subject": "Community Health",
        "subtopic": "2x2 Diagnostic Formulas, Study Designs, Bias, P-Value & Maternal/Infant Mortality",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Sensitivity & Specificity are INTRINSIC properties of a test (unaffected by disease prevalence), whereas PPV INCREASES and NPV DECREASES as disease prevalence rises! Memorize Maternal Mortality Ratio denominator = per 100,000 LIVE BIRTHS!",
        "content": (
            "2x2 DIAGNOSTIC & SCREENING TABLE (TP=a, FP=b, FN=c, TN=d): "
            "- Sensitivity = TP / (TP + FN) -> High sensitivity RULES OUT disease when negative ('SnNout' — best for screening!). "
            "- Specificity = TN / (TN + FP) -> High specificity RULES IN disease when positive ('SpPin' — best for confirmation!). "
            "- PPV = TP / (TP + FP) (rises with higher prevalence); NPV = TN / (TN + FN) (falls with higher prevalence). "
            "- Likelihood Ratio (+): Sens / (1 - Spec). "
            "STUDY DESIGNS & MEASURES OF ASSOCIATION: "
            "- Case-Control (retrospective; rare diseases; recall bias) -> Odds Ratio (OR = ad/bc). "
            "- Cohort (prospective/retrospective; measures INCIDENCE!) -> Relative Risk (RR = Incidence_exposed / Incidence_unexposed) & Attributable Risk (AR = Ie - Iu). "
            "- Cross-Sectional (snapshot) -> Measures PREVALENCE (Prevalence = Incidence × Duration). "
            "- Randomized Controlled Trial (RCT) -> Gold standard for causality (minimizes confounding via randomization); ARR = Control event rate - Experimental event rate; Number Needed to Treat (NNT = 1 / ARR). "
            "BIOSTATISTICS: Type I error (alpha, usually 0.05) = false positive (rejecting true null); Type II error (beta) = false negative; Power = 1 - beta (increases with larger sample size!). 95% CI for RR/OR crossing 1.0 = NOT statistically significant! Parametric tests (t-test, ANOVA) for normal data; Non-parametric (Mann-Whitney, Wilcoxon, Chi-square for categorical). "
            "VITAL STATISTICS: Maternal Mortality Ratio (MMR) = maternal deaths per 100,000 LIVE BIRTHS. Infant Mortality Rate (IMR) = deaths <1 year per 1,000 live births. Neonatal Mortality Rate (NMR) = deaths <28 days per 1,000 live births. Levels of Prevention: Primordial -> Primary (vaccination, ITN) -> Secondary (early screening/treatment: Pap/VIA, RDT) -> Tertiary (rehabilitation)."
        ),
    },
    {
        "id": "ng-comm-ncdc-idsr-outbreaks-water",
        "title": "NCDC IDSR Disease Surveillance, Outbreak Investigation, Cholera, Cold Chain & Occupational Health",
        "source_citation": "NCDC Nigeria IDSR Technical Guidelines / Lucas & Gilles",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Community Health",
        "subtopic": "NCDC Notifiable Diseases, Outbreak 10 Steps, Cholera, Water/Sanitation & Occupational Health",
        "source_authority": "ncdc",
        "nigeria_vs_international_note": "Under Nigeria's NCDC IDSR framework, IMMEDIATE notification (within 24h to the LGA DSNO) is mandatory for Lassa fever, Cholera, Epidemic CSM, Yellow Fever, Ebola/Marburg, Mpox, Measles, AFP (Polio), and Maternal Death!",
        "content": (
            "NCDC IDSR IMMEDIATE NOTIFIABLE DISEASES: Lassa fever, Cholera, Cerebrospinal Meningitis, Yellow Fever, Viral Haemorrhagic Fevers (Ebola/Marburg), Mpox, Acute Flaccid Paralysis (Polio), Measles, Neonatal Tetanus, Guinea Worm, Anthrax, Diphtheria, Avian Influenza, Maternal/Perinatal Deaths. Flow: Health Facility -> LGA DSNO -> State Epidemiologist -> NCDC National. "
            "10 STEPS OF OUTBREAK INVESTIGATION: (1) Prepare for fieldwork, (2) Verify diagnosis & confirm outbreak (compare vs baseline/epidemic threshold), (3) Define & identify cases (suspected/probable/confirmed + line listing), (4) Descriptive epidemiology (Time [epi-curve: point-source vs propagated], Place [spot map], Person), (5) Develop hypotheses, (6) Test hypotheses (case-control/cohort), (7) Refine & environmental/lab studies, (8) Implement control & prevention measures (immediately!), (9) Communicate findings, (10) Maintain surveillance. "
            "CHOLERA (Vibrio cholerae O1/O139): Profuse painless 'rice-water' stools -> rapid fatal hypovolaemic shock. Cornerstone: Aggressive Rehydration (IV Ringer's Lactate + ORS) + single-dose Oral Doxycycline 300 mg (adults) or Azithromycin (children/pregnancy) + Zinc + safe water/chlorination + Oral Cholera Vaccine (OCV). "
            "WATER & SANITATION: Rapid Sand Filtration vs Slow Sand Filtration (vital schmutzdecke biological layer); Chlorination (free residual chlorine >=0.5 mg/L after 30 min contact time — Horrock's apparatus!). "
            "OCCUPATIONAL HEALTH: Silicosis (eggshell hilar calcification, ↑TB risk), Asbestosis (pleural plaques, mesothelioma/bronchogenic Ca), Byssinosis (cotton dust — 'Monday morning chest tightness'), Lead poisoning (basophilic stippling, wrist drop, Burton's gingival line -> EDTA/Succimer)."
        ),
    },

    # =========================================================================
    # 6. PSYCHIATRY & BEHAVIOURAL MEDICINE (+2 -> 2 total)
    # =========================================================================
    {
        "id": "ng-psych-mood-suicide-anxiety",
        "title": "Psychiatry: Depression, Bipolar Disorder, Suicide Risk Assessment & Anxiety Disorders",
        "source_citation": "DSM-5 / ICD-11 / Nigerian Psychiatric Association Clinical Manual",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Internal Medicine",
        "subtopic": "Major Depression, Bipolar/Lithium, Suicide Risk & Anxiety",
        "source_authority": "curated_note",
        "nigeria_vs_international_note": "NEVER omit a direct, empathetic Suicide Risk Assessment in any depressed or hopeless patient during MDCN/MBBS OSCE—asking directly does NOT plant the idea and is a mandatory safety gate!",
        "content": (
            "MAJOR DEPRESSIVE DISORDER (>=2 weeks): >=5 SIGECAPS symptoms including depressed mood OR anhedonia (Sleep [early morning waking], Interest loss, Guilt/worthlessness, Energy loss, Concentration poor, Appetite/weight change, Psychomotor change, Suicidal ideation). Rule out Bipolar (past mania!), Hypothyroidism, Anaemia, Substances. "
            "Treatment: Mild -> CBT/psychotherapy; Moderate-Severe -> SSRI (Sertraline/Fluoxetine — takes 2–4 weeks for effect; continue >=6 months after recovery; watch Serotonin Syndrome if combined with MAOIs/Tramadol!) + CBT. Severe psychotic depression or life-threatening refusal to eat/suicidality -> ECT! "
            "SUICIDE RISK FACTORS (SAD PERSONS): Male sex, Age extremes, Depression, Previous attempt (strongest predictor!), Ethanol/substance abuse, Rational thinking loss (psychosis), Social support lacking, Organized plan, No spouse, Sickness (chronic pain/HIV). High risk -> urgent psychiatric admission & constant observation! "
            "BIPOLAR AFFECTIVE DISORDER: Bipolar I = >=1 full Manic episode (>=7 days or hospitalization/psychosis — DIGFAST: Distractibility, Indiscretion, Grandiosity, Flight of ideas, Activity increase, Sleep decreased need, Talkativeness). Bipolar II = Hypomania (>=4 days, no psychosis/hospitalization) + Major Depression. Acute Mania -> Antipsychotic (Olanzapine/Haloperidol/Risperidone) + Mood Stabilizer (Lithium or Sodium Valproate — AVOID Valproate in women of childbearing age due to neural tube defects!). Lithium toxicity (>1.5 mmol/L): coarse tremor, ataxia, dysarthria, nephrogenic diabetes insipidus, hypothyroidism (precipitated by NSAIDs, Thiazides, ACEi, dehydration!). "
            "ANXIETY DISORDERS: GAD (>=6m excessive worry -> CBT + SSRI), Panic Disorder (abrupt intense fear peaking in 10 min), PTSD (>1m post-trauma: re-experiencing, avoidance, hyperarousal -> trauma-focused CBT + SSRI), OCD (obsessions + compulsions -> ERP CBT + high-dose SSRI)."
        ),
    },
    {
        "id": "ng-psych-psychosis-substance-delirium",
        "title": "Psychiatry: Schizophrenia, Antipsychotics/NMS, Substance Use (Wernicke's) & Delirium vs Dementia",
        "source_citation": "DSM-5 / ICD-11 / FMOH Mental Health Guidelines",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_medical", "mbbs_final"],
        "subject": "Internal Medicine",
        "subtopic": "Schizophrenia, NMS vs EPS, Alcohol Withdrawal/Wernicke's & Delirium",
        "source_authority": "curated_note",
        "nigeria_vs_international_note": "In any malnourished or chronic alcohol-use patient presenting with confusion or hypoglycaemia, ALWAYS administer IV Thiamine (Vitamin B1) BEFORE IV Dextrose to prevent precipitating acute Wernicke's Encephalopathy!",
        "content": (
            "SCHIZOPHRENIA (>=6 months total, >=1 month active symptoms): Positive (delusions, 3rd-person auditory hallucinations/running commentary, thought insertion/withdrawal/broadcasting, disorganized speech/behaviour) & Negative (affective flattening, alogia, avolition, anhedonia). "
            "Management: Atypical antipsychotics first-line (Risperidone, Olanzapine — monitor metabolic syndrome: weight, glucose, lipids!) or Typical (Haloperidol, Chlorpromazine). Treatment-resistant (failed 2 antipsychotics) -> Clozapine (MANDATORY regular FBC/ANC monitoring for agranulocytosis!). "
            "ANTIPSYCHOTIC EMERGENCIES: Acute Dystonia (oculogyric crisis, torticollis) -> IV/IM Benzhexol/Benztropine or Diphenhydramine. Neuroleptic Malignant Syndrome (NMS): Fever, LEAD-PIPE RIGIDITY, autonomic instability, elevated CK (>1000) -> STOP antipsychotic immediately, supportive cooling/IV fluids, Dantrolene or Bromocriptine! (Contrast with Serotonin Syndrome: hyperreflexia & clonus!). "
            "SUBSTANCE USE IN NIGERIA: Alcohol Withdrawal (6–72h: tremor, tachycardia, seizures -> Delirium Tremens at 48–72h) -> Benzodiazepines (Diazepam/Chlordiazepoxide) + IV Thiamine! Wernicke's Encephalopathy Triad: Ophthalmoplegia, Ataxia, Confusion -> High-dose IV Thiamine BEFORE Glucose (untreated progresses to irreversible Korsakoff's psychosis: confabulation + anterograde amnesia). Opioid/Tramadol Overdose (pinpoint pupils, respiratory depression, coma) -> IV/IM Naloxone! "
            "DELIRIUM (acute onset, fluctuating course, impaired attention/clouded consciousness -> search for infection, hypoxia, hypoglycaemia, drugs/PINCH ME!) vs DEMENTIA (insidious chronic progressive decline, clear consciousness; Alzheimer's #1, Vascular #2)."
        ),
    },

    # =========================================================================
    # 7. ANATOMY & EMBRYOLOGY — 2nd MB / WACS / NPMCN (+3 -> 4 total)
    # =========================================================================
    {
        "id": "ng-anat-thorax-abdomen-pelvis",
        "title": "Gross Anatomy (2nd MB / WACS): Thorax, Diaphragm, Inguinal Canal, GI Blood Supply & Pelvis",
        "source_citation": "Snell's Clinical Anatomy / Last's Anatomy / Moore Clinically Oriented Anatomy",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_2nd", "primary_wacs", "primary_npmcn", "mdcn_medical"],
        "subject": "Anatomy",
        "subtopic": "Thorax, Diaphragm Openings, Inguinal Canal, Portal Anastomoses & Ureter",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "2nd MB & WACS Primary Anatomy classics: Diaphragm levels (T8 IVC, T10 Oesophagus+Vagi, T12 Aorta+Thoracic duct+Azygos), Inguinal Canal walls (MALT), and the 3 sites of Ureteric Constriction!",
        "content": (
            "THORAX & DIAPHRAGM: Sternal Angle of Louis (T4/T5 disc) marks 2nd costal cartilage, tracheal bifurcation (carina), aortic arch start/end, and superior/inferior mediastinum border. Intercostal neurovascular bundle (VAN: Vein, Artery, Nerve top-to-bottom) lies in the subcostal groove under the INFERIOR rib border -> insert chest tubes/thoracocentesis over the SUPERIOR border of the rib! "
            "Diaphragm Openings ('I Ate Ten Eggs At Twelve'): T8 (Vena Caval hiatus in central tendon: IVC + right phrenic nerve), T10 (Oesophageal hiatus in right crus: oesophagus + vagal trunks), T12 (Aortic hiatus behind median arcuate ligament: aorta + thoracic duct + azygos vein). Nerve supply: Phrenic nerve (C3, C4, C5 'keeps the diaphragm alive'). "
            "INGUINAL CANAL (4 cm, deep ring in transversalis fascia -> superficial ring in external oblique aponeurosis): MALT mnemonic: Roof = Muscles (internal oblique & transversus abdominis arching conjoint tendon); Anterior = Aponeurosis of external oblique (+ internal oblique laterally); Floor = Ligament (inguinal + lacunar); Posterior = Transversalis fascia (+ conjoint tendon medially). Contents: Spermatic cord (male) / Round ligament (female) + Ilioinguinal nerve (L1). "
            "GI ARTERIES & PORTAL-SYSTEMIC ANASTOMOSES: Foregut = Coeliac trunk (T12); Midgut (distal 2nd part duodenum -> proximal 2/3 transverse colon) = SMA (L1); Hindgut = IMA (L3). Portal Vein formed behind pancreatic neck by Splenic + SMV. Portacaval shunts: Lower oesophagus (varices), Rectum (anorectal varices), Umbilicus (caput medusae), Retroperitoneum. "
            "PELVIS & URETER: 3 Ureteric Constrictions (stone impaction sites): (1) Pelvi-ureteric junction, (2) Pelvic brim crossing common iliac bifurcation, (3) Vesico-ureteric junction (narrowest!). 'Water under the bridge': Ureter passes UNDER the uterine artery 2 cm lateral to the cervix (crucial in hysterectomy!). Pudendal nerve (S2–S4) exits greater sciatic foramen, hooks ischial spine, enters Alcock's canal."
        ),
    },
    {
        "id": "ng-anat-head-neck-neuroanatomy",
        "title": "Head, Neck & Neuroanatomy (2nd MB / WACS / WACP): Cranial Nerves, Circle of Willis & Spinal Tracts",
        "source_citation": "Snell's Clinical Neuroanatomy / Last's Anatomy",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_2nd", "primary_wacs", "primary_wacp", "primary_npmcn", "mdcn_medical"],
        "subject": "Anatomy",
        "subtopic": "Cranial Nerves, Skull Foramina, Circle of Willis, Neck Triangles & Spinal Cord Tracts",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Memorize the Circle of Willis (AComA = #1 Berry Aneurysm site; PComA aneurysm = painful CN III palsy WITH blown pupil!) and Cavernous Sinus contents (CN VI runs INSIDE sinus next to ICA — affected first in cavernous sinus thrombosis!).",
        "content": (
            "SKULL FORAMINA & CRANIAL NERVES: Cribriform plate (CN I); Optic canal (CN II + Ophthalmic artery); Superior Orbital Fissure (CN III, IV, V1, VI + sup. ophthalmic vein); Foramen Rotundum (V2); Foramen Ovale (V3 + accessory meningeal a.); Foramen Spinosum (Middle Meningeal Artery!); Internal Acoustic Meatus (CN VII, VIII); Jugular Foramen (CN IX, X, XI + IJV); Hypoglossal Canal (CN XII); Stylomastoid Foramen (CN VII motor exit). "
            "CAVERNOUS SINUS: Lateral wall (top-to-bottom): CN III, IV, V1, V2. Inside sinus: Internal Carotid Artery + CN VI (Abducens — closest to ICA, injured first!). "
            "CIRCLE OF WILLIS: Connects Internal Carotid (ACA, MCA) and Vertebrobasilar (PCA) systems via Anterior Communicating Artery (AComA — #1 site of berry aneurysms -> SAH) and Posterior Communicating Artery (PComA — aneurysm compresses outer parasympathetic fibres of CN III -> blown pupil + 'down-and-out' eye + ptosis). "
            "NECK ANATOMY: Carotid Sheath contains Common/Internal Carotid Artery (medial), Internal Jugular Vein (lateral), Vagus Nerve (posterior), deep cervical nodes. Posterior Triangle roof traversed by Spinal Accessory Nerve (CN XI — injured during lymph node biopsy -> inability to shrug/abduct arm >90°!). "
            "SPINAL CORD TRACTS: (1) Dorsal Column–Medial Lemniscus (DCML): fine touch, vibration, proprioception; ascends IPSILATERALLY, decussates in lower medulla. (2) Lateral Spinothalamic Tract: pain & temperature; decussates within 1–2 segments in anterior white commissure -> ascends CONTRALATERALLY. (3) Lateral Corticospinal Tract: UMN motor; decussates at medullary pyramids -> descends IPSILATERALLY. Brown-Séquard (hemisection): Ipsilateral UMN paralysis & loss of vibration/proprioception + Contralateral loss of pain/temperature 1–2 levels below!"
        ),
    },
    {
        "id": "ng-anat-lower-limb-embryology",
        "title": "Lower Limb Anatomy & Clinical Embryology (2nd MB / WACS Primaries)",
        "source_citation": "Last's Anatomy / Langman's Medical Embryology",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_2nd", "primary_wacs", "primary_npmcn"],
        "subject": "Anatomy",
        "subtopic": "Lower Limb Nerves, Femoral Triangle, Knee Ligaments & Pharyngeal/Cardiac Embryology",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Intramuscular gluteal injections MUST be given in the UPPER OUTER QUADRANT to avoid injuring the Sciatic Nerve (and Superior Gluteal Nerve -> Trendelenburg gait)! Neck of fibula fracture injures Common Peroneal Nerve -> Foot Drop!",
        "content": (
            "LOWER LIMB NERVES & TRIANGLES: Femoral Triangle (Inguinal ligament, Sartorius, Adductor longus) contents Lateral-to-Medial: NAVEL (Femoral Nerve, Artery, Vein, Empty space/Femoral canal, Lymphatics — Femoral nerve lies OUTSIDE femoral sheath!). "
            "Sciatic Nerve (L4–S3) exits below piriformis -> divides into Tibial & Common Peroneal (Fibular) nerves. Common Peroneal winds around NECK OF FIBULA -> injury causes FOOT DROP (loss of dorsiflexion & eversion) + sensory loss over dorsum of foot/1st web space. Superior Gluteal Nerve (L4–S1) supplies Gluteus medius/minimus -> injury causes positive Trendelenburg sign (pelvis drops on contralateral unsupported side). "
            "KNEE JOINT: ACL prevents anterior tibial translation (Lachman/Anterior Drawer); Unhappy Triad = ACL + MCL + Medial Meniscus. Popliteal fossa (deep to superficial: Artery, Vein, Tibial Nerve — 'AVN'). "
            "CLINICAL EMBRYOLOGY: "
            "- Neural Tube closes Day 25 (cranial -> Anencephaly) & Day 28 (caudal -> Spina Bifida; prevented by maternal Folic Acid!). "
            "- Pharyngeal Arches: 1st (Mandibular/V3 -> muscles of mastication, malleus/incus), 2nd (Hyoid/CN VII -> facial expression, stapes), 3rd (CN IX -> stylopharyngeus; 3rd pouch -> inferior parathyroids & thymus -> DiGeorge 22q11 deletion!), 4th (CN X superior laryngeal; 4th pouch -> superior parathyroids), 6th (CN X recurrent laryngeal -> intrinsic larynx except cricothyroid). "
            "- Midgut rotates 270° counter-clockwise around SMA (Weeks 6–10; failure = malrotation/volvulus; vitelline duct persistence = Meckel's diverticulum — Rule of 2s!). "
            "- Fetal Circulation shunts: Ductus venosus (bypasses liver), Foramen ovale (RA->LA), Ductus arteriosus (PA->Aorta)."
        ),
    },

    # =========================================================================
    # 8. PHYSIOLOGY — 2nd MB / WACP / WACS (+2 -> 3 total)
    # =========================================================================
    {
        "id": "ng-physio-respiratory-neuro",
        "title": "Respiratory & Neurophysiology (2nd MB / WACP / WACS Primaries)",
        "source_citation": "Ganong's Review of Medical Physiology / Guyton & Hall",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_2nd", "primary_wacp", "primary_wacs", "primary_npmcn"],
        "subject": "Physiology",
        "subtopic": "Spirometry, Oxy-Hb Curve, V/Q Ratio, Action Potential & Autonomic Physiology",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Residency Primaries favourite: Oxy-Hb curve RIGHT shift ('CADET, face Right!': ↑CO2, ↑Acid/↓pH, ↑2,3-BPG, ↑Exercise, ↑Temperature) UNLOADS O2 to tissues; Fetal HbF shifts LEFT to grab O2 from maternal blood!",
        "content": (
            "RESPIRATORY PHYSIOLOGY: Residual Volume (RV), FRC (ERV + RV), and TLC CANNOT be measured by simple spirometry (require Helium dilution or body plethysmography). Obstructive (Asthma/COPD): FEV1/FVC <0.70, ↑RV/TLC; Restrictive (Fibrosis): FEV1/FVC >=0.70 (normal/high), ↓TLC & ↓FVC. "
            "Alveolar Gas Equation: PAO2 = FiO2(Patm - PH2O) - (PaCO2 / R) (~150 - PaCO2/0.8 at sea level). Normal A–a gradient <15 mmHg (elevated in V/Q mismatch, shunt, diffusion defect; NORMAL in pure hypoventilation/high altitude!). "
            "V/Q Ratio: Lung APEX has highest V/Q (~3.0, high O2 tension -> explains apical reactivation TB!); Lung BASE has highest absolute ventilation & perfusion (V/Q ~0.6). Hypoxic pulmonary vasoconstriction diverts blood away from poorly ventilated alveoli. "
            "OXY-HB DISSOCIATION CURVE: Sigmoidal (cooperative binding). Right shift (↑P50, easier O2 unloading): ↑CO2 (Bohr effect), ↑H+/↓pH, ↑Temp, ↑2,3-BPG. Left shift (↓P50, tighter O2 binding): HbF, CO poisoning, MetHb, ↓CO2, alkalosis. "
            "NEURO & MUSCLE PHYSIOLOGY: Resting membrane potential (-70 to -90 mV, K+ Nernst equilibrium via Na+/K+ ATPase 3Na+ out / 2K+ in). Action potential upstroke = voltage-gated Na+ influx; repolarization = K+ efflux. Myelinated saltatory conduction (Nodes of Ranvier). NMJ: Ca2+ triggers ACh vesicle release -> nicotinic receptors -> depolarization (blocked by Myasthenia Gravis antibodies & curare; release blocked by Lambert-Eaton anti-VGCC Ab & Botulinum toxin!)."
        ),
    },
    {
        "id": "ng-physio-endocrine-gi-haem",
        "title": "Endocrine, GI & Haematology Physiology (2nd MB / WACP / WACS)",
        "source_citation": "Ganong's Review of Medical Physiology / Guyton & Hall",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_2nd", "primary_wacp", "primary_wacs", "primary_npmcn"],
        "subject": "Physiology",
        "subtopic": "PTH/Calcium, Pituitary Axes, GI Hormones, Gastric Acid & Coagulation Cascade",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Memorize Coagulation tests for 2nd/3rd MB & Primaries: Extrinsic pathway (Factor VII) = PT/INR (Warfarin); Intrinsic pathway (VIII, IX, XI, XII) = aPTT (Unfractionated Heparin & Haemophilia A/B); Platelet/vWF = Bleeding Time!",
        "content": (
            "ENDOCRINE PHYSIOLOGY: Anterior pituitary (FLAT PiG: FSH, LH, ACTH, TSH, Prolactin [tonically INHIBITED by Dopamine!], GH). Posterior pituitary releases ADH (V2 receptors -> Aquaporin-2 collecting duct; V1 -> vasoconstriction) & Oxytocin. "
            "CALCIUM HOMEOSTASIS: PTH INCREASES serum Ca2+ (bone resorption, renal DCT reabsorption, stimulates renal 1-alpha-hydroxylase -> active 1,25-(OH)2-Vit D3) and DECREASES serum PO4 (phosphaturic in PCT!). Vitamin D increases gut Ca2+ AND PO4 absorption. Calcitonin (thyroid parafollicular C-cells) lowers Ca2+. "
            "GASTROINTESTINAL PHYSIOLOGY: Parietal cells secrete HCl (via H+/K+ ATPase stimulated by Gastrin, Histamine H2, ACh; inhibited by Somatostatin & Prostaglandins) AND Intrinsic Factor (binds Vit B12 -> absorbed in TERMINAL ILEUM!). Chief cells secrete Pepsinogen. "
            "GI Hormones: Gastrin (G-cells -> ↑HCl); Secretin (S-cells duodenum -> ↑pancreatic HCO3- neutralizing acid); CCK (I-cells -> gallbladder contraction + pancreatic enzymes + slows gastric emptying); Somatostatin (D-cells -> universal inhibitor). "
            "HAEMATOLOGY & HAEMOSTASIS: Primary haemostasis = vasoconstriction + vWF-GpIb platelet adhesion + GpIIb/IIIa fibrinogen aggregation. Secondary haemostasis: Extrinsic (Tissue Factor + VII -> PT/INR), Intrinsic (XII, XI, IX, VIII -> aPTT), Common (X, V, II, I). Vitamin K-dependent factors: II, VII, IX, X, Protein C & S (gamma-carboxylation). Erythropoietin synthesized by renal peritubular interstitial cells in response to hypoxia."
        ),
    },

    # =========================================================================
    # 9. BIOCHEMISTRY & MOLECULAR GENETICS — 2nd MB / Primaries (+1 -> 2 total)
    # =========================================================================
    {
        "id": "ng-biochem-lipids-urea-vitamins-molecular",
        "title": "Biochemistry Mastery: Lipids, Urea Cycle, Vitamins, Enzyme Kinetics & Molecular Genetics",
        "source_citation": "Harper's Illustrated Biochemistry / Lippincott Biochemistry",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_2nd", "primary_wacp", "primary_wacs", "primary_npmcn"],
        "subject": "Biochemistry",
        "subtopic": "Beta-Oxidation, Urea Cycle, Vitamin Deficiencies, Enzyme Kinetics & Molecular Biology",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "2nd MB & Primaries favourite enzyme kinetics trap: Competitive inhibition INCREASES apparent Km with UNCHANGED Vmax (overcome by excess substrate); Non-competitive inhibition DECREASES Vmax with UNCHANGED Km!",
        "content": (
            "LIPID & AMINO ACID METABOLISM: Fatty acid synthesis (cytoplasm; rate-limiting Acetyl-CoA Carboxylase, requires NADPH from HMP shunt) vs Beta-Oxidation (mitochondrial matrix; Carnitine Shuttle transports long-chain acyl-CoA via CPT-1). Ketone bodies (acetoacetate, beta-hydroxybutyrate) made in liver mitochondria; liver CANNOT utilize ketones (lacks succinyl-CoA transferase). "
            "UREA CYCLE (Liver — rate-limiting CPS-I activated by N-acetylglutamate): Converts toxic NH3 -> Urea. Ornithine Transcarbamylase (OTC) deficiency (X-linked): hyperammonaemia + elevated orotic acid. Phenylketonuria (PAH deficiency -> musty odour, intellectual disability). Alkaptonuria (homogentisate oxidase -> urine turns black on standing, ochronosis). Lesch-Nyhan (HGPRT deficiency -> hyperuricaemia, gout, self-mutilation). "
            "VITAMINS & DEFICIENCIES: B1 Thiamine (TPP cofactor for PDH, alpha-KGDH, transketolase -> Dry/Wet Beriberi, Wernicke-Korsakoff); B2 Riboflavin (FAD -> angular stomatitis); B3 Niacin (NAD/NADP -> Pellagra 4Ds: Dermatitis, Diarrhoea, Dementia, Death; from maize diet/INH/Hartnup); B6 Pyridoxine (PLP -> transamination, haem ALA synthase -> sideroblastic anaemia, neuropathy with INH!); B12 (methylmalonyl-CoA mutase & homocysteine methyltransferase -> ↑MMA & ↑Homocysteine vs Folate -> normal MMA, ↑Homocysteine); Vit C (proline/lysine hydroxylation of collagen -> Scurvy); Vit A (night blindness, Bitot spots, keratomalacia); Vit K (clotting factors II, VII, IX, X). "
            "ENZYME KINETICS & MOLECULAR BIOLOGY: Michaelis-Menten: Km = substrate concentration at 1/2 Vmax (inverse measure of affinity). Competitive inhibitor = ↑Km, same Vmax; Non-competitive = same Km, ↓Vmax. DNA replication is 5'->3' semiconservative (DNA Pol III leading/lagging Okazaki fragments; Telomerase preserves ends). PCR amplifies DNA (Denaturation -> Annealing -> Extension); Western blot = Protein, Northern = RNA, Southern = DNA."
        ),
    },

    # =========================================================================
    # 10. PATHOLOGY — 3rd MB / Primaries (+2 -> 3 total)
    # =========================================================================
    {
        "id": "ng-path-immunology-hypersensitivity-cell-injury",
        "title": "General Pathology & Immunology: Cell Injury, Hypersensitivity (Types I–IV) & Transplant Rejection",
        "source_citation": "Robbins & Cotran Pathologic Basis of Disease",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_wacs", "primary_npmcn", "mdcn_medical"],
        "subject": "Pathology",
        "subtopic": "Necrosis vs Apoptosis, Hypersensitivity I–IV, Autoimmunity & Rejection",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "3rd MB & Primaries classic: Caseous necrosis = TB; Liquefactive necrosis = Brain infarct & bacterial abscesses; Coagulative necrosis = Heart/Kidney/Spleen infarcts; Fibrinoid necrosis = Malignant hypertension & Polyarteritis nodosa!",
        "content": (
            "CELL INJURY & DEATH: Reversible (cellular swelling, fatty change) vs Irreversible (mitochondrial permeability transition, membrane rupture, nuclear pyknosis -> karyorrhexis -> karyolysis). Necrosis (pathological, membrane lysis, inflammation) vs Apoptosis (programmed caspase-mediated cell shrinkage, DNA laddering, intact membrane, NO inflammation; intrinsic Bcl-2/cytochrome c vs extrinsic Fas/TNF). "
            "NECROSIS TYPES: Coagulative (ischaemia in solid organs except brain), Liquefactive (brain infarct, pus/abscess), Caseous (cheese-like — Tuberculosis granuloma), Fat (acute pancreatitis enzymatic saponification / breast trauma), Fibrinoid (immune vasculitis, malignant hypertension). "
            "HYPERSENSITIVITY REACTIONS (Gell & Coombs): "
            "- Type I (Immediate, IgE + Mast cells/Basophils): Anaphylaxis, Atopic asthma, Urticaria. "
            "- Type II (Antibody-mediated IgG/IgM against cell/matrix): ABO transfusion reaction, Haemolytic disease of newborn, Goodpasture syndrome, Graves' disease, Myasthenia Gravis, Rheumatic fever. "
            "- Type III (Immune-complex deposition + Complement): SLE, Post-Streptococcal GN, Serum sickness, Arthus reaction, Polyarteritis nodosa. "
            "- Type IV (Delayed T-cell mediated — NO antibodies!): Tuberculin Mantoux test, Contact dermatitis, Type 1 Diabetes, Multiple Sclerosis, Granulomatous TB! "
            "TRANSPLANT REJECTION: Hyperacute (minutes; preformed anti-ABO/HLA antibodies -> Type II thrombosis); Acute (weeks-months; T-cell cellular or humoral -> reversible with steroids/immunosuppression); Chronic (months-years; obliterative arteriolosclerosis & fibrosis)."
        ),
    },
    {
        "id": "ng-path-systemic-tropical-oncology",
        "title": "Systemic & Tropical Pathology: MI Timeline, Schistosomiasis, Granulomas & Cancer Genetics",
        "source_citation": "Robbins & Cotran Pathologic Basis of Disease / Edington & Gilles Tropical Pathology",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_wacs", "mdcn_medical"],
        "subject": "Pathology",
        "subtopic": "MI Histology Timeline, Schistosoma Bladder Cancer, Burkitt & Oncogenes",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Tropical Pathology hallmark in Nigeria: Chronic Schistosoma haematobium cystitis (terminal haematuria, calcified bladder wall) causes SQUAMOUS CELL CARCINOMA of the urinary bladder (unlike transitional/urothelial cell carcinoma in Western smokers)!",
        "content": (
            "MYOCARDIAL INFARCTION PATHOLOGY TIMELINE: 0–4h (no light-microscopy changes; arrhythmias #1 cause of death); 4–24h (coagulative necrosis, wavy fibres, early neutrophils); Days 1–3 (heavy neutrophil infiltrate -> fibrinous pericarditis); Days 4–7 (macrophages phagocytosing dead myocardium -> HIGHEST RISK OF MYOCARDIAL FREE WALL RUPTURE / VSD / papillary muscle rupture!); Weeks 1–3 (granulation tissue); >6 weeks (dense white collagen scar -> Dressler's autoimmune pericarditis / LV aneurysm). "
            "TROPICAL ONCOLOGY & PATHOLOGY IN NIGERIA: "
            "- Schistosoma haematobium (terminal spine egg in urine; Bulinus snail) -> granulomatous cystitis, bladder calcification, SQUAMOUS CELL CARCINOMA of the bladder (treat early with Praziquantel 40 mg/kg single dose!). "
            "- Endemic Burkitt Lymphoma: Jaw/abdominal mass in children, EBV + holoendemic malaria, t(8;14) c-MYC translocation, 'starry-sky' histology. "
            "- Kaposi Sarcoma (HHV-8 in HIV -> violaceous plaques/nodules, spindle cells). "
            "- Amyloidosis: Apple-green birefringence under polarized light with Congo Red stain (AL = myeloma; AA = chronic inflammation/TB/osteomyelitis). "
            "ONCOGENES & TUMOUR SUPPRESSORS: Proto-oncogenes (dominant gain-of-function): RAS, MYC, HER2/neu, BCR-ABL. Tumour suppressors (recessive two-hit Knudson hypothesis): TP53 ('guardian of the genome' — Li-Fraumeni), RB (Retinoblastoma), APC (FAP colon cancer), BRCA1/2 (breast/ovarian)."
        ),
    },

    # =========================================================================
    # 11. MICROBIOLOGY & PARASITOLOGY — 3rd MB / Primaries (+2 -> 2 total)
    # =========================================================================
    {
        "id": "ng-micro-bacteriology-virology-nigeria",
        "title": "Medical Microbiology (3rd MB / Primaries): High-Yield Bacteria, Viruses & Sterilization",
        "source_citation": "Jawetz Medical Microbiology / NCDC Lab Manual",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_wacs", "mdcn_medical"],
        "subject": "Microbiology & Parasitology",
        "subtopic": "Gram Stain Differentiation, Enteric Pathogens, Mycobacteria, Viral Hepatitis & Sterilization",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Key Nigerian Lab Clues: Salmonella typhi (Blood culture 1st week -> Stool/Urine 2nd–3rd week; Widal has poor specificity in endemic Nigeria!); Neisseria meningitidis (intracellular Gram-negative bean diplococci); M. tuberculosis (Ziehl-Neelsen red beaded rods / GeneXpert)!",
        "content": (
            "GRAM-POSITIVE COCCI: Catalase+ = Staphylococci (Coagulase+ = Staph. aureus [abscesses, acute endocarditis, toxic shock, MRSA mecA PBP2a -> Vancomycin]; Coagulase- = Staph. epidermidis [prosthetic devices], Staph. saprophyticus [UTI]). Catalase- = Streptococci (Beta-haemolytic Bacitracin-sensitive = Group A Strep. pyogenes [pharyngitis, rheumatic fever, APSGN]; Alpha-haemolytic Optochin-sensitive = Strep. pneumoniae [lancet diplococci, pneumonia/meningitis]; Group B Strep. agalactiae = neonatal sepsis). "
            "GRAM-POSITIVE RODS: Clostridium tetani (drumstick terminal spores; tetanospasmin blocks GABA/Glycine release -> spastic paralysis); C. botulinum (blocks ACh release -> descending flaccid paralysis); C. difficile (post-antibiotic pseudomembranous colitis -> Oral Vancomycin or Metronidazole); Corynebacterium diphtheriae (grey pseudomembrane, bull-neck, Albert stain metachromatic granules -> Diphtheria antitoxin + Erythromycin/Penicillin — NCDC outbreak priority!). "
            "GRAM-NEGATIVE BACTERIA: Neisseria meningitidis (kidney-bean diplococci, maltose+, vaccine/Ceftriaxone/Ciprofloxacin) vs N. gonorrhoeae (maltose-, urethritis/PID -> IM Ceftriaxone). Enterobacteriaceae: Lactose-fermenting (E. coli, Klebsiella) vs Non-lactose-fermenting (Salmonella typhi [motile, H2S+, blood culture Week 1 gold standard], Shigella [non-motile, bloody dysentery], Proteus [urease+, struvite stones], Pseudomonas [oxidase+, blue-green pyocyanin, burns/ICU]). Vibrio cholerae (comma-shaped, darting motility, TCBS yellow colonies). "
            "VIROLOGY & STERILIZATION: Rabies (Lyssavirus; Negri bodies in hippocampus; bat/dog bite -> immediate wound washing with soap/water x 15 min + Rabies Ig + Post-Exposure Vaccine!). Yellow Fever (Flavivirus, Aedes aegypti -> jaundice, black vomit, Councilman bodies in liver; live attenuated 17D vaccine). Autoclave (moist heat 121°C at 15 psi x 15 min — destroys spores; biological indicator = Geobacillus stearothermophilus)."
        ),
    },
    {
        "id": "ng-micro-parasitology-mycology-west-africa",
        "title": "West African Parasitology & Medical Mycology: Malaria, Helminths, Onchocerciasis & Opportunistic Fungi",
        "source_citation": "Cheesbrough District Laboratory Practice in Tropical Countries / Lucas & Gilles",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "mdcn_medical"],
        "subject": "Microbiology & Parasitology",
        "subtopic": "Plasmodium Species, Schistosoma, Nematodes, Onchocerca, Entamoeba & Opportunistic Mycology",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "West African Parasitology Staples: S. haematobium = TERMINAL spine (urine); S. mansoni = LATERAL spine (stool); Hookworm = iron-deficiency anaemia; Onchocerca volvulus (Simulium blackfly) = River Blindness & leopard skin -> Ivermectin!",
        "content": (
            "MALARIA SPECIES: P. falciparum (most lethal & >95% in Nigeria; normal-sized RBCs, multiple delicate rings, double chromatin dots, accolé forms, banana-shaped gametocytes; NO hypnozoites). P. vivax & P. ovale (enlarged RBCs, Schüffner's dots, dormant liver hypnozoites -> require Primaquine 14d after G6PD check!). P. malariae (band-form trophozoites, quartan 72h fever, quartan malarial nephropathy). "
            "HELMINTHS (NIGERIA): "
            "- Schistosoma haematobium (terminal spine egg in urine; Bulinus snail -> haematuria, bladder SCC) & S. mansoni (lateral spine egg in stool; Biomphalaria snail -> portal hypertension) -> Praziquantel 40 mg/kg. "
            "- Ascaris lumbricoides (giant roundworm -> Loeffler's pulmonary eosinophilia, intestinal/biliary obstruction -> Albendazole 400 mg single dose). "
            "- Hookworms (Necator americanus / Ancylostoma duodenale; skin penetration -> chronic microcytic iron-deficiency anaemia -> Albendazole + Iron). "
            "- Strongyloides stercoralis (autoinfection -> lethal hyperinfection syndrome in steroids/HTLV-1 -> Ivermectin!). "
            "- Onchocerca volvulus (Simulium blackfly vector near fast-flowing rivers -> subcutaneous nodules, pruritus, 'leopard skin', River Blindness; diagnose by skin snip -> Ivermectin!). "
            "- Wuchereria bancrofti (Culex/Anopheles mosquitoes -> nocturnal microfilariae, lymphatic filariasis/elephantiasis, hydrocele -> DEC or Ivermectin + Albendazole). "
            "PROTOZOA & FUNGI: Entamoeba histolytica (flask-shaped colonic ulcers, 'anchovy-sauce' liver abscess -> Metronidazole + Diloxanide furoate). Giardia lamblia (foul fatty steatorrhoea, pear-shaped binucleate trophozoite -> Metronidazole). HIV Opportunistic Fungi: Cryptococcus neoformans (India ink encapsulated yeast in CSF, meningitis -> Amphotericin B + Flucytosine then Fluconazole); Pneumocystis jirovecii (PCP: bilateral perihilar ground-glass, hypoxia on exertion, CD4 <200 -> High-dose Cotrimoxazole + steroids if PaO2 <70); Candida albicans (oral/oesophageal thrush -> Nystatin / Fluconazole)."
        ),
    },

    # =========================================================================
    # 12. PHARMACOLOGY & THERAPEUTICS (+2 -> 3 total)
    # =========================================================================
    {
        "id": "ng-pharm-antimicrobials-arv-antimalarials",
        "title": "Clinical Pharmacology: Antimicrobials, Anti-TB Interactions, Antiretrovirals & Antimalarials",
        "source_citation": "Katzung Basic & Clinical Pharmacology / FMOH Nigeria STG",
        "exam_tracks": ["mbbs", "mdcn", "primaries"],
        "sub_tracks": ["mbbs_3rd", "mdcn_medical", "primary_wacp", "primary_wacs"],
        "subject": "Pharmacology",
        "subtopic": "Antibiotic Mechanisms & Toxicities, Anti-TB RIPE, ARVs & Antimalarial Pharmacology",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "Most tested Nigerian pharmacology drug-interaction: Rifampicin is a POTENT CYP450/UGT1A1 inducer that reduces Dolutegravir, Warfarin, and Oral Contraceptive levels—ALWAYS double Dolutegravir to 50 mg BD with Rifampicin!",
        "content": (
            "ANTIBIOTICS BY MECHANISM & CLASSIC TOXICITIES: "
            "- Cell Wall Inhibitors (Bactericidal): Penicillins & Cephalosporins (bind PBPs; hypersensitivity); Carbapenems (Meropenem — ESBL/broadest, lowers seizure threshold); Vancomycin (binds D-Ala-D-Ala for MRSA; Red Man Syndrome [slow infusion], nephrotoxicity). "
            "- Protein Synthesis 30S: Aminoglycosides (Gentamicin — bactericidal, O2-dependent [useless vs anaerobes!], nephrotoxicity & irreversible ototoxicity); Tetracyclines (Doxycycline — binds divalent cations, tooth staining -> AVOID in pregnancy & children <8y!). "
            "- Protein Synthesis 50S: Macrolides (Azithromycin/Erythromycin — QT prolongation, CYP3A4 inhibition, safe in pregnancy); Chloramphenicol (Gray Baby Syndrome in neonates, aplastic anaemia); Clindamycin (anaerobes above diaphragm, C. diff risk). "
            "- DNA/Folate: Fluoroquinolones (Ciprofloxacin — DNA gyrase, Achilles tendon rupture, QT prolongation, avoid in pregnancy); Metronidazole (anaerobes & protozoa; disulfiram-like reaction with alcohol!); Cotrimoxazole (TMP-SMX — sequential folate blockade; Stevens-Johnson syndrome, megaloblastic anaemia, kernicterus in neonates). "
            "ANTI-TB DRUG TOXICITIES (RIPE): Rifampicin (orange secretions, hepatotoxicity, potent CYP450 inducer -> double DTG to 50 mg BD & warn COCP failure!); Isoniazid (peripheral neuropathy -> give Pyridoxine B6!, hepatotoxicity, drug-induced lupus); Pyrazinamide (hyperuricaemia/gout, hepatotoxicity); Ethambutol ('E for Eye' -> retrobulbar optic neuritis / red-green colour blindness). "
            "ANTIRETROVIRALS (NIGERIA): First-line TDF + 3TC + DTG. Tenofovir (TDF -> renal Fanconi/tubular toxicity & bone loss); Zidovudine (AZT -> macrocytic anaemia/bone marrow suppression); Efavirenz (vivid dreams/CNS); Dolutegravir (INSTI — high resistance barrier, weight gain)."
        ),
    },
    {
        "id": "ng-pharm-pk-anticoagulants-toxicology-antidotes",
        "title": "Pharmacokinetics, Anticoagulants, CNS Drugs & Emergency Toxicology Antidotes",
        "source_citation": "Katzung Basic & Clinical Pharmacology / Rang & Dale",
        "exam_tracks": ["mbbs", "mdcn", "primaries"],
        "sub_tracks": ["mbbs_3rd", "mdcn_medical", "primary_wacp", "primary_wacs"],
        "subject": "Pharmacology",
        "subtopic": "PK Formulas, CYP450 Inducers/Inhibitors, Anticoagulants & Toxicology Antidotes",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Emergency Antidotes appear on almost every MDCN CBT & OSCE: Paracetamol -> N-Acetylcysteine; Organophosphate ('Sniper'/DDVP in Nigeria!) -> Atropine + Pralidoxime; Opioids/Tramadol -> Naloxone; MgSO4 -> 10% Calcium Gluconate; Heparin -> Protamine!",
        "content": (
            "PHARMACOKINETICS FORMULAS: "
            "- Loading Dose = (Target Cp × Vd) / F (depends on Volume of Distribution, NOT renal/liver clearance!). "
            "- Maintenance Dose = (Target Cp × CL × tau) / F (depends on Clearance!). "
            "- Steady State reached in 4–5 half-lives (t1/2 = 0.693 × Vd / CL). "
            "- Zero-Order Kinetics (constant amount eliminated per unit time — 'PEA': Phenytoin, Ethanol, Aspirin high-dose -> saturable, exponential toxicity!). "
            "CYP450 INDUCERS ('CRAP GPS'): Carbamazepine, Rifampicin, Alcohol (chronic), Phenytoin, Griseofulvin, Phenobarbitone, St. John's Wort. CYP450 INHIBITORS ('SICKFACES.COM'): Sodium Valproate, Isoniazid, Cimetidine, Ketoconazole, Fluconazole, Alcohol (acute), Ciprofloxacin, Erythromycin, Sulfonamides, Omeprazole, Metronidazole, Ritonavir. "
            "ANTICOAGULANTS: Unfractionated Heparin (activates Antithrombin III -> inhibits IIa & Xa; monitor aPTT; safe in pregnancy & renal failure; antidote = Protamine Sulfate; watch HIT!). Warfarin (inhibits Vitamin K epoxide reductase -> II, VII, IX, X; monitor INR; TERATOGENIC in pregnancy!; antidote = Vitamin K + Prothrombin Complex Concentrate/FFP). "
            "HIGH-YIELD TOXICOLOGY ANTIDOTES TABLE: "
            "- Paracetamol/Acetaminophen (NAPQI hepatic necrosis) -> IV N-Acetylcysteine (replenishes glutathione; most effective <8h). "
            "- Organophosphate Insecticide ('Sniper'/DDVP — DUMBELS cholinergic crisis: Diarrhoea, Urination, Miosis, Bronchorrhoea/Bradycardia, Emesis, Lacrimation, Salivation) -> Decontaminate + High-dose IV ATROPINE (titrate until bronchial secretions dry!) + Pralidoxime (2-PAM). "
            "- Opioids/Tramadol -> Naloxone. Benzodiazepines -> Flumazenil (caution: seizures). Magnesium Sulfate -> 10 mL 10% IV Calcium Gluconate. Beta-blockers -> IV Glucagon. Iron -> Deferoxamine. Tricyclic Antidepressants (wide QRS) -> IV Sodium Bicarbonate. Methanol/Ethylene Glycol -> Fomepizole or Ethanol. Carbon Monoxide -> 100% High-flow O2 / Hyperbaric O2."
        ),
    },

    # =========================================================================
    # 13. DENTISTRY & ORAL HEALTH — MDCN Dental Track (+2 -> 2 total)
    # =========================================================================
    {
        "id": "ng-dental-oral-surgery-noma-emergencies",
        "title": "Dental & Maxillofacial Surgery (MDCN Dental): Local Anaesthesia, Ludwig's Angina, Fractures & Noma",
        "source_citation": "MDCN Dental Assessment Curriculum / Nigerian Dental Journal / Cawson's Oral Pathology",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_dental", "mdcn_medical"],
        "subject": "Oral Surgery & Pathology",
        "subtopic": "Local Anaesthesia Dosing, Ludwig's Angina, Dry Socket, Ameloblastoma & Cancrum Oris (Noma)",
        "source_authority": "fmoh_nstg",
        "nigeria_vs_international_note": "Cancrum Oris (Noma) in malnourished Northern Nigerian children (often post-measles) is a rapid gangrenous facial emergency—treat immediately with IV Broad-Spectrum Antibiotics (Benzylpenicillin/Ceftriaxone + Metronidazole), nutritional rehabilitation (SAM F-75), and wound debridement!",
        "content": (
            "DENTAL LOCAL ANAESTHESIA DOSING: Lignocaine 2% plain max dose = 4.4 mg/kg (max 300 mg); Lignocaine 2% with 1:80,000 Adrenaline max dose = 7.0 mg/kg (max 500 mg). Inferior Alveolar Nerve Block anaesthetizes ipsilateral mandibular teeth, body of mandible, lower lip/chin (mental nerve), and anterior 2/3 tongue (lingual nerve). "
            "ODONTOGENIC INFECTIONS & LUDWIG'S ANGINA: Bilateral cellulitis of submandibular, sublingual, and submental spaces (usually from lower 2nd/3rd molar infection) -> 'woody' floor of mouth, elevated tongue, drooling, stridor -> AIRWAY EMERGENCY! Secure airway FIRST (awake fibreoptic intubation or tracheostomy), IV Co-amoxiclav/Ceftriaxone + Metronidazole, surgical decompression, and extract offending tooth! "
            "EXODONTIA COMPLICATIONS: Dry Socket (Alveolar Osteitis — Day 2–4 severe throbbing pain after lower molar extraction due to fibrinolysis of blood clot; smoking/OCP risk -> warm saline irrigation + zinc oxide eugenol/Alvogyl dressing + analgesia, NO routine antibiotics unless systemic infection!). Oro-Antral Communication (upper 1st molar roots in maxillary sinus -> positive nose-blowing test -> <2 mm heals spontaneously; >5 mm buccal advancement flap + nasal decongestants + antibiotics). "
            "ORAL PATHOLOGY IN NIGERIA: Ameloblastoma (locally aggressive benign odontogenic tumour of posterior mandible, 'soap-bubble' multilocular radiolucency -> wide surgical resection with 1–1.5 cm margin to prevent recurrence!). Cancrum Oris (Noma — Fusobacterium necrophorum/Prevotella in severely malnourished children post-measles -> rapidly destructive orofacial gangrene -> emergency IV antibiotics + SAM nutritional rehab + delayed reconstructive surgery). Oral Leukoplakia/Erythroplakia (erythroplakia has higher malignant transformation risk to Oral Squamous Cell Carcinoma!)."
        ),
    },
]


def main() -> None:
    existing = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    by_id = {d["id"]: d for d in existing}
    for doc in NEW_MONOGRAPHS:
        by_id[doc["id"]] = doc
    merged = list(by_id.values())
    SEED_PATH.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(merged)} comprehensive medical monographs to {SEED_PATH}")
    by_subj = {}
    for d in merged:
        by_subj[d["subject"]] = by_subj.get(d["subject"], 0) + 1
    print("Coverage by subject:", dict(sorted(by_subj.items())))


if __name__ == "__main__":
    main()
