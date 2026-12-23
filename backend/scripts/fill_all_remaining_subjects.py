#!/usr/bin/env python3
"""
Fill every remaining subject gap across all 3 tracks & 8 sub-tracks:
  - 9 new monographs (Chemical Pathology x2, Haematology x2, Morbid Anatomy x2,
    Basic Medical Sciences x1, Restorative Dentistry x1, Child Dental Health x1) -> 61 total
  - 3 new MBBS 3rd MB MEQ cases (Chemical Pathology, Haematology, Morbid Anatomy) -> 15 total
  - 2 new MDCN Dental OSCE stations (Oral Surgery Ludwig's Angina, Child Dental Health Avulsed Tooth) -> 26 total
  - Cross-tag clinical MDCN MCQs to MBBS Final MB so Final MB has full clinical MCQ depth
"""
import json
from pathlib import Path

SEED_DIR = Path(__file__).resolve().parents[2] / "data" / "seed"

NEW_MONOGRAPHS = [
    {
        "id": "ng-3rd-chempath-electrolytes-abg-lft-rft",
        "title": "Chemical Pathology I: LFT Patterns, Renal Diagnostics, Acid-Base (Anion/Osmolar Gap) & Bone Profile",
        "source_citation": "Marshall Clinical Chemistry / FMOH Nigeria Lab Diagnostics / 3rd MB Chemical Pathology",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_npmcn", "mdcn_medical"],
        "subject": "Chemical Pathology",
        "subtopic": "LFTs, Renal Function, ABG/Anion Gap, Calcium/PTH & Cardiac Biomarkers",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "3rd MB Chemical Pathology staples: Cholestatic/obstructive jaundice = marked ALP & GGT rise + conjugated hyperbilirubinaemia + dark urine/pale stools (absent urobilinogen); Hepatocellular = ALT/AST >10x ULN (AST:ALT >2 in alcoholic hepatitis)!",
        "content": (
            "LIVER FUNCTION TESTS (LFTs): "
            "- Pre-hepatic (Haemolysis, Gilbert's): Unconjugated hyperbilirubinaemia, elevated urine urobilinogen, NO bilirubinuria, normal AST/ALT/ALP. "
            "- Hepatocellular (Viral hepatitis, Paracetamol, Ischaemic): Markedly raised ALT & AST (ALT more liver-specific; AST:ALT >2 suggests alcoholic hepatitis), elevated INR & low Albumin reflect impaired synthetic function. "
            "- Cholestatic / Obstructive (Gallstones, Head of Pancreas Ca, PBC): Markedly raised ALP (>3x ULN) + raised GGT (confirms hepatic vs bone origin of ALP!), conjugated hyperbilirubinaemia, dark bilirubinuria, pale clay-coloured stools, ABSENT urinary urobilinogen. "
            "RENAL FUNCTION & ELECTROLYTES: Creatinine clearance / eGFR (CKD-EPI); Urea:Creatinine ratio >20:1 in pre-renal azotaemia & upper GI bleed. Pre-renal AKI: FENa <1%, Urine Na+ <20 mmol/L, high urine osmolality >500; Intrinsic ATN: FENa >2%, Urine Na+ >40, muddy brown casts. "
            "ACID-BASE & GAPS: High Anion Gap Metabolic Acidosis (AG = Na+ - [Cl- + HCO3-], normal 8–12 -> MUDPILES: Methanol, Uraemia, DKA, Paraldehyde, INH/Iron, Lactic acidosis, Ethylene glycol, Salicylates). Normal AG (Hyperchloraemic) Metabolic Acidosis (HARDUP: Diarrhoea, Renal Tubular Acidosis Types 1/2/4, Acetazolamide). Winter's Formula: Expected PaCO2 = 1.5(HCO3-) + 8 ± 2. Osmolar Gap = Measured - Calculated Osmolality (2Na+ + Glucose + Urea); >10 suggests Methanol/Ethylene glycol! "
            "CALCIUM & BONE PROFILE: Corrected Ca2+ = Measured Ca + 0.02 × (40 - Albumin [g/L]). Primary Hyperparathyroidism: ↑Ca2+, ↓PO4, ↑PTH. Malignancy (PTHrP/lytic bone): ↑Ca2+, suppressed ↓PTH. Nutritional Rickets/Osteomalacia: normal/↓Ca2+, ↓PO4, markedly ↑ALP, ↑secondary PTH. "
            "CARDIAC & PANCREATIC MARKERS: High-sensitivity Troponin I/T (rises 2–4h, peaks 24h, stays elevated 7–14 days — gold standard for MI); CK-MB returns to baseline in 48–72h (useful for detecting re-infarction!). Serum Lipase is more sensitive & specific than Amylase for Acute Pancreatitis."
        ),
    },
    {
        "id": "ng-3rd-chempath-endocrine-lipids-tumour-markers",
        "title": "Chemical Pathology II: Endocrine Function Tests, Lipids, Tumour Markers & Body Fluid Biochemistry",
        "source_citation": "Marshall Clinical Chemistry / 3rd MB & WACP Chemical Pathology",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_npmcn", "mdcn_medical"],
        "subject": "Chemical Pathology",
        "subtopic": "Thyroid/Adrenal Dynamic Tests, Dyslipidaemia, Tumour Markers & CSF/Ascites Chemistry",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Dynamic endocrine testing rule: To diagnose HORMONE DEFICIENCY (Addison's, GH deficiency) do a STIMULATION test (Short Synacthen); to diagnose HORMONE EXCESS (Cushing's, Acromegaly) do a SUPPRESSION test (Overnight Dexamethasone / OGTT)!",
        "content": (
            "ENDOCRINE BIOCHEMISTRY: "
            "- Thyroid: Primary Hyperthyroidism = ↓TSH, ↑Free T4/T3; Primary Hypothyroidism = ↑TSH, ↓Free T4; Subclinical Hypothyroidism = ↑TSH, normal Free T4; Secondary (pituitary) = ↓TSH & ↓Free T4. "
            "- Adrenal: Cushing's screening = Overnight 1 mg Dexamethasone Suppression Test (fails to suppress morning cortisol), 24h urinary free cortisol, late-night salivary cortisol. Addison's diagnosis = Short Synacthen (ACTH) Stimulation Test (baseline + 30/60 min cortisol fails to rise >500–550 nmol/L). Phaeochromocytoma = Plasma/24h urinary fractionated Metanephrines. "
            "- Diabetes: HbA1c reflects 8–12 weeks glycaemia (unreliable in Sickle Cell Disease HbSS, haemolysis, or recent transfusion due to shortened RBC lifespan -> use Fructosamine or Fasting/OGTT instead!). "
            "LIPIDS & PROTEINS: Friedewald formula: LDL = Total Chol - HDL - (TG / 2.2) in mmol/L (invalid if TG >4.5 mmol/L!). Serum Protein Electrophoresis (SPEP): sharp monoclonal M-spike in gamma region = Multiple Myeloma (confirm with immunofixation & urine Bence-Jones light chains). "
            "HIGH-YIELD TUMOUR MARKERS (used mainly for MONITORING recurrence/response, NOT screening!): AFP (HCC, yolk sac tumour); β-hCG (Choriocarcinoma, hydatidiform mole, testicular non-seminoma); PSA (Prostate Ca); CA-125 (Epithelial ovarian Ca); CEA (Colorectal Ca); CA 19-9 (Pancreatic Ca); Calcitonin (Medullary thyroid Ca). "
            "FLUID BIOCHEMISTRY: SAAG (Serum Ascites Albumin Gradient) >=1.1 g/dL = Portal Hypertension (cirrhosis, heart failure); <1.1 g/dL = TB peritonitis, peritoneal carcinomatosis, nephrotic. CSF: Bacterial meningitis = glucose <40% serum, protein >1 g/L, PMNs; TB meningitis = low glucose, very high protein, lymphocytes, cobweb coagulum; Viral = normal glucose, mild protein, lymphocytes."
        ),
    },
    {
        "id": "ng-3rd-haem-anaemias-haemoglobinopathies",
        "title": "Haematology I: Anaemias, Nigerian Haemoglobinopathies (SCD/Thalassaemia) & Haemolysis",
        "source_citation": "Hoffbrand's Essential Haematology / 3rd MB Haematology & Blood Transfusion",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_npmcn", "mdcn_medical"],
        "subject": "Haematology",
        "subtopic": "Microcytic/Macrocytic/Haemolytic Anaemias, Sickle Cell Lab Diagnosis & G6PD",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Nigeria (~25% HbAS carrier rate), NEVER rely on a solubility/sickling test alone to distinguish HbAS trait from HbSS disease—ALWAYS perform Haemoglobin Electrophoresis (cellulose acetate pH 8.4) or HPLC!",
        "content": (
            "ANAEMIA CLASSIFICATION BY MCV & RETICULOCYTE COUNT: "
            "- Microcytic Hypochromic (MCV <80 fL): (1) Iron Deficiency Anaemia (IDA): ↓Ferritin (<15 µg/L — most specific!), ↓Serum iron, ↑TIBC, ↓Transferrin saturation (<16%), ↑RDW, pencil cells; (2) Anaemia of Chronic Disease (hepcidin-mediated): ↑Ferritin, ↓Iron, ↓TIBC; (3) β-Thalassaemia Trait: Mentzer Index (MCV/RBC <13), normal/↑Ferritin, target cells, ↑HbA2 (>3.5%); (4) Sideroblastic Anaemia (ringed sideroblasts, ↑iron/ferritin; INH/lead). "
            "- Macrocytic (MCV >100 fL): Megaloblastic (Vitamin B12 or Folate deficiency -> oval macrocytes, hypersegmented neutrophils >=6 lobes, pancytopenia, ↑LDH/unconjugated bilirubin from ineffective erythropoiesis; B12 deficiency causes ↑Methylmalonic Acid + subacute combined degeneration of dorsal columns & corticospinal tracts!) vs Non-Megaloblastic (Alcohol, Liver disease, Hypothyroidism, Reticulocytosis). "
            "HAEMOLYTIC ANAEMIAS (↑Reticulocytes, ↑Indirect Bilirubin, ↑LDH, ↓Haptoglobin): "
            "- Sickle Cell Disease (HbSS — β6 Glu->Val): Peripheral film shows irreversible sickle cells (drepanocytes), target cells, polychromasia, Howell-Jolly bodies (autosplenectomy). Confirmatory diagnosis: Alkaline Cellulose Acetate Hb Electrophoresis (at pH 8.4: HbS migrates slower than HbA; 'A F S C' from anode to cathode!) or HPLC. "
            "- G6PD Deficiency (X-linked recessive; very common in Nigeria!): Acute intravascular haemolysis 24–72h after oxidant triggers (Camphor/naphthalene, Mentholatum, Primaquine, Dapsone, Sulphonamides, Fava beans, infection) -> Bite cells & Heinz bodies (supravital stain). Assay G6PD 6–8 weeks AFTER acute crisis (reticulocytes have falsely normal G6PD!). "
            "- Autoimmune Haemolytic Anaemia (AIHA): Positive Direct Antiglobulin Test (DAT / Coombs test); Warm IgG (SLE, CLL, Methyldopa -> steroids) vs Cold IgM (Mycoplasma, EBV)."
        ),
    },
    {
        "id": "ng-3rd-haem-coagulation-leukaemia-transfusion",
        "title": "Haematology II: Coagulation (DIC/Haemophilia/TTP), Leukaemias & Blood Transfusion Medicine",
        "source_citation": "Hoffbrand's Essential Haematology / Nigerian National Blood Transfusion Service (NBTS)",
        "exam_tracks": ["mbbs", "primaries", "mdcn"],
        "sub_tracks": ["mbbs_3rd", "primary_wacp", "primary_npmcn", "mdcn_medical"],
        "subject": "Haematology",
        "subtopic": "Coagulation Disorders, DIC, TTP vs ITP, Leukaemias & Safe Blood Transfusion",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "In Thrombotic Thrombocytopenic Purpura (TTP — ADAMTS13 deficiency, schistocytes, fever, AKI, neuro signs), Platelet transfusion is CONTRAINDICATED ('adds fuel to the fire')—start Urgent Plasma Exchange (Plasmapheresis) immediately!",
        "content": (
            "BLEEDING & COAGULATION DISORDERS: "
            "- Platelet / Mucocutaneous bleeding (petechiae, purpura, epistaxis, prolonged Bleeding Time): ITP (isolated thrombocytopenia, normal smear/marrow megakaryocytes -> Steroids/IVIG), vWD (autosomal dominant; ↑Bleeding Time + ↑aPTT -> Desmopressin DDAVP / vWF concentrate), TTP (Pentad: FAT RN — Fever, MAHA Anaemia with schistocytes, Thrombocytopenia, Renal failure, Neurologic signs -> Urgent Plasmapheresis, NO platelets!). "
            "- Coagulation Factor / Deep tissue & haemarthrosis bleeding: Haemophilia A (Factor VIII deficiency, X-linked recessive) & Haemophilia B (Factor IX) -> ISOLATED PROLONGED aPTT (corrects on 50:50 mixing study!), normal PT & Bleeding Time -> Factor VIII/IX concentrate or Cryoprecipitate (for VIII). "
            "- DIC (Sepsis, Abruptio placentae, Amniotic fluid embolism, APML, Snakebite): ↓Platelets, ↑PT, ↑aPTT, ↓Fibrinogen, markedly ↑D-dimer/FDPs, schistocytes -> Treat underlying cause + FFP, Cryoprecipitate (if fibrinogen <1.5 g/L), Platelets, RBCs! "
            "LEUKAEMIAS & LYMPHOMAS: ALL (children, lymphoblasts TdT+, mediastinal mass in T-ALL); AML (adults, myeloblasts, MPO+, Auer rods; M3 APML t(15;17) -> ATRA); CML (t(9;22) BCR-ABL, massive splenomegaly, basophilia, low LAP score -> Imatinib); CLL (elderly, smudge cells, CD5/CD19/CD23+); Hodgkin Lymphoma (bimodal, Reed-Sternberg 'owl-eye' CD15+/CD30+ cells, Pel-Ebstein fever, painless cervical nodes -> ABVD). "
            "BLOOD TRANSFUSION MEDICINE (NBTS Nigeria): Mandatory TTI screening on every unit: HIV 1&2, HBsAg, HCV, Syphilis (VDRL). Universal RBC donor = O Rh-negative; Universal Plasma donor = AB. Compatibility: Major crossmatch (donor RBCs + recipient serum). Store RBCs at 2–6°C (complete transfusion within 4 hours); Platelets at 20–24°C with continuous agitation. Acute Haemolytic Transfusion Reaction (ABO incompatibility — Type II) -> STOP immediately, 0.9% NaCl, return bag + blood/urine to blood bank. TRALI (non-cardiogenic pulmonary oedema <6h) vs TACO (volume overload -> Frusemide)."
        ),
    },
    {
        "id": "ng-3rd-morbid-general-histopathology",
        "title": "Morbid Anatomy I: General Pathology, Cell Adaptation, Granulomas, Haemodynamics & Neoplasia",
        "source_citation": "Robbins & Cotran Pathologic Basis of Disease / 3rd MB Morbid Anatomy",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_3rd", "primary_wacs", "primary_wacp", "primary_npmcn"],
        "subject": "Morbid Anatomy",
        "subtopic": "Cellular Adaptation, Inflammation, Granulomas, Thrombosis & Neoplasia",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "3rd MB Morbid Anatomy favourite: Barrett's oesophagus = Columnar Metaplasia (squamous -> intestinal columnar with goblet cells) predisposing to Oesophageal Adenocarcinoma; TB granuloma = Caseating Epithelioid cells + Langhans multinucleated giant cells + rim of lymphocytes!",
        "content": (
            "CELLULAR ADAPTATION: Hypertrophy (↑cell size — LVH, pregnant uterus), Hyperplasia (↑cell number — BPH, endometrial), Atrophy (↓size/number — disuse/ischaemia), Metaplasia (reversible replacement of one mature cell type by another — Barrett's oesophagus, smoker's respiratory squamous metaplasia), Dysplasia (disordered growth/pleomorphism — premalignant, e.g., CIN I–III). "
            "INFLAMMATION & HEALING: Acute inflammation (Neutrophils first 24h; vascular dilatation via Histamine/NO/PGs -> endothelial contraction -> margination, rolling [Selectins], adhesion [Integrins], transmigration [PECAM-1], chemotaxis [C5a, LTB4, IL-8]). Chronic inflammation (Macrophages, Lymphocytes, Plasma cells). Granulomatous inflammation: Caseating (TB, Histoplasmosis) vs Non-Caseating (Sarcoidosis, Crohn's, Foreign body, Leprosy). Wound healing: Primary intention (clean sutured) vs Secondary intention (myofibroblast contraction, granulation tissue); Type III collagen initially replaced by stronger Type I collagen (Vit C, Zinc, Copper needed!). Keloid (extends BEYOND original wound margins; common in Africans!) vs Hypertrophic scar (stays within margins). "
            "HAEMODYNAMIC DISORDERS: Virchow's Triad for Thrombosis (Endothelial injury, Stasis/turbulence, Hypercoagulability); Lines of Zahn distinguish antemortem thrombus from postmortem clot! Red (haemorrhagic) infarcts = loose/dual-supply tissues (Lung, Intestine, Testis); White (anaemic) infarcts = solid end-arterial organs (Heart, Kidney, Spleen). "
            "NEOPLASIA: Benign (well-differentiated, encapsulated, slow, NO metastasis) vs Malignant (anaplasia, high N:C ratio, abnormal mitoses, invasion, METASTASIS — single definitive hallmark of malignancy!). Carcinomas spread primarily via LYMPHATICS; Sarcomas primarily HAEMATOGENOUSLY (exceptions: Renal Cell, HCC, Follicular Thyroid, Choriocarcinoma spread haematogenously!). Staging (TNM) is MORE prognostically important than Grading!"
        ),
    },
    {
        "id": "ng-3rd-morbid-systemic-autopsy-forensic",
        "title": "Morbid Anatomy II: Systemic Organ Pathology & Nigerian Forensic Pathology (Autopsy & Thanatology)",
        "source_citation": "Robbins Pathologic Basis of Disease / Knight's Forensic Pathology / 3rd MB Morbid Anatomy",
        "exam_tracks": ["mbbs", "primaries"],
        "sub_tracks": ["mbbs_3rd", "primary_wacs", "primary_wacp", "primary_npmcn"],
        "subject": "Morbid Anatomy",
        "subtopic": "Systemic Histopathology (RHD, TB, Renal, Tumours) & Forensic Pathology/Autopsy",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "Nigerian 3rd MB Morbid Anatomy includes Forensic Pathology: Memorize Post-Mortem Changes (Algor cooling ~1°C/hr, Livor mortis/hypostasis starts 1–2h & fixes at 6–12h, Rigor mortis starts 2–4h jaw/neck -> full 12h -> fades 24–36h) and Entry vs Exit Gunshot Wounds!",
        "content": (
            "SYSTEMIC HISTOPATHOLOGY CLASSICS: "
            "- Heart: Rheumatic carditis = Aschoff bodies (fibrinoid necrosis + Anitschkow caterpillar macrophages) & MacCallum plaques in left atrium. MI Days 4–7 = highest rupture risk. "
            "- Lung: Primary TB = Ghon focus (subpleural mid/lower lobe) + hilar lymphadenopathy (= Ghon complex); Secondary TB = apical cavitation. Small Cell Lung Ca (central, smokers, neuroendocrine -> SIADH/Cushing's); Adenocarcinoma (peripheral, non-smokers). "
            "- Liver & GI: Mallory-Denk hyaline bodies (alcoholic hepatitis); Ground-glass hepatocytes (chronic HBV); Signet-ring cells (diffuse gastric cancer / Krukenberg ovarian metastasis); Reed-Sternberg cells (Hodgkin). "
            "- Kidney: Kimmelstiel-Wilson nodular glomerulosclerosis (Diabetic nephropathy); Subepithelial 'humps' (Post-Strep GN); Wire-loop lesions (Lupus nephritis); Crescents (Rapidly Progressive GN). "
            "FORENSIC PATHOLOGY (NIGERIAN CORONER'S ACT): "
            "- Mandatory Coroner's (Medicolegal) Autopsy: Sudden unexplained death, violent/accidental/homicidal/suicidal death, death in police custody/prison, perioperative death within 24h of anaesthesia/surgery, poisoning/industrial death. "
            "- Post-Mortem Changes (Estimating Time Since Death): Algor mortis (cooling ~1°C/hr depending on ambient temp); Livor mortis / Hypostasis (purplish pooling in dependent areas starting 1–2h, blanchable <6h, FIXED 8–12h; cherry-red = CO/Cyanide poisoning!); Rigor mortis (ATP depletion -> starts 2–4h in small muscles/eyelids/jaw, complete 12h, passes off 24–36h with putrefaction); Putrefaction (greenish discolouration of RIGHT ILIAC FOSSA first at 24–36h due to caecal bacteria!). "
            "- Gunshot Wounds: Entrance wound = smaller, circular, INVERTED edges, abrasion collar (+ soot/tattooing if close range); Exit wound = larger, irregular/stellate, EVERTED edges, NO abrasion collar or soot. Incised wound (sharp weapon, clean edges, no tissue bridging) vs Laceration (blunt trauma, ragged bruised edges WITH tissue bridging!)."
        ),
    },
    {
        "id": "ng-mdcn-basic-medical-sciences-applied",
        "title": "MDCN Applied Basic Medical Sciences: High-Yield Clinical Anatomy, Physiology, Pathology & Pharmacology",
        "source_citation": "MDCN Assessment Exam Syllabus / Integrated Pre-Clinical Review",
        "exam_tracks": ["mdcn", "mbbs", "primaries"],
        "sub_tracks": ["mdcn_medical", "mbbs_2nd", "mbbs_3rd"],
        "subject": "Basic Medical Sciences",
        "subtopic": "Integrated Pre-Clinical Foundations Tested in MDCN CBT",
        "source_authority": "curated_note",
        "nigeria_vs_international_note": "MDCN CBT tests Basic Medical Sciences strictly through CLINICAL VIGNETTES—e.g., linking Spiral Groove Radial Nerve to wrist drop, Rifampicin CYP450 induction to Dolutegravir/OCP failure, Winter's Formula to DKA ABGs, and Starling Forces to oedema!",
        "content": (
            "APPLIED CLINICAL ANATOMY FOR MDCN: "
            "- Upper Limb: Surgical neck humerus -> Axillary nerve (deltoid/regimental badge); Spiral groove -> Radial nerve (wrist drop, triceps spared); Medial epicondyle -> Ulnar nerve (claw hand, Froment's sign); Carpal tunnel -> Median nerve (thenar wasting, lateral 3.5 digits). Erb's C5–C6 (Waiter's tip) vs Klumpke's C8–T1 (claw hand + Horner's). "
            "- Thorax & Abdomen: Triangle of Safety (5th ICS mid-axillary, superior rib border avoiding subcostal VAN bundle); Diaphragm T8 (IVC), T10 (Oesophagus+Vagi), T12 (Aorta+Thoracic duct); Indirect inguinal hernia = lateral to inferior epigastric vessels; Ureter passes UNDER uterine artery 2 cm lateral to cervix. "
            "- Neuroanatomy & Lower Limb: AComA = #1 berry aneurysm; PComA aneurysm = painful CN III with blown pupil; Common Peroneal nerve at fibular neck = foot drop; IM gluteal injection = upper outer quadrant to spare Sciatic nerve! "
            "APPLIED PHYSIOLOGY & BIOCHEMISTRY: Oxy-Hb curve shifts RIGHT with ↑CO2, ↑H+, ↑Temp, ↑2,3-BPG (unloads O2); Winter's Formula Expected PaCO2 = 1.5(HCO3-) + 8 ± 2; ADH acts on collecting duct V2 receptors (Aquaporin-2); PTH ↑Ca2+ & ↓PO4; Thiamine (B1) before Glucose prevents Wernicke's; Niacin (B3) deficiency = Pellagra 4Ds; Competitive inhibition ↑Km with unchanged Vmax. "
            "APPLIED PATHOLOGY & PHARMACOLOGY: Hypersensitivity Types I (IgE anaphylaxis), II (ABO transfusion), III (SLE/APSGN), IV (TB Mantoux); Caseous necrosis = TB; MI rupture risk highest Days 4–7; S. haematobium = Bladder SCC; Rifampicin induces CYP450/UGT -> double DTG to 50 mg BD; Emergency Antidotes: Paracetamol -> NAC, Organophosphate ('Sniper') -> Atropine + 2-PAM, Opioids -> Naloxone, MgSO4 -> 10% Calcium Gluconate."
        ),
    },
    {
        "id": "ng-dental-restorative-endodontics-prosthodontics",
        "title": "Restorative Dentistry (MDCN Dental): Caries, Endodontics, Dental Materials, Periodontology & Prosthodontics",
        "source_citation": "MDCN Dental Assessment Curriculum / Sturdevant's Operative Dentistry / Cohen's Pathways of the Pulp",
        "exam_tracks": ["mdcn"],
        "sub_tracks": ["mdcn_dental"],
        "subject": "Restorative Dentistry",
        "subtopic": "Black's Caries Classification, Endodontics, Dental Materials, Periodontology & Kennedy Prosthodontics",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "MDCN Dental CBT classics: Glass Ionomer Cement (GIC) chemically bonds to enamel/dentine AND releases fluoride (ideal for ART & cervical lesions); Reversible vs Irreversible Pulpitis dictates restoration vs Root Canal Therapy (RCT)!",
        "content": (
            "OPERATIVE DENTISTRY & CARIES (G.V. Black's Classification): "
            "- Class I: Pit & fissure cavities (occlusal surfaces of molars/premolars, palatal pits of maxillary incisors). "
            "- Class II: Proximal surfaces of POSTERIOR teeth (molars/premolars). "
            "- Class III: Proximal surfaces of ANTERIOR teeth NOT involving incisal angle. "
            "- Class IV: Proximal surfaces of anterior teeth INVOLVING the incisal angle. "
            "- Class V: Gingival third of facial/lingual surfaces (cervical caries/abfraction). "
            "- Class VI: Incisal edges of anterior teeth or cusp tips of posterior teeth. "
            "DENTAL MATERIALS: Composite resin (etch-and-rinse 37% phosphoric acid -> micromechanical bond; polymerization shrinkage); Glass Ionomer Cement (GIC — chemical adhesion via carboxyl-calcium chelation + sustained FLUORIDE release -> gold standard for Atraumatic Restorative Treatment [ART] & Class V!); Amalgam (high compressive strength, corrosion self-sealing; requires mechanical retention undercuts); Calcium Hydroxide / MTA (direct pulp capping & apexification -> induces reparative dentine bridge). "
            "ENDODONTICS: Reversible Pulpitis (sharp fleeting pain to cold/sweet resolving immediately on removal -> remove caries + sedative ZOE/restoration) vs Irreversible Pulpitis (spontaneous lingering throbbing pain >30s, worse lying down/at night, thermal pain -> Root Canal Therapy [RCT] or extraction). RCT essentials: Rubber dam isolation (mandatory safety!), working length 0.5–1 mm short of radiographic apex, Sodium Hypochlorite (NaOCl 2.5–5.25%) irrigation (dissolves necrotic tissue + antimicrobial; watch NaOCl extrusion accident!), EDTA removes smear layer, Calcium hydroxide intracanal medicament, Gutta-percha + sealer obturation. "
            "PERIODONTOLOGY & PROSTHODONTICS: Chronic Gingivitis (bleeding on probing, NO alveolar bone/attachment loss -> reversible with oral hygiene + scaling) vs Periodontitis (clinical attachment loss, pockets >=4 mm, radiographic bone loss, mobility -> scaling & root planing + surgery). Acute Necrotizing Ulcerative Gingivitis (ANUG — punched-out necrotic papillae, fetor oris, pain, Fusobacterium/Spirochaetes -> debridement + Oral Metronidazole 400 mg TDS x 5d + Chlorhexidine!). "
            "Kennedy Classification of Partially Edentulous Arches: Class I (bilateral free-end edentulous saddles posterior to remaining teeth), Class II (unilateral free-end posterior saddle), Class III (unilateral bounded saddle with teeth anterior & posterior), Class IV (single bilateral edentulous space crossing the midline anterior to remaining teeth — has NO modification spaces!)."
        ),
    },
    {
        "id": "ng-dental-child-health-paedodontics-ortho",
        "title": "Child Dental Health (MDCN Dental): Paedodontics, Dental Trauma, Orthodontics & Preventive Dentistry",
        "source_citation": "MDCN Dental Assessment Curriculum / McDonald & Avery Paedodontics / Proffit Orthodontics",
        "exam_tracks": ["mdcn"],
        "sub_tracks": ["mdcn_dental"],
        "subject": "Child Dental Health",
        "subtopic": "Tooth Eruption, Pulpotomy, Avulsion Trauma, Angle's Orthodontics, Cleft Lip/Palate & Fluoride",
        "source_authority": "west_african_text",
        "nigeria_vs_international_note": "CRITICAL MDCN Dental Safety Rule: An avulsed PERMANENT tooth should be handled by the CROWN only, stored in cold milk/HBSS/saliva, and REPLANTED IMMEDIATELY (best <30 min); an avulsed PRIMARY (milk) tooth must NEVER be replanted (risk of damaging the underlying permanent successor bud)!",
        "content": (
            "TOOTH ERUPTION CHRONOLOGY: "
            "- Primary (Deciduous — 20 teeth): First to erupt = Mandibular Central Incisor (6–8 months); all 20 erupted by 24–30 months. "
            "- Permanent (32 teeth): First to erupt = First Permanent Molar ('6-year molar') & Mandibular Central Incisor at 6 years; Maxillary Canine erupts late (11–12y -> commonly impacted); Third molars (17–21y). "
            "PAEDIATRIC CARIES & PULP THERAPY: Early Childhood Caries (ECC / Nursing Bottle Caries) classically affects maxillary anterior incisors & first molars while SPARING mandibular incisors (protected by tongue & submandibular saliva!). Vital primary molar with carious pulp exposure (no furcation radiolucency/mobility) -> Pulpotomy (remove coronal pulp only; dress radicular stumps with Ferric Sulfate, MTA, or Formocresol + Stainless Steel Crown). Necrotic/abscessed primary molar -> Pulpectomy (resorbable ZOE/Vitapex paste — NEVER gutta-percha!) or Extraction + Space Maintainer (Band-and-Loop for single premature primary molar loss!). "
            "PAEDIATRIC DENTAL TRAUMA: "
            "- Avulsed PERMANENT tooth: Hold by CROWN (never touch root PDL cells!), gently rinse with saline/milk, replant immediately & apply flexible splint for 2 weeks + Tetanus check + Doxycycline/Amoxicillin + RCT (if closed apex, start within 7–10 days). Best storage media: HBSS > Cold Milk > Saliva/Saline (NEVER store dry or in tap water!). "
            "- Avulsed PRIMARY tooth: NEVER REPLANT (damages underlying permanent tooth germ -> Turner's hypoplasia!). "
            "ORTHODONTICS & CLEFT CARE: Angle's Classification (based on mesiobuccal cusp of maxillary 1st permanent molar relative to buccal groove of mandibular 1st permanent molar): Class I (normal molar relationship, crowding/spacing), Class II Div 1 (distocclusion, proclined upper incisors, ↑overjet — high incisor trauma risk!), Class II Div 2 (retroclined upper central incisors, deep overbite), Class III (mesiocclusion, reverse overjet/underbite). "
            "Cleft Lip & Palate Repair Timing: Cleft Lip = Rule of 10s (10 weeks old, 10 lbs / ~4.5 kg weight, Hb >=10 g/dL); Cleft Palate = 9–18 months (before speech development!). "
            "PREVENTIVE DENTISTRY: Optimal community water fluoride = 0.7–1.0 ppm (>1.5–2 ppm causes dental fluorosis/mottling); Pit & fissure sealants on newly erupted permanent molars; Tell-Show-Do behavioural management."
        ),
    },
]

