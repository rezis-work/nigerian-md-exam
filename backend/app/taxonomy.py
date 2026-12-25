from typing import Dict, List, Any

TRACKS: Dict[str, Dict[str, Any]] = {
    "mdcn": {
        "id": "mdcn",
        "name": "MDCN Assessment Exam",
        "short_name": "MDCN Licensing",
        "tagline": "National Licensing Exam for Foreign-Trained & Eligible Medical Graduates",
        "body": "Medical and Dental Council of Nigeria (MDCN)",
        "frequency": "Twice yearly (May/June & Oct/Nov)",
        "pass_mark": 50,
        "accent": "emerald",
        "format_summary": [
            "Day 1: 3-hour CBT (~250 SBA MCQs + ~50 Picture Test/OSPE in a shared timer; hard gate to Day 2)",
            "Day 2: ~10-station OSCE (5 mins/station: History, Physical Exam, Counseling, Partograph/Data, Procedures)",
            "Strict safety grading: critical safety omissions trigger automatic station fail",
        ],
        "enabled_modules": ["dashboard", "mentors", "cbt", "spotter", "osce", "copilot", "flashcards", "community"],
        "sub_tracks": [
            {
                "id": "mdcn_medical",
                "name": "Medical (MBBS) Assessment",
                "description": "Full clinical, specialty postings & integrated basic sciences CBT, Picture Test & OSCE",
                "subjects": [
                    "Internal Medicine",
                    "Surgery",
                    "Paediatrics",
                    "Obstetrics & Gynaecology",
                    "Community Health",
                    "Psychiatry",
                    "Ophthalmology & ENT",
                    "Orthopaedics & Trauma",
                    "Dermatology",
                    "Anaesthesia & Critical Care",
                    "Radiology & Imaging",
                    "Medical Ethics & Jurisprudence",
                    "Basic Medical Sciences",
                ],
            },
            {
                "id": "mdcn_dental",
                "name": "Dental (BDS) Assessment",
                "description": "Oral Surgery, Restorative, Child Dental, Periodontology & General Medicine/Ethics overlap",
                "subjects": [
                    "Oral Surgery & Pathology",
                    "Restorative Dentistry",
                    "Child Dental Health",
                    "Preventive Dentistry & Periodontology",
                    "Internal Medicine",
                    "Community Health",
                    "Medical Ethics & Jurisprudence",
                ],
            },
        ],
    },
    "mbbs": {
        "id": "mbbs",
        "name": "MBBS Professional Exams",
        "short_name": "MBBS (2nd/3rd/Final)",
        "tagline": "Nigerian Medical School Professional Exams (2nd MB, 3rd MB & Final MB)",
        "body": "Nigerian Universities (NUC / MDCN Regulated + External Examiners)",
        "frequency": "Annual Professional Diets + Resits",
        "pass_mark": 50,
        "accent": "sky",
        "format_summary": [
            "2nd MB: Anatomy (Steeplechase), Physiology & Biochemistry (MCQ, Essay, Practicals, Multi-table Vivas)",
            "3rd MB: Pathology (4 branches) & Pharmacology (MCQ, Essay, Gross/Microscopy Spotting, Vivas)",
            "Final MB: Medicine, Surgery, Paediatrics, O&G, Community Med (MCQ, MEQs, Long/Short Cases, OSCE, Vivas)",
        ],
        "enabled_modules": ["dashboard", "mentors", "cbt", "meq", "spotter", "osce", "copilot", "flashcards", "community"],
        "sub_tracks": [
            {
                "id": "mbbs_2nd",
                "name": "2nd MB (Pre-Clinical)",
                "description": "Gross Anatomy, Embryology, Histology, Physiology & Biochemistry + Steeplechase",
                "subjects": ["Anatomy", "Physiology", "Biochemistry"],
            },
            {
                "id": "mbbs_3rd",
                "name": "3rd MB (Pathology & Pharmacology)",
                "description": "Morbid Anatomy, Microbiology, Chemical Pathology, Haematology & Pharmacology",
                "subjects": [
                    "Morbid Anatomy",
                    "Microbiology & Parasitology",
                    "Chemical Pathology",
                    "Haematology",
                    "Pharmacology",
                ],
            },
            {
                "id": "mbbs_final",
                "name": "Final MB (Clinical)",
                "description": "Medicine, Surgery, Paediatrics, O&G, Community Health & Specialty Postings (MEQs, OSCE, Vivas)",
                "subjects": [
                    "Internal Medicine",
                    "Surgery",
                    "Paediatrics",
                    "Obstetrics & Gynaecology",
                    "Community Health",
                    "Psychiatry",
                    "Ophthalmology & ENT",
                    "Orthopaedics & Trauma",
                    "Dermatology",
                    "Anaesthesia & Critical Care",
                    "Radiology & Imaging",
                    "Medical Ethics & Jurisprudence",
                ],
            },
        ],
    },
    "primaries": {
        "id": "primaries",
        "name": "Residency Primary Fellowship",
        "short_name": "Primaries (NPMCN/WACS/WACP)",
        "tagline": "Postgraduate Residency Entry Examinations across West Africa",
        "body": "NPMCN • West African College of Surgeons (WACS) • West African College of Physicians (WACP)",
        "frequency": "Twice yearly (March/April & Sept/Oct)",
        "pass_mark": 50,
        "accent": "amber",
        "format_summary": [
            "Computer-Based Test (CBT) Single Best Answer MCQs focused deeply on applied Basic Medical Sciences",
            "Surgical Faculty (WACS/NPMCN): heavy Gross Anatomy, Surgical Physiology, General Pathology & Principles",
            "Physician Faculty (WACP/NPMCN): heavy Systemic Physiology, Biochemistry, Pharmacology, Pathology & Immunology",
        ],
        "enabled_modules": ["dashboard", "mentors", "cbt", "copilot", "flashcards", "community"],
        "sub_tracks": [
            {
                "id": "primary_wacs",
                "name": "WACS / Surgical Primaries",
                "description": "General Surgery, O&G, Orthopaedics, ENT, Ophthalmology, Anaesthesia",
                "subjects": [
                    "Anatomy",
                    "Physiology",
                    "Pathology",
                    "Microbiology & Parasitology",
                    "Pharmacology",
                    "Orthopaedics & Trauma",
                    "Anaesthesia & Critical Care",
                ],
            },
            {
                "id": "primary_wacp",
                "name": "WACP / Physician Primaries",
                "description": "Internal Medicine, Paediatrics, Family Medicine, Psychiatry, Community Health",
                "subjects": [
                    "Physiology",
                    "Biochemistry",
                    "Pharmacology",
                    "Pathology",
                    "Microbiology & Parasitology",
                    "Chemical Pathology",
                    "Haematology",
                ],
            },
            {
                "id": "primary_npmcn",
                "name": "NPMCN (National College)",
                "description": "National Postgraduate Medical College of Nigeria across all faculties",
                "subjects": [
                    "Anatomy",
                    "Physiology",
                    "Biochemistry",
                    "Pathology",
                    "Pharmacology",
                    "Microbiology & Parasitology",
                    "Chemical Pathology",
                    "Haematology",
                ],
            },
        ],
    },
}

SOURCE_AUTHORITY_WEIGHTS: Dict[str, float] = {
    "fmoh_nstg": 1.35,      # Nigeria Standard Treatment Guidelines (FMOH)
    "ncdc": 1.32,           # Nigeria Centre for Disease Control protocols
    "who_imci": 1.28,       # WHO / Nigerian-adapted IMCI & Partograph
    "mdcn_ethics": 1.25,    # MDCN Red Book & Code of Medical Ethics
    "west_african_text": 1.18,  # Badoe, Azubuike, Kwawukume curated summaries
    "curated_note": 1.05,   # Standard curated basic/clinical medical notes
    "user_upload": 1.15,    # Student's own university lecture slides / notes
}


def get_all_tracks() -> List[Dict[str, Any]]:
    return list(TRACKS.values())


def get_track(track_id: str) -> Dict[str, Any]:
    return TRACKS.get(track_id, TRACKS["mdcn"])