NEW_MEQS = [
    {
        "id": "meq-3rd-chempath-liver-acidbase",
        "title": "3rd MB Chemical Pathology MEQ: Obstructive Jaundice & High Anion Gap Acidosis",
        "subject": "Chemical Pathology",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_3rd"],
        "vignette": "Patient A (58y man) has painless progressive jaundice, pale stools, dark tea-coloured urine, itching, Total Bilirubin 210 µmol/L (Conjugated 185), ALP 680 U/L (ref <130), GGT 420 U/L, ALT 65 U/L. Patient B (26y man) presents with pH 7.16, HCO3- 10 mmol/L, Na+ 138, Cl- 100, PaCO2 24 mmHg.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Classify Patient A's jaundice, explain why GGT was measured alongside ALP, and state the urinary bilirubin & urobilinogen findings.",
                "marking_points": [
                    {"id": "p1m1", "point": "Post-hepatic / Obstructive (Cholestatic) Jaundice (predominantly conjugated hyperbilirubinaemia + marked ALP/GGT rise)", "marks": 3, "keywords": ["obstructive", "post-hepatic", "cholestatic", "conjugated"]},
                    {"id": "p1m2", "point": "GGT confirms the elevated ALP is of hepatobiliary origin rather than bone/placental/intestinal origin", "marks": 2, "keywords": ["ggt", "bone", "hepatic", "biliary", "liver"]},
                    {"id": "p1m3", "point": "Urine: Bilirubin POSITIVE (dark water-soluble conjugated bilirubin) and Urobilinogen ABSENT/low (pale stools)", "marks": 3, "keywords": ["bilirubin", "positive", "urobilinogen", "absent", "pale"]}
                ],
                "model_answer": "Post-hepatic (Obstructive/Cholestatic) Jaundice (e.g., head of pancreas carcinoma or choledocholithiasis). Elevated GGT confirms the high ALP is hepatobiliary rather than osseous. Urine shows positive conjugated bilirubin (dark urine) with absent/markedly reduced urobilinogen (pale stools)."
            },
            {
                "id": "p2",
                "prompt": "(b) Calculate Patient B's Anion Gap and Expected PaCO2 (Winter's Formula), interpret his exact acid-base status, and list FOUR causes (MUDPILES).",
                "marking_points": [
                    {"id": "p2m1", "point": "Anion Gap = 138 - (100 + 10) = 28 mmol/L (Elevated -> High Anion Gap Metabolic Acidosis)", "marks": 3, "keywords": ["28", "high anion gap", "hagma"]},
                    {"id": "p2m2", "point": "Winter's Expected PaCO2 = 1.5(10) + 8 ± 2 = 23 ± 2 (21–25 mmHg); measured 24 mmHg -> Appropriate respiratory compensation", "marks": 3, "keywords": ["23", "21", "25", "appropriate", "compensated"]},
                    {"id": "p2m3", "point": "Causes (MUDPILES): DKA, Lactic acidosis, Uraemia/Renal failure, Salicylates, Methanol/Ethylene glycol", "marks": 2, "keywords": ["dka", "lactic", "uraemia", "salicylate", "methanol", "ethylene"]}
                ],
                "model_answer": "Anion Gap = 138 - (100 + 10) = 28 mmol/L (HAGMA). Winter's formula: Expected PaCO2 = 1.5(10) + 8 ± 2 = 21–25 mmHg; measured PaCO2 24 mmHg confirms appropriate respiratory compensation. Causes: DKA, Lactic acidosis, Uraemia, Salicylate/Methanol/Ethylene glycol toxicity."
            }
        ]
    },
    {
        "id": "meq-3rd-haem-dic-transfusion",
        "title": "3rd MB Haematology MEQ: Disseminated Intravascular Coagulation (DIC) & Transfusion Reaction",
        "subject": "Haematology",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_3rd"],
        "vignette": "A 30-year-old woman with severe abruptio placentae is oozing persistently from IV cannula sites. Labs: Hb 6.4 g/dL, Platelets 42 x 10^9/L, PT 24s (control 12s), aPTT 62s (control 30s), Fibrinogen 0.8 g/L, markedly elevated D-dimer, and schistocytes on peripheral smear.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) State the haematological diagnosis, explain the pathogenesis of the schistocytes and abnormal clotting profile, and outline definitive + blood-component management.",
                "marking_points": [
                    {"id": "p1m1", "point": "Diagnosis: Acute Disseminated Intravascular Coagulation (DIC) secondary to Abruptio Placentae", "marks": 2, "keywords": ["dic", "disseminated intravascular"]},
                    {"id": "p1m2", "point": "Widespread tissue-factor activation consumes platelets, fibrinogen & clotting factors (↑PT/↑aPTT/↓fibrinogen) while microthrombi shear RBCs into schistocytes (MAHA) + secondary fibrinolysis (↑D-dimer)", "marks": 3, "keywords": ["consum", "fibrin", "microthromb", "shear", "fibrinolysis", "d-dimer"]},
                    {"id": "p1m3", "point": "Management: Treat underlying cause (deliver/evacuate uterus) + Packed RBCs, Fresh Frozen Plasma (FFP), Cryoprecipitate (for fibrinogen <1.5 g/L), and Platelets", "marks": 3, "keywords": ["underlying", "ffp", "cryoprecipitate", "platelet", "packed"]}
                ],
                "model_answer": "Acute DIC secondary to abruptio placentae. Massive tissue-factor release causes widespread microvascular fibrin thrombosis (shearing RBCs -> schistocytes), consumption of platelets & clotting factors (↑PT, ↑aPTT, ↓fibrinogen), and secondary fibrinolysis (↑D-dimer). Treatment: Urgent obstetric evacuation/delivery + supportive blood products (Packed RBCs, FFP, Cryoprecipitate for fibrinogen <1.5 g/L, Platelets)."
            },
            {
                "id": "p2",
                "prompt": "(b) Ten minutes after starting blood transfusion she develops fever, rigors, loin pain, dark urine, and BP 80/50 mmHg. Name the complication, its immunological type, and FOUR immediate bedside steps.",
                "marking_points": [
                    {"id": "p2m1", "point": "Acute Haemolytic Transfusion Reaction (ABO incompatibility — Type II IgM complement-mediated hypersensitivity)", "marks": 3, "keywords": ["haemolytic", "hemolytic", "abo", "type ii", "type 2"]},
                    {"id": "p2m2", "point": "Immediate steps: (1) STOP transfusion immediately, (2) Maintain IV line with 0.9% NaCl (new tubing) & resuscitate/protect kidneys (UO >=1 mL/kg/hr), (3) Re-verify patient/bag labels, (4) Return remaining bag + post-tx blood (DAT/Coombs) & urine to blood bank", "marks": 4, "keywords": ["stop", "saline", "label", "blood bank", "bag", "coombs", "dat"]}
                ],
                "model_answer": "Acute Haemolytic Transfusion Reaction (ABO incompatibility — Type II hypersensitivity). Immediate steps: (1) STOP transfusion immediately; (2) Keep vein open with 0.9% Normal Saline via fresh giving set & resuscitate to prevent AKI; (3) Re-check all patient & unit labels; (4) Send blood bag + post-transfusion blood (Direct Coombs/DAT, repeat crossmatch) and urine (haemoglobinuria) to blood bank."
            }
        ]
    },
    {
        "id": "meq-3rd-morbid-granuloma-neoplasia",
        "title": "3rd MB Morbid Anatomy MEQ: Granulomatous Inflammation, Neoplasia & Forensic Pathology",
        "subject": "Morbid Anatomy",
        "exam_tracks": ["mbbs"],
        "sub_tracks": ["mbbs_3rd"],
        "vignette": "Part 1: Cervical lymph node biopsy from a 24-year-old Nigerian shows central pink amorphous acellular debris surrounded by epithelioid cells, multinucleated giant cells with horseshoe-arranged nuclei, and lymphocytes. Part 2: A medicolegal autopsy is ordered on an unidentified RTA/gunshot victim.",
        "parts": [
            {
                "id": "p1",
                "prompt": "(a) Identify the pathological lesion, the exact necrosis & giant cell type, the immunological mechanism (Gell & Coombs), and TWO stains used to confirm the organism.",
                "marking_points": [
                    {"id": "p1m1", "point": "Tuberculous Granuloma (Caseating Granulomatous Inflammation)", "marks": 2, "keywords": ["granuloma", "tubercul", "caseating", "caseous"]},
                    {"id": "p1m2", "point": "Caseous necrosis + Langhans multinucleated giant cells; Type IV (Delayed T-cell / IFN-gamma mediated) Hypersensitivity", "marks": 3, "keywords": ["langhans", "type iv", "type 4", "t-cell", "delayed"]},
                    {"id": "p1m3", "point": "Ziehl-Neelsen (ZN) acid-fast stain and Auramine-Rhodamine fluorescent stain", "marks": 2, "keywords": ["ziehl", "zn", "auramine", "acid-fast"]}
                ],
                "model_answer": "Caseating Tuberculous Granuloma featuring central caseous necrosis, epithelioid histiocytes, and Langhans multinucleated giant cells driven by Type IV (delayed T-cell / Th1 IFN-gamma) hypersensitivity. Confirm with Ziehl-Neelsen (ZN) or Auramine-Rhodamine stain."
            },
            {
                "id": "p2",
                "prompt": "(b) Contrast an Entrance vs Exit gunshot wound AND explain what greenish discolouration of the right iliac fossa signifies on autopsy.",
                "marking_points": [
                    {"id": "p2m1", "point": "Entrance wound: smaller, circular, INVERTED margins, abrasion collar (+/- soot/tattooing); Exit wound: larger, irregular/stellate, EVERTED margins, NO abrasion collar/soot", "marks": 4, "keywords": ["inverted", "abrasion", "everted", "larger", "soot"]},
                    {"id": "p2m2", "point": "Greenish right iliac fossa discolouration = early Putrefaction (typically 24–36h post-mortem; sulfhaemoglobin formed by caecal bacteria)", "marks": 3, "keywords": ["putrefaction", "24", "36", "caecum", "cecum", "bacteria"]}
                ],
                "model_answer": "Entrance wound is smaller, round with inverted edges and an abrasion collar (plus soot/tattooing at close range), whereas Exit wound is larger, irregular with everted edges and no abrasion collar. Greenish discolouration of the right iliac fossa is the earliest external sign of putrefaction (~24–36h post-mortem) caused by caecal bacterial H2S forming sulfhaemoglobin."
            }
        ]
    }
]

NEW_OSCE = [
    {
        "id": "osce-dental-ludwigs-angina-emergency",
        "title": "Dental Emergency OSCE: Ludwig's Angina & Odontogenic Airway Obstruction",
        "subject": "Oral Surgery & Pathology",
        "station_type": "Emergency & Data",
        "difficulty": "hard",
        "ai_role": "MDCN Dental Examiner",
        "exam_tracks": ["mdcn", "mbbs"],
        "sub_tracks": ["mdcn_dental", "mdcn_medical", "mbbs_final"],
        "time_limit_sec": 300,
        "candidate_instructions": "A 34-year-old man with a neglected lower second molar toothache for 5 days presents with bilateral brawny 'woody' submandibular swelling, an elevated tongue protruding from the mouth, drooling, trismus, fever 39.0 °C, and early inspiratory stridor. Manage this acute maxillofacial emergency before the MDCN Dental Examiner. (5 minutes)",
        "vital_signs": {"Temp": "39.0 °C", "PR": "122 bpm", "RR": "26 (Early Stridor)", "SpO2": "92% RA"},
        "opening_prompt": "Doctor, this patient has bilateral woody submandibular swelling, an elevated tongue, drooling, and early stridor after a lower molar infection. State your diagnosis, the anatomical spaces involved, and your SINGLE MOST URGENT first priority!",
        "ai_persona_prompt": "You are a Senior MDCN Oral & Maxillofacial Surgery Examiner. Probe cleanly on: (1) Diagnosis: Ludwig's Angina (rapidly spreading bilateral cellulitis of Submandibular, Sublingual, and Submental fascial spaces — usually from mandibular 2nd/3rd molar roots below the mylohyoid line!). (2) #1 Priority: SECURE THE AIRWAY IMMEDIATELY (call anaesthetist/ENT for awake fibreoptic nasal intubation or emergency tracheostomy — NEVER lay patient flat or sedate/paralyse blindly!). (3) High-dose empirical IV antibiotics covering aerobes + anaerobes (IV Co-amoxiclav or IV Ceftriaxone + IV Metronidazole) + IV Dexamethasone (reduces airway oedema) + IV hydration. (4) Surgical decompression/drainage (bilateral submandibular incisions) + extraction of the offending mandibular molar once airway is secured.",
        "script_cues": [
            {"triggers": ["ludwig", "submandibular", "sublingual", "submental", "airway", "intubat", "tracheostomy", "awake"], "response": "Spot on—Ludwig's Angina involving bilateral submandibular, sublingual, and submental spaces, and securing the airway FIRST (awake fibreoptic intubation or tracheostomy, sitting upright)! Now give me your exact IV antibiotics, adjuncts, and definitive surgical treatment."},
            {"triggers": ["ceftriaxone", "co-amoxiclav", "metronidazole", "dexamethasone", "decompression", "drain", "extract", "molar"], "response": "Outstanding—IV broad-spectrum aerobic + anaerobic antibiotics (Ceftriaxone/Co-amoxiclav + Metronidazole), IV Dexamethasone, bilateral decompression drainage, and extraction of the offending molar!"}
        ],
        "rubric_checklist": [
            {"id": "ld1", "domain": "Diagnosis & Spaces", "criterion": "Diagnosed Ludwig's Angina involving bilateral submandibular, sublingual, and submental spaces (from lower 2nd/3rd molar)", "points": 3, "keywords": ["ludwig", "submandibular", "sublingual", "submental", "molar"]},
            {"id": "ld2", "domain": "Airway First Priority", "criterion": "Prioritized IMMEDIATE airway protection (upright posture, call anaesthetist/ENT for awake fibreoptic intubation or tracheostomy; NO blind supine sedation)", "points": 4, "keywords": ["airway", "fibreoptic", "fiberoptic", "tracheostomy", "intubat", "upright"]},
            {"id": "ld3", "domain": "Empirical IV Antibiotics & Adjuncts", "criterion": "Started IV Ceftriaxone or Co-amoxiclav + IV Metronidazole, IV fluids, and IV Dexamethasone for airway oedema", "points": 3, "keywords": ["ceftriaxone", "co-amoxiclav", "metronidazole", "dexamethasone", "iv"]},
            {"id": "ld4", "domain": "Surgical Decompression & Source Control", "criterion": "Planned surgical decompression/incision & drainage plus extraction of the causative lower molar once airway is safe", "points": 2, "keywords": ["drain", "decompress", "incision", "extract"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_airway", "description": "CRITICAL SAFETY RULE: Must secure the airway FIRST (awake fibreoptic intubation or tracheostomy) before surgical drainage or supine sedation", "fail_if_missing": True, "required_keywords": ["airway", "intubat", "tracheostomy"]}
        ],
        "model_summary": "Ludwig's Angina (bilateral submandibular, sublingual & submental cellulitis from lower 2nd/3rd molar) -> #1 Priority: Secure Airway FIRST (sit upright, awake fibreoptic nasal intubation or emergency tracheostomy) -> IV Ceftriaxone/Co-amoxiclav + IV Metronidazole + IV Dexamethasone + fluids -> Surgical decompression drainage & extract offending molar."
    },
    {
        "id": "osce-dental-avulsed-tooth-child",
        "title": "Child Dental Health Counseling: Avulsed Permanent Tooth Emergency",
        "subject": "Child Dental Health",
        "station_type": "Counseling & Ethics",
        "difficulty": "foundation",
        "ai_role": "Standardized Mother",
        "exam_tracks": ["mdcn"],
        "sub_tracks": ["mdcn_dental"],
        "time_limit_sec": 300,
        "candidate_instructions": "Mrs. Kemi Adeyemi phones/rushes into the Dental Clinic 15 minutes after her 9-year-old son fell at school and completely knocked out his upper permanent front tooth (maxillary central incisor). She is holding the tooth wrapped in tissue paper. Counsel her urgently on handling, storage medium, immediate replantation, splinting, follow-up, and contrast with a primary (milk) tooth. (5 minutes)",
        "vital_signs": {"Child Age": "9 years (Permanent Incisor)", "Extra-oral time": "15 minutes"},
        "opening_prompt": "Doctor, please help! My 9-year-old son just fell on the playground and knocked out his permanent front tooth completely! I wrapped it in dry tissue paper—should I scrub the dirt off the root?",
        "ai_persona_prompt": "You are Mrs. Kemi Adeyemi, anxious mother of a 9-year-old boy. You are about to scrub the root and keep it dry in tissue. Respond with immense relief when the doctor urgently tells you: (1) NEVER touch or scrub the root—hold ONLY by the CROWN! (2) Remove from dry tissue immediately—gently rinse in cold milk or saline (not tap water scrub) and either replant straight back into the socket gently and bite on gauze, OR store immediately in COLD MILK (or HBSS/saliva) and come straight in (<30–60 min)! (3) Explain clinic care: flexible splint for 2 weeks, tetanus check, antibiotics/soft diet/chlorhexidine mouthwash, and endodontic follow-up. (4) Ask: 'What if it had been my 4-year-old daughter's baby tooth?' -> Expect doctor to say NEVER replant an avulsed primary (milk) tooth!",
        "script_cues": [
            {"triggers": ["crown", "do not scrub", "never scrub", "milk", "saline", "hbss", "replant"], "response": "Thank goodness I asked! I will hold it ONLY by the crown, drop it straight into cold milk (or replant gently), and rush in now! What will you do at the clinic, and what if this happened to my 4-year-old's baby milk tooth?"},
            {"triggers": ["splint", "2 week", "tetanus", "antibiotic", "never replant", "primary", "milk tooth", "baby tooth", "permanent bud"], "response": "That is crystal clear doctor—flexible splint for 2 weeks, tetanus check, soft diet, and NEVER replant an avulsed baby tooth because it can damage the growing permanent tooth underneath!"}
        ],
        "rubric_checklist": [
            {"id": "dt1", "domain": "Tooth Handling (PDL Preservation)", "criterion": "Instructed to hold ONLY by the CROWN and NEVER scrub or scrape the root surface (preserves periodontal ligament cells)", "points": 3, "keywords": ["crown", "scrub", "root", "pdl", "ligament"]},
            {"id": "dt2", "domain": "Storage Medium & Immediate Replantation", "criterion": "Removed from dry tissue -> replant immediately (<30 min) OR store in Cold Milk / HBSS / Saliva (avoid dry/tap water)", "points": 3, "keywords": ["milk", "hbss", "saliva", "replant", "30", "dry"]},
            {"id": "dt3", "domain": "Clinic Treatment & Follow-up", "criterion": "Explained flexible splint (~2 weeks), tetanus vaccination check, antibiotics, soft diet, Chlorhexidine rinse, and endodontic monitoring", "points": 3, "keywords": ["splint", "2 week", "tetanus", "antibiotic", "soft diet", "root canal", "endodont"]},
            {"id": "dt4", "domain": "Primary vs Permanent Tooth Rule", "criterion": "Stated clearly that an avulsed PRIMARY (baby/milk) tooth must NEVER be replanted (risk of injuring permanent tooth bud)", "points": 3, "keywords": ["never replant", "primary", "baby", "milk tooth", "successor", "bud"]}
        ],
        "critical_safety_flags": [
            {"id": "sf_milk_crown", "description": "Must instruct holding by CROWN only (never scrub root) and immediate replantation or storage in Cold Milk/HBSS", "fail_if_missing": True, "required_keywords": ["crown", "milk", "replant"]},
            {"id": "sf_no_primary_replant", "description": "Must NOT advise replanting an avulsed primary (baby) tooth", "fail_if_missing": False, "forbidden_keywords": ["replant the baby tooth", "replant primary tooth"]}
        ],
        "model_summary": "Hold permanent tooth by CROWN ONLY (never scrub root!) -> Gently rinse with saline/milk -> Replant immediately (<30 min) or transport in COLD MILK / HBSS (never dry tissue!) -> Clinic: Flexible splint x 2 wks, check tetanus, antibiotics, soft diet, chlorhexidine & endodontic follow-up -> NEVER replant an avulsed PRIMARY (baby) tooth!"
    }
]


def main() -> None:
    # 1. Merge 9 new monographs -> 61 total
    kg_path = SEED_DIR / "knowledge_guidelines.json"
    kg = json.loads(kg_path.read_text(encoding="utf-8"))
    kg_map = {d["id"]: d for d in kg}
    for d in NEW_MONOGRAPHS:
        kg_map[d["id"]] = d
    kg_merged = list(kg_map.values())
    kg_path.write_text(json.dumps(kg_merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Monographs updated: {len(kg_merged)}")

    # 2. Merge 3 new 3rd MB MEQs -> 15 total
    meq_path = SEED_DIR / "meq_cases.json"
    meq = json.loads(meq_path.read_text(encoding="utf-8"))
    meq_map = {m["id"]: m for m in meq}
    for m in NEW_MEQS:
        meq_map[m["id"]] = m
    meq_merged = list(meq_map.values())
    meq_path.write_text(json.dumps(meq_merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"MEQ cases updated: {len(meq_merged)}")

    # 3. Merge 2 new Dental OSCE stations -> 26 total
    osce_path = SEED_DIR / "osce_stations.json"
    osce = json.loads(osce_path.read_text(encoding="utf-8"))
    osce_map = {s["id"]: s for s in osce}
    for s in NEW_OSCE:
        osce_map[s["id"]] = s
    osce_merged = list(osce_map.values())
    osce_path.write_text(json.dumps(osce_merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OSCE stations updated: {len(osce_merged)}")

    # 4. Cross-tag clinical MDCN MCQs -> MBBS Final MB & Basic Sciences -> Primaries
    qb_path = SEED_DIR / "question_bank.json"
    qb = json.loads(qb_path.read_text(encoding="utf-8"))
    clinical_subjs = {"Internal Medicine", "Surgery", "Paediatrics", "Obstetrics & Gynaecology", "Community Health"}
    primary_subjs = {"Anatomy", "Physiology", "Biochemistry", "Pathology", "Microbiology & Parasitology", "Pharmacology"}
    cross_count = 0
    for q in qb:
        subj = q.get("subject", "")
        tracks = list(q.get("exam_tracks") or [])
        subs = list(q.get("sub_tracks") or [])
        changed = False
        if subj in clinical_subjs and "mdcn" in tracks and "mbbs" not in tracks:
            tracks.append("mbbs")
            if "mbbs_final" not in subs:
                subs.append("mbbs_final")
            changed = True
        if subj in primary_subjs and "primaries" not in tracks:
            tracks.append("primaries")
            for ps in ("primary_wacs", "primary_wacp", "primary_npmcn"):
                if ps not in subs:
                    subs.append(ps)
            changed = True
        if changed:
            q["exam_tracks"] = tracks
            q["sub_tracks"] = subs
            cross_count += 1
    qb_path.write_text(json.dumps(qb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Cross-tagged {cross_count} MCQs across Final MB & Primaries (total MCQs: {len(qb)})")


if __name__ == "__main__":
    main()
