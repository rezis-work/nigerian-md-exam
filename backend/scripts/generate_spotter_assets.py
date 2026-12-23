#!/usr/bin/env python3
"""
Generate 24 high-precision, spoiler-free clinical SVG plates for the expanded
30-station Nigerian MDCN Picture Test / MBBS Steeplechase / Residency Spotter bank.
"""
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[2] / "frontend" / "public" / "spotters"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _ecg_shell(header: str, body: str, height: int = 360) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" width="800" height="{height}">
  <defs>
    <pattern id="sg" width="8" height="8" patternUnits="userSpaceOnUse">
      <path d="M 8 0 L 0 0 0 8" fill="none" stroke="#fecdd3" stroke-width="0.6"/>
    </pattern>
    <pattern id="bg" width="40" height="40" patternUnits="userSpaceOnUse">
      <rect width="40" height="40" fill="url(#sg)"/>
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#fda4af" stroke-width="1.2"/>
    </pattern>
  </defs>
  <rect width="800" height="{height}" fill="#fff1f2"/>
  <rect width="800" height="{height}" fill="url(#bg)"/>
  <text x="16" y="24" font-family="monospace" font-size="13" font-weight="bold" fill="#881337">{header}</text>
  {body}
</svg>"""


def _xray_shell(header: str, body: str, width: int = 720, height: int = 520) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <radialGradient id="filmBg" cx="50%" cy="48%" r="60%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#020617"/>
    </radialGradient>
    <filter id="softBlur"><feGaussianBlur stdDeviation="2.5"/></filter>
    <filter id="medBlur"><feGaussianBlur stdDeviation="5"/></filter>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#filmBg)"/>
  <text x="18" y="28" font-family="monospace" font-size="13" font-weight="bold" fill="#94a3b8">{header}</text>
  {body}
</svg>"""


def _micro_shell(header: str, bg_color: str, rim_color: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
  <defs>
    <radialGradient id="fov" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{bg_color}"/>
      <stop offset="86%" stop-color="{bg_color}"/>
      <stop offset="100%" stop-color="{rim_color}"/>
    </radialGradient>
    <clipPath id="circleClip"><circle cx="320" cy="230" r="180"/></clipPath>
  </defs>
  <rect width="640" height="440" fill="#0f172a"/>
  <text x="18" y="26" font-family="monospace" font-size="13" font-weight="bold" fill="#cbd5e1">{header}</text>
  <circle cx="320" cy="230" r="184" fill="#1e293b" stroke="#475569" stroke-width="4"/>
  <circle cx="320" cy="230" r="180" fill="url(#fov)"/>
  <g clip-path="url(#circleClip)">
    {body}
  </g>
</svg>"""


def _instrument_shell(header: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 400" width="760" height="400">
  <defs>
    <linearGradient id="metal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="40%" stop-color="#cbd5e1"/>
      <stop offset="75%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <linearGradient id="latex" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="50%" stop-color="#facc15"/>
      <stop offset="100%" stop-color="#ca8a04"/>
    </linearGradient>
  </defs>
  <rect width="760" height="400" fill="#f1f5f9"/>
  <rect x="16" y="42" width="728" height="340" rx="18" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>
  <text x="20" y="28" font-family="monospace" font-size="13" font-weight="bold" fill="#334155">{header}</text>
  {body}
</svg>"""


SVGS = {
    # 1. Hyperkalaemia ECG: Tall peaked tented T waves, flattened P, wide QRS
    "ecg-hyperkalaemia.svg": _ecg_shell(
        "25 mm/s  10 mm/mV  |  Precordial Leads V2, V3 &amp; V4",
        """
  <text x="18" y="85" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">V2</text>
  <path d="M 55 115 L 95 115 Q 108 111 122 115 L 136 115 L 144 128 L 154 78 L 166 142 L 178 115 L 194 40 L 210 115
           L 265 115 Q 278 111 292 115 L 306 115 L 314 128 L 324 78 L 336 142 L 348 115 L 364 40 L 380 115
           L 435 115 Q 448 111 462 115 L 476 115 L 484 128 L 494 78 L 506 142 L 518 115 L 534 40 L 550 115
           L 605 115 Q 618 111 632 115 L 646 115 L 654 128 L 664 78 L 676 142 L 688 115 L 704 40 L 720 115 L 765 115"
        fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>

  <text x="18" y="195" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">V3</text>
  <path d="M 55 220 L 95 220 Q 108 217 122 220 L 136 220 L 145 234 L 156 172 L 169 246 L 180 220 L 197 132 L 214 220
           L 265 220 Q 278 217 292 220 L 306 220 L 315 234 L 326 172 L 339 246 L 350 220 L 367 132 L 384 220
           L 435 220 Q 448 217 462 220 L 476 220 L 485 234 L 496 172 L 509 246 L 520 220 L 537 132 L 554 220
           L 605 220 Q 618 217 632 220 L 646 220 L 655 234 L 666 172 L 679 246 L 690 220 L 707 132 L 724 220 L 765 220"
        fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>

  <text x="18" y="305" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">V4</text>
  <path d="M 55 325 L 95 325 L 136 325 L 145 338 L 157 268 L 170 345 L 182 325 L 198 242 L 214 325
           L 265 325 L 306 325 L 315 338 L 327 268 L 340 345 L 352 325 L 368 242 L 384 325
           L 435 325 L 476 325 L 485 338 L 497 268 L 510 345 L 522 325 L 538 242 L 554 325
           L 605 325 L 646 325 L 655 338 L 667 268 L 680 345 L 692 325 L 708 242 L 724 325 L 765 325"
        fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>
        """,
    ),

    # 2. Atrial Fibrillation: Irregularly irregular R-R intervals, fibrillatory baseline, absent P waves
    "ecg-atrial-fibrillation.svg": _ecg_shell(
        "25 mm/s  10 mm/mV  |  Rhythm Strip (Lead II &amp; Lead V1)",
        """
  <text x="18" y="95" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">II</text>
  <path d="M 50 120 Q 58 115 66 123 Q 74 116 82 121 L 87 126 L 92 60 L 97 132 L 105 120 Q 118 106 130 120
           Q 138 124 146 116 Q 154 123 162 117 Q 170 122 178 119 L 183 125 L 188 58 L 193 130 L 201 120 Q 213 107 226 120
           Q 234 116 242 124 Q 250 115 258 123 Q 266 117 274 121 Q 286 116 298 122 Q 310 115 320 120 L 325 127 L 330 62 L 335 131 L 343 120 Q 355 107 368 120
           Q 376 123 384 117 L 390 125 L 395 60 L 400 130 L 408 120 Q 420 108 432 120
           Q 444 115 456 123 Q 468 116 480 122 Q 492 117 504 121 Q 516 116 528 123 Q 540 118 552 120 L 557 127 L 562 59 L 567 132 L 575 120 Q 587 106 600 120
           Q 610 116 620 123 Q 630 117 640 121 L 645 126 L 650 61 L 655 130 L 663 120 Q 675 107 688 120
           Q 700 124 712 116 Q 724 123 736 118 Q 748 122 762 119"
        fill="none" stroke="#0f172a" stroke-width="2.3" stroke-linejoin="round"/>

  <text x="18" y="235" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">V1</text>
  <path d="M 50 250 Q 56 244 62 255 Q 68 245 74 254 Q 80 246 86 250 L 90 236 L 94 294 L 100 250 Q 112 242 124 250
           Q 132 256 140 244 Q 148 255 156 245 Q 164 254 172 246 Q 178 252 183 250 L 187 235 L 191 295 L 197 250 Q 209 242 221 250
           Q 230 255 240 244 Q 250 256 260 245 Q 270 255 280 244 Q 290 254 300 245 Q 310 255 320 250 L 324 236 L 328 294 L 334 250 Q 346 242 358 250
           Q 368 256 378 244 Q 384 252 390 250 L 394 236 L 398 295 L 404 250 Q 416 243 428 250
           Q 438 256 448 244 Q 458 255 468 245 Q 478 255 488 244 Q 498 254 508 246 Q 518 256 528 245 Q 538 255 552 250 L 556 235 L 560 294 L 566 250 Q 578 242 590 250
           Q 600 255 610 245 Q 620 256 630 244 Q 638 252 645 250 L 649 236 L 653 295 L 659 250 Q 671 243 683 250
           Q 695 255 707 245 Q 719 256 731 245 Q 743 254 762 249"
        fill="none" stroke="#0f172a" stroke-width="2.3" stroke-linejoin="round"/>
  <text x="55" y="336" font-family="monospace" font-size="12" fill="#475569">HR: ~108 bpm (variable R–R)  |  QRS: 84 ms</text>
        """,
    ),

    # 3. Complete (3rd Degree) Heart Block: Regular P waves (~85 bpm) completely dissociated from slow regular escape QRS (~36 bpm)
    "ecg-complete-heart-block.svg": _ecg_shell(
        "25 mm/s  10 mm/mV  |  Continuous Rhythm Strip (Lead II)",
        """
  <text x="18" y="135" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">II</text>
  <!-- Independent P waves every 120px (x=90,210,330,450,570,690); wide escape QRS at x=145, 425, 705 -->
  <path d="M 50 185 L 80 185 Q 90 165 100 185 L 130 185 L 138 198 L 148 106 L 160 218 L 172 185 Q 186 164 200 185
           Q 210 165 220 185 L 320 185 Q 330 165 340 185 L 410 185 L 418 198 L 428 106 L 440 218 L 446 185 Q 454 163 464 185 Q 474 168 486 185
           L 560 185 Q 570 165 580 185 L 680 185 Q 690 165 700 185 L 706 198 L 716 106 L 728 218 L 740 185 Q 752 164 766 185"
        fill="none" stroke="#0f172a" stroke-width="2.5" stroke-linejoin="round"/>
  <!-- Small marker dots above independent atrial deflections -->
  <circle cx="90" cy="154" r="3" fill="#be123c"/><circle cx="210" cy="154" r="3" fill="#be123c"/>
  <circle cx="330" cy="154" r="3" fill="#be123c"/><circle cx="454" cy="154" r="3" fill="#be123c"/>
  <circle cx="570" cy="154" r="3" fill="#be123c"/><circle cx="690" cy="154" r="3" fill="#be123c"/>
  <text x="55" y="295" font-family="monospace" font-size="13" fill="#475569">Atrial rate: ~82/min (regular)   |   Ventricular rate: ~36/min (regular, QRS 140 ms)</text>
        """,
    ),

    # 4. Monomorphic Ventricular Tachycardia
    "ecg-vtach.svg": _ecg_shell(
        "25 mm/s  10 mm/mV  |  Emergency Monitor Strip (Lead II)",
        """
  <text x="18" y="135" font-family="monospace" font-size="15" font-weight="bold" fill="#0f172a">II</text>
  <path d="M 50 185
           C 62 72, 82 72, 92 248 C 102 272, 114 252, 122 185
           C 134 72, 154 72, 164 248 C 174 272, 186 252, 194 185
           C 206 72, 226 72, 236 248 C 246 272, 258 252, 266 185
           C 278 72, 298 72, 308 248 C 318 272, 330 252, 338 185
           C 350 72, 370 72, 380 248 C 390 272, 402 252, 410 185
           C 422 72, 442 72, 452 248 C 462 272, 474 252, 482 185
           C 494 72, 514 72, 524 248 C 534 272, 546 252, 554 185
           C 566 72, 586 72, 596 248 C 606 272, 618 252, 626 185
           C 638 72, 658 72, 668 248 C 678 272, 690 252, 698 185
           C 710 72, 730 72, 740 248 C 750 272, 762 252, 770 185"
        fill="none" stroke="#0f172a" stroke-width="2.8" stroke-linejoin="round"/>
  <text x="55" y="320" font-family="monospace" font-size="13" fill="#881337">Rate: 188 bpm  |  Regular broad complexes (QRS width: 170 ms)  |  BP: 78/48 mmHg</text>
        """,
    ),

    # 5. CXR: Right Tension Pneumothorax (translucent right hemithorax, collapsed lung edge, trachea & heart pushed left)
    "cxr-tension-pneumothorax.svg": _xray_shell(
        "PA CHEST RADIOGRAPH  |  ERECT  |  R MARKER ON LEFT OF IMAGE",
        """
  <text x="65" y="75" font-family="monospace" font-size="22" font-weight="bold" fill="#e2e8f0">R</text>
  <!-- Thoracic cage outline -->
  <ellipse cx="360" cy="275" rx="255" ry="205" fill="#090d16" stroke="#475569" stroke-width="4"/>
  <!-- Ribs -->
  <g stroke="#64748b" stroke-width="4" opacity="0.38" fill="none">
    <path d="M 150 155 Q 255 120 355 145"/><path d="M 125 215 Q 245 180 355 205"/>
    <path d="M 118 275 Q 240 245 355 265"/><path d="M 128 335 Q 245 305 355 325"/>
    <path d="M 570 155 Q 465 120 365 145"/><path d="M 595 215 Q 475 180 365 205"/>
    <path d="M 602 275 Q 480 245 365 265"/><path d="M 592 335 Q 475 305 365 325"/>
  </g>
  <!-- Right hemithorax: jet-black hyperlucency with NO lung markings -->
  <path d="M 135 150 Q 210 95 315 110 L 315 445 Q 210 468 135 415 Q 100 285 135 150 Z" fill="#02040a"/>
  <!-- Collapsed right lung stump hugging hilum -->
  <path d="M 305 185 Q 272 230 278 305 Q 290 345 328 345 L 335 190 Z" fill="#64748b" opacity="0.65" filter="url(#softBlur)"/>
  <path d="M 305 185 Q 272 230 278 305 Q 290 345 328 345" fill="none" stroke="#e2e8f0" stroke-width="2.2" stroke-dasharray="5,3"/>
  <!-- Depressed / flattened right hemidiaphragm -->
  <path d="M 125 430 Q 230 458 340 432" fill="none" stroke="#cbd5e1" stroke-width="5"/>
  <!-- Deviated trachea (shifted to patient's LEFT = viewer's right) -->
  <path d="M 365 55 Q 385 120 405 175" fill="none" stroke="#0f172a" stroke-width="14"/>
  <path d="M 365 55 Q 385 120 405 175" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="4,4"/>
  <!-- Mediastinum & heart shifted far to patient's LEFT -->
  <path d="M 365 160 C 445 170, 515 260, 520 375 L 390 390 C 375 310, 355 230, 365 160 Z" fill="#cbd5e1" opacity="0.72" filter="url(#softBlur)"/>
  <!-- Compressed left lung with normal vascular markings -->
  <g stroke="#94a3b8" stroke-width="1.5" opacity="0.55" fill="none">
    <path d="M 455 215 Q 520 185 565 195"/><path d="M 475 260 Q 535 245 585 265"/>
    <path d="M 490 305 Q 545 310 582 335"/>
  </g>
  <!-- Left hemidiaphragm -->
  <path d="M 390 392 Q 495 362 590 400" fill="none" stroke="#cbd5e1" stroke-width="5"/>
  <!-- Spine -->
  <rect x="348" y="80" width="24" height="360" rx="6" fill="#94a3b8" opacity="0.35"/>
        """,
    ),

    # 6. CXR: Bilateral Upper-Lobe Cavitary Pulmonary TB
    "cxr-cavitary-tb.svg": _xray_shell(
        "PA CHEST RADIOGRAPH  |  ADULT WITH 6-WEEK PRODUCTIVE COUGH &amp; NIGHT SWEATS",
        """
  <text x="65" y="75" font-family="monospace" font-size="22" font-weight="bold" fill="#e2e8f0">R</text>
  <ellipse cx="360" cy="275" rx="250" ry="205" fill="#0b1120" stroke="#475569" stroke-width="4"/>
  <!-- Midline trachea & heart -->
  <rect x="349" y="65" width="22" height="365" rx="6" fill="#94a3b8" opacity="0.4"/>
  <path d="M 325 225 C 310 285, 312 355, 345 385 L 455 390 C 468 335, 445 255, 395 220 Z" fill="#cbd5e1" opacity="0.68" filter="url(#softBlur)"/>
  <!-- Normal lower lung vascularity -->
  <g stroke="#64748b" stroke-width="1.4" opacity="0.45" fill="none">
    <path d="M 315 260 Q 225 265 160 315"/><path d="M 315 300 Q 230 325 165 370"/>
    <path d="M 415 270 Q 500 280 555 330"/><path d="M 425 315 Q 505 335 550 375"/>
  </g>
  <!-- Right upper zone thick-walled cavity + patchy consolidation -->
  <ellipse cx="245" cy="172" rx="65" ry="48" fill="#cbd5e1" opacity="0.42" filter="url(#medBlur)"/>
  <circle cx="238" cy="168" r="28" fill="#020617" stroke="#e2e8f0" stroke-width="7"/>
  <!-- Air-fluid level inside cavity -->
  <path d="M 215 178 L 261 178 A 24 24 0 0 1 215 178 Z" fill="#94a3b8" opacity="0.7"/>
  <!-- Left upper zone fibro-nodular infiltrates + smaller cavity -->
  <ellipse cx="470" cy="168" rx="58" ry="42" fill="#cbd5e1" opacity="0.38" filter="url(#medBlur)"/>
  <circle cx="478" cy="162" r="18" fill="#020617" stroke="#e2e8f0" stroke-width="5"/>
  <!-- Reticulonodular miliary/acinar shadows -->
  <g fill="#e2e8f0" opacity="0.45">
    <circle cx="195" cy="215" r="5"/><circle cx="265" cy="212" r="6"/><circle cx="290" cy="150" r="5"/>
    <circle cx="435" cy="205" r="5"/><circle cx="510" cy="198" r="6"/><circle cx="445" cy="145" r="4"/>
  </g>
  <!-- Hemidiaphragms -->
  <path d="M 135 395 Q 230 355 330 392" fill="none" stroke="#cbd5e1" stroke-width="5"/>
  <path d="M 390 402 Q 490 368 585 402" fill="none" stroke="#cbd5e1" stroke-width="5"/>
        """,
    ),

    # 7. Erect Abdominal X-Ray: Small Bowel Obstruction (central loops, valvulae conniventes, step-ladder air-fluid levels)
    "axr-small-bowel-obstruction.svg": _xray_shell(
        "ERECT ABDOMINAL RADIOGRAPH  |  POST-LAPAROTOMY VOMITING &amp; OBSTIPATION",
        """
  <!-- Abdominal silhouette -->
  <rect x="140" y="65" width="440" height="415" rx="75" fill="#1e293b" opacity="0.65" stroke="#475569" stroke-width="3"/>
  <!-- Lumbar spine -->
  <g fill="#94a3b8" opacity="0.32">
    <rect x="338" y="85" width="44" height="36" rx="5"/><rect x="338" y="130" width="44" height="36" rx="5"/>
    <rect x="338" y="175" width="44" height="36" rx="5"/><rect x="338" y="220" width="44" height="36" rx="5"/>
    <rect x="338" y="265" width="44" height="36" rx="5"/><rect x="338" y="310" width="44" height="36" rx="5"/>
  </g>
  <!-- Step-ladder dilated central small bowel loops with flat horizontal air-fluid levels & valvulae conniventes -->
  <g>
    <!-- Loop 1 (upper left-central) -->
    <path d="M 215 165 A 45 45 0 0 1 305 165 Z" fill="#020617" stroke="#cbd5e1" stroke-width="3"/>
    <line x1="215" y1="165" x2="305" y2="165" stroke="#f8fafc" stroke-width="3"/>
    <path d="M 235 126 L 235 164 M 255 121 L 255 164 M 275 123 L 275 164" stroke="#94a3b8" stroke-width="1.6" opacity="0.8"/>

    <!-- Loop 2 (mid-central) -->
    <path d="M 280 225 A 55 48 0 0 1 390 225 Z" fill="#020617" stroke="#cbd5e1" stroke-width="3"/>
    <line x1="280" y1="225" x2="390" y2="225" stroke="#f8fafc" stroke-width="3"/>
    <path d="M 300 184 L 300 224 M 320 179 L 320 224 M 340 178 L 340 224 M 360 181 L 360 224" stroke="#94a3b8" stroke-width="1.6" opacity="0.8"/>

    <!-- Loop 3 (mid-right) -->
    <path d="M 370 282 A 56 48 0 0 1 482 282 Z" fill="#020617" stroke="#cbd5e1" stroke-width="3"/>
    <line x1="370" y1="282" x2="482" y2="282" stroke="#f8fafc" stroke-width="3"/>
    <path d="M 392 242 L 392 281 M 414 236 L 414 281 M 436 236 L 436 281 M 458 242 L 458 281" stroke="#94a3b8" stroke-width="1.6" opacity="0.8"/>

    <!-- Loop 4 (lower central) -->
    <path d="M 235 335 A 58 46 0 0 1 351 335 Z" fill="#020617" stroke="#cbd5e1" stroke-width="3"/>
    <line x1="235" y1="335" x2="351" y2="335" stroke="#f8fafc" stroke-width="3"/>
    <path d="M 258 296 L 258 334 M 280 291 L 280 334 M 302 291 L 302 334 M 324 295 L 324 334" stroke="#94a3b8" stroke-width="1.6" opacity="0.8"/>

    <!-- Loop 5 (lower right) -->
    <path d="M 360 392 A 52 44 0 0 1 464 392 Z" fill="#020617" stroke="#cbd5e1" stroke-width="3"/>
    <line x1="360" y1="392" x2="464" y2="392" stroke="#f8fafc" stroke-width="3"/>
    <path d="M 382 355 L 382 391 M 404 350 L 404 391 M 426 350 L 426 391 M 446 356 L 446 391" stroke="#94a3b8" stroke-width="1.6" opacity="0.8"/>
  </g>
  <text x="170" y="498" font-family="monospace" font-size="12" fill="#94a3b8">Central dilated loops (&gt;3.5 cm)  |  Absent rectal gas</text>
        """,
    ),

    # 8. Supine Abdominal X-Ray: Sigmoid Volvulus ("Coffee-Bean" Sign)
    "axr-sigmoid-volvulus.svg": _xray_shell(
        "SUPINE ABDOMINAL RADIOGRAPH  |  68-YEAR-OLD WITH MASSIVE DISTENSION &amp; OBSTIPATION",
        """
  <rect x="135" y="60" width="450" height="425" rx="80" fill="#1e293b" opacity="0.6" stroke="#475569" stroke-width="3"/>
  <!-- Pelvis rim -->
  <path d="M 210 420 Q 360 475 510 420" fill="none" stroke="#94a3b8" stroke-width="10" opacity="0.35"/>
  <!-- Giant inverted-U / Coffee-Bean ahaustral dilated sigmoid loop pointing toward RUQ -->
  <g transform="rotate(14 360 275)">
    <path d="M 290 425 C 210 315, 215 110, 360 105 C 505 110, 510 315, 430 425 Z"
          fill="#020617" stroke="#e2e8f0" stroke-width="5"/>
    <!-- Central thick apposed bowel wall cleft ("coffee bean" crease) -->
    <path d="M 360 420 L 360 140" stroke="#e2e8f0" stroke-width="7" stroke-linecap="round"/>
    <!-- Subtle inner gas glow -->
    <ellipse cx="305" cy="255" rx="40" ry="105" fill="#0f172a" opacity="0.6"/>
    <ellipse cx="415" cy="255" rx="40" ry="105" fill="#0f172a" opacity="0.6"/>
  </g>
  <text x="175" y="502" font-family="monospace" font-size="12" fill="#94a3b8">Ahaustral massively dilated loop arising from left pelvis toward RUQ</text>
        """,
    ),

    # 9. Wrist X-Ray: Colles' Fracture (Dorsal displacement & angulation — "Dinner Fork" deformity)
    "xray-colles-fracture.svg": _xray_shell(
        "LATERAL WRIST RADIOGRAPH  |  FOOSH INJURY IN 64-YEAR-OLD WOMAN",
        """
  <!-- Soft tissue silhouette showing classic dinner-fork dorsal hump -->
  <path d="M 75 245 L 350 245 Q 415 245 450 205 L 620 205 Q 655 210 655 248 Q 655 288 615 292 L 455 292 Q 405 322 350 322 L 75 322 Z"
        fill="#334155" opacity="0.45"/>
  <!-- Proximal radius shaft -->
  <path d="M 85 262 L 385 262 L 392 304 L 85 304 Z" fill="#cbd5e1" opacity="0.88"/>
  <!-- Ulna shadow behind -->
  <path d="M 85 284 L 405 284 L 405 308 L 85 308 Z" fill="#94a3b8" opacity="0.45"/>
  <!-- Jagged transverse fracture line 2 cm proximal to wrist joint -->
  <path d="M 385 262 L 395 275 L 388 288 L 396 304" fill="none" stroke="#020617" stroke-width="4.5"/>
  <!-- Dorsally displaced & dorsally tilted distal radial fragment -->
  <path d="M 392 232 L 454 222 L 460 274 L 398 282 Z" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>
  <!-- Carpal bones & metacarpals shifted dorsally -->
  <ellipse cx="485" cy="245" rx="22" ry="26" fill="#cbd5e1" opacity="0.9"/>
  <ellipse cx="520" cy="244" rx="20" ry="24" fill="#cbd5e1" opacity="0.85"/>
  <rect x="540" y="232" width="100" height="24" rx="8" fill="#cbd5e1" opacity="0.85"/>
  <!-- Dorsal vs Volar orientation markers -->
  <text x="580" y="170" font-family="monospace" font-size="13" fill="#94a3b8">DORSAL</text>
  <text x="580" y="345" font-family="monospace" font-size="13" fill="#94a3b8">VOLAR</text>
        """,
    ),

    # 10. Paediatric Wrist X-Ray: Nutritional Rickets (cupping, fraying, splaying, widened growth plate)
    "xray-rickets-wrist.svg": _xray_shell(
        "PA WRIST RADIOGRAPH  |  20-MONTH-OLD WITH BOWED LEGS &amp; WIDENED WRISTS",
        """
  <!-- Soft tissue hand/forearm -->
  <path d="M 245 480 L 245 275 Q 230 220 275 180 L 445 180 Q 490 220 475 275 L 475 480 Z" fill="#334155" opacity="0.4"/>
  <!-- Radius shaft flaring widely into cupped & frayed metaphysis -->
  <path d="M 280 475 L 285 320 L 258 268 Q 305 292 352 268 L 330 320 L 332 475 Z" fill="#cbd5e1" opacity="0.85"/>
  <!-- Frayed brush-like metaphyseal border (Radius) -->
  <path d="M 260 268 L 268 256 L 278 273 L 290 260 L 304 278 L 318 262 L 332 275 L 344 258 L 352 268"
        fill="none" stroke="#f8fafc" stroke-width="2.5"/>
  <!-- Ulna shaft flaring into cupped & frayed metaphysis -->
  <path d="M 392 475 L 395 325 L 372 274 Q 414 298 456 274 L 435 325 L 438 475 Z" fill="#cbd5e1" opacity="0.82"/>
  <path d="M 374 274 L 384 262 L 396 280 L 410 266 L 424 282 L 438 264 L 454 274"
        fill="none" stroke="#f8fafc" stroke-width="2.5"/>
  <!-- Markedly WIDENED radiolucent physeal gap between metaphyses & carpal/epiphyseal centers -->
  <line x1="242" y1="265" x2="242" y2="215" stroke="#38bdf8" stroke-width="2" stroke-dasharray="3,3"/>
  <!-- Faint delayed carpal ossification centers -->
  <circle cx="322" cy="196" r="14" fill="#94a3b8" opacity="0.7"/>
  <circle cx="378" cy="192" r="12" fill="#94a3b8" opacity="0.65"/>
  <!-- Metacarpal bases -->
  <g fill="#cbd5e1" opacity="0.78">
    <rect x="275" y="95" width="22" height="75" rx="7"/><rect x="315" y="80" width="22" height="86" rx="7"/>
    <rect x="355" y="75" width="22" height="88" rx="7"/><rect x="395" y="84" width="22" height="82" rx="7"/>
    <rect x="432" y="98" width="20" height="72" rx="7"/>
  </g>
        """,
    ),

    # 11. Non-Contrast Brain CT: Acute Epidural Haematoma (Biconvex lentiform hyperdensity + midline shift)
    "ct-epidural-haematoma.svg": _xray_shell(
        "NON-CONTRAST AXIAL HEAD CT  |  RTA HEAD INJURY WITH LUCID INTERVAL",
        """
  <!-- Outer skull table (bright white bone) -->
  <ellipse cx="360" cy="265" rx="168" ry="205" fill="#1e293b" stroke="#f8fafc" stroke-width="14"/>
  <!-- Brain parenchyma -->
  <ellipse cx="360" cy="265" rx="154" ry="191" fill="#475569"/>
  <!-- Sulci / gyri subtle texture -->
  <path d="M 270 140 Q 290 160 275 185 M 445 145 Q 430 165 445 190 M 250 320 Q 275 335 265 360"
        stroke="#334155" stroke-width="3" fill="none"/>
  <!-- Midline falx + compressed ventricles shifted to contralateral side (right of viewer) -->
  <path d="M 360 76 Q 402 250 360 452" fill="none" stroke="#94a3b8" stroke-width="3"/>
  <path d="M 385 195 Q 410 245 388 305 Q 378 250 385 195 Z" fill="#0f172a"/>
  <path d="M 412 195 Q 436 250 412 315 Q 396 255 412 195 Z" fill="#0f172a"/>
  <!-- Classic BICONVEX / LENTIFORM bright white acute blood collection bounded by sutures -->
  <path d="M 225 148 Q 195 255 225 362 Q 305 262 225 148 Z" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>
  <!-- Subtle swirl sign inside acute haematoma -->
  <ellipse cx="236" cy="255" rx="16" ry="38" fill="#e2e8f0" opacity="0.65"/>
  <!-- Subtle overlying temporoparietal skull fracture notch -->
  <line x1="184" y1="240" x2="205" y2="246" stroke="#020617" stroke-width="3.5"/>
        """,
    ),

    # 12. Cusco's Bivalve Self-Retaining Vaginal Speculum
    "og-cusco-speculum.svg": _instrument_shell(
        "GYNAECOLOGY EXAMINATION INSTRUMENT  |  STERILE TRAY STATION",
        """
  <!-- Upper duckbill blade -->
  <path d="M 120 185 C 120 162, 240 158, 395 162 L 425 178 L 425 204 L 385 196 C 245 194, 130 198, 120 185 Z"
        fill="url(#metal)" stroke="#475569" stroke-width="2.2"/>
  <!-- Lower duckbill blade -->
  <path d="M 125 235 C 125 258, 245 262, 395 252 L 425 236 L 425 212 L 385 222 C 245 224, 135 222, 125 235 Z"
        fill="url(#metal)" stroke="#475569" stroke-width="2.2"/>
  <!-- Hinge pivot -->
  <circle cx="415" cy="208" r="14" fill="#94a3b8" stroke="#334155" stroke-width="2.5"/>
  <circle cx="415" cy="208" r="5" fill="#f8fafc"/>
  <!-- Angled ergonomic handle -->
  <path d="M 424 218 L 495 328 L 468 342 L 398 232 Z" fill="url(#metal)" stroke="#475569" stroke-width="2.2"/>
  <!-- Self-retaining thumb-screw ratchet rod -->
  <line x1="425" y1="175" x2="555" y2="245" stroke="#475569" stroke-width="7" stroke-linecap="round"/>
  <rect x="528" y="218" width="24" height="44" rx="5" fill="#64748b" stroke="#1e293b" stroke-width="2" transform="rotate(28 540 240)"/>
  <circle cx="570" cy="252" r="11" fill="#cbd5e1" stroke="#334155" stroke-width="2"/>
  <!-- Subtle callout arrow pointing to screw mechanism -->
  <text x="588" y="215" font-family="sans-serif" font-size="13" font-weight="bold" fill="#334155">Self-retaining</text>
  <text x="588" y="232" font-family="sans-serif" font-size="13" font-weight="bold" fill="#334155">thumb-screw</text>
        """,
    ),

    # 13. Ventouse / Vacuum Extractor (Kiwi OmniCup / Malmstrom style)
    "og-vacuum-extractor.svg": _instrument_shell(
        "LABOUR WARD DELIVERY INSTRUMENT  |  SECOND STAGE STATION",
        """
  <!-- Low-profile bell suction cup -->
  <path d="M 140 165 C 140 115, 275 115, 275 165 L 260 225 C 235 238, 180 238, 155 225 Z"
        fill="#e0f2fe" stroke="#0369a1" stroke-width="3"/>
  <ellipse cx="208" cy="222" rx="52" ry="14" fill="#bae6fd" stroke="#0369a1" stroke-width="2.5"/>
  <!-- Flexible traction stem & cord -->
  <rect x="201" y="234" width="14" height="24" fill="#64748b"/>
  <path d="M 272 175 C 330 175, 365 205, 420 205" fill="none" stroke="#334155" stroke-width="6"/>
  <!-- Hand-held vacuum pump & traction T-handle -->
  <rect x="420" y="182" width="165" height="46" rx="12" fill="#f8fafc" stroke="#0369a1" stroke-width="3"/>
  <!-- Vacuum pressure gauge (Green safe zone 500-600 mmHg / 0.8 kg/cm2) -->
  <rect x="442" y="194" width="75" height="20" rx="5" fill="#e2e8f0" stroke="#475569" stroke-width="1.5"/>
  <rect x="444" y="196" width="52" height="16" rx="3" fill="#22c55e"/>
  <text x="444" y="248" font-family="monospace" font-size="11" fill="#334155">Vacuum Gauge (0.6–0.8 kg/cm²)</text>
  <!-- Palm pump trigger -->
  <path d="M 525 228 L 545 292 L 515 298 L 498 228 Z" fill="#0ea5e9" stroke="#0369a1" stroke-width="2.2"/>
  <path d="M 585 160 L 585 250" stroke="#0369a1" stroke-width="14" stroke-linecap="round"/>
  <text x="155" y="295" font-family="sans-serif" font-size="12" font-weight="bold" fill="#334155">Flexion point cup (3 cm anterior to posterior fontanelle)</text>
        """,
    ),

    # 14. Pelvic Ultrasound: Complete Hydatidiform Mole ("Snowstorm" appearance)
    "og-molar-snowstorm-usg.svg": _xray_shell(
        "TRANSVAGINAL / PELVIC ULTRASOUND  |  12-WEEK AMENORRHOEA, BLEEDING &amp; SFH 20 WKS",
        """
  <!-- Ultrasound sector fan -->
  <path d="M 360 65 L 620 450 A 380 380 0 0 1 100 450 Z" fill="#090d16" stroke="#475569" stroke-width="2.5"/>
  <!-- Enlarged uterus contour -->
  <ellipse cx="360" cy="290" rx="155" ry="125" fill="#334155" stroke="#94a3b8" stroke-width="3"/>
  <!-- Heterogeneous echogenic snowstorm mass packed with multiple small anechoic vesicles (grape-like) -->
  <ellipse cx="360" cy="290" rx="132" ry="102" fill="#cbd5e1" opacity="0.72"/>
  <g fill="#020617" stroke="#f8fafc" stroke-width="1.2">
    <circle cx="285" cy="255" r="14"/><circle cx="318" cy="240" r="11"/><circle cx="350" cy="250" r="15"/>
    <circle cx="388" cy="238" r="12"/><circle cx="425" cy="255" r="14"/><circle cx="270" cy="292" r="12"/>
    <circle cx="304" cy="285" r="16"/><circle cx="342" cy="294" r="13"/><circle cx="378" cy="282" r="17"/>
    <circle cx="418" cy="292" r="13"/><circle cx="450" cy="286" r="10"/><circle cx="295" cy="328" r="14"/>
    <circle cx="332" cy="336" r="15"/><circle cx="372" cy="330" r="12"/><circle cx="408" cy="332" r="14"/>
    <circle cx="355" cy="215" r="10"/><circle cx="322" cy="364" r="10"/><circle cx="388" cy="360" r="11"/>
  </g>
  <!-- Bilateral theca-lutein ovarian cyst hints -->
  <circle cx="170" cy="335" r="34" fill="#020617" stroke="#94a3b8" stroke-width="2.5"/>
  <line x1="170" y1="301" x2="170" y2="369" stroke="#64748b" stroke-width="1.5"/>
  <circle cx="550" cy="335" r="34" fill="#020617" stroke="#94a3b8" stroke-width="2.5"/>
  <line x1="550" y1="301" x2="550" y2="369" stroke="#64748b" stroke-width="1.5"/>
  <text x="190" y="492" font-family="monospace" font-size="12" fill="#94a3b8">No fetal pole / no gestational sac  |  Bilateral multilocular ovarian cysts</text>
        """,
    ),

    # 15. Foley Urethral Catheter (2-way, inflated retention balloon, colour-coded port)
    "inst-foley-catheter.svg": _instrument_shell(
        "WARD CLINICAL APPARATUS  |  SIZE 16 Fr  |  10 mL BALLOON",
        """
  <!-- Main latex catheter shaft -->
  <path d="M 110 215 L 555 215" stroke="url(#latex)" stroke-width="16" stroke-linecap="round"/>
  <!-- Rounded drainage tip & eyelet -->
  <ellipse cx="115" cy="215" rx="18" ry="8" fill="#eab308" stroke="#a16207" stroke-width="1.5"/>
  <ellipse cx="132" cy="215" rx="9" ry="4" fill="#422006"/>
  <!-- Inflated translucent retention balloon near tip -->
  <ellipse cx="185" cy="215" rx="34" ry="26" fill="#fef08a" fill-opacity="0.72" stroke="#ca8a04" stroke-width="2.5"/>
  <text x="142" y="172" font-family="sans-serif" font-size="12" font-weight="bold" fill="#854d0e">Retention Balloon (Sterile Water)</text>
  <!-- Y-bifurcation: Main drainage funnel -->
  <path d="M 550 207 L 665 190 L 665 240 L 550 223 Z" fill="url(#latex)" stroke="#a16207" stroke-width="2"/>
  <text x="615" y="176" font-family="sans-serif" font-size="11" font-weight="bold" fill="#334155">Drainage Port</text>
  <!-- Side inflation valve port (Orange = 16 Fr colour coding) -->
  <path d="M 505 220 L 590 295 L 635 295 L 635 275 L 598 275 L 525 215 Z" fill="url(#latex)" stroke="#a16207" stroke-width="1.8"/>
  <rect x="625" y="271" width="38" height="28" rx="5" fill="#f97316" stroke="#9a3412" stroke-width="2"/>
  <text x="530" y="325" font-family="sans-serif" font-size="12" font-weight="bold" fill="#9a3412">Balloon Inflation Valve (16 Fr Orange)</text>
        """,
    ),

    # 16. Oropharyngeal (Guedel) Airway
    "inst-guedel-airway.svg": _instrument_shell(
        "AIRWAY MANAGEMENT APPARATUS  |  EMERGENCY RESUSCITATION TRAY",
        """
  <!-- Flanged bite block (colour coded green = size 3 adult) -->
  <rect x="165" y="130" width="22" height="96" rx="6" fill="#16a34a" stroke="#14532d" stroke-width="2.5"/>
  <rect x="187" y="156" width="68" height="44" rx="5" fill="#22c55e" stroke="#14532d" stroke-width="2.5"/>
  <!-- Curved hollow pharyngeal body -->
  <path d="M 255 156 C 415 156, 515 195, 545 315 L 502 325 C 478 232, 395 200, 255 200 Z"
        fill="#f8fafc" stroke="#334155" stroke-width="3"/>
  <!-- Central air channel groove -->
  <path d="M 255 178 C 400 178, 492 212, 520 315" fill="none" stroke="#94a3b8" stroke-width="8" stroke-dasharray="10,6"/>
  <!-- Sizing callouts -->
  <text x="150" y="114" font-family="sans-serif" font-size="12" font-weight="bold" fill="#14532d">Flange &amp; Reinforced Bite Block</text>
  <text x="415" y="135" font-family="sans-serif" font-size="12" font-weight="bold" fill="#334155">Curved Pharyngeal Channel</text>
  <text x="165" y="352" font-family="monospace" font-size="12" fill="#475569">Size measured from central incisors / corner of mouth to angle of mandible</text>
        """,
    ),

    # 17. Lumbar Puncture / Spinal Needle (Quincke Bevel with Removable Stylet)
    "inst-lp-needle.svg": _instrument_shell(
        "DIAGNOSTIC PROCEDURE INSTRUMENT  |  22G (BLACK HUB) WITH REMOVABLE STYLET",
        """
  <!-- Translucent hub -->
  <path d="M 105 160 L 185 172 L 185 212 L 105 224 Z" fill="#1e293b" stroke="#0f172a" stroke-width="2.5"/>
  <rect x="85" y="172" width="22" height="40" rx="4" fill="#334155" stroke="#0f172a" stroke-width="2"/>
  <!-- Long hollow metallic shaft (90 mm) -->
  <rect x="185" y="187" width="435" height="10" fill="url(#metal)" stroke="#475569" stroke-width="1.6"/>
  <!-- Sharp bevel tip -->
  <polygon points="620,187 652,197 620,197" fill="#cbd5e1" stroke="#334155" stroke-width="1.6"/>
  <!-- Partially withdrawn inner stylet shown below for clarity -->
  <rect x="135" y="274" width="32" height="24" rx="4" fill="#0f172a"/>
  <line x1="167" y1="286" x2="625" y2="286" stroke="#64748b" stroke-width="4" stroke-linecap="round"/>
  <text x="110" y="142" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1e293b">Needle Hub (22G)</text>
  <text x="565" y="172" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1e293b">Quincke Bevel</text>
  <text x="235" y="324" font-family="sans-serif" font-size="12" font-weight="bold" fill="#475569">Removable Inner Stylet (prevents epidermal plug / epidermoid tumour)</text>
        """,
    ),

    # 18. Giemsa Blood Film: P. falciparum Malaria (multiple delicate ring forms, accolé form, banana gametocyte)
    "heme-malaria-ring.svg": _micro_shell(
        "GIEMSA THIN PERIPHERAL BLOOD FILM (100x OIL IMMERSION)  |  FEBRILE CHILD",
        "#f5f3ff",
        "#ddd6fe",
        """
  <!-- Multiple pink-lilac RBCs -->
  <g fill="#f5d0fe" stroke="#c084fc" stroke-width="2">
    <circle cx="215" cy="155" r="28"/><circle cx="285" cy="135" r="28"/><circle cx="365" cy="145" r="28"/>
    <circle cx="435" cy="175" r="28"/><circle cx="200" cy="235" r="28"/><circle cx="275" cy="225" r="28"/>
    <circle cx="350" cy="235" r="28"/><circle cx="425" cy="255" r="28"/><circle cx="245" cy="315" r="28"/>
    <circle cx="330" cy="325" r="28"/><circle cx="405" cy="330" r="28"/>
  </g>
  <!-- Infected RBC #1: Double delicate ring trophozoites ("headphone" double chromatin dots) -->
  <circle cx="270" cy="220" r="8" fill="none" stroke="#3b82f6" stroke-width="2"/>
  <circle cx="264" cy="214" r="2.6" fill="#be123c"/><circle cx="276" cy="214" r="2.6" fill="#be123c"/>
  <circle cx="286" cy="234" r="7" fill="none" stroke="#3b82f6" stroke-width="2"/>
  <circle cx="281" cy="229" r="2.5" fill="#be123c"/>
  <!-- Infected RBC #2: Accolé (appliqué) marginal ring on RBC rim -->
  <path d="M 380 124 Q 391 135 388 148" fill="none" stroke="#2563eb" stroke-width="2.5"/>
  <circle cx="388" cy="136" r="3" fill="#be123c"/>
  <!-- Infected RBC #3: Ring form -->
  <circle cx="212" cy="154" r="8" fill="none" stroke="#3b82f6" stroke-width="2"/>
  <circle cx="206" cy="148" r="2.6" fill="#be123c"/>
  <!-- Infected RBC #4: Double rings -->
  <circle cx="342" cy="232" r="7" fill="none" stroke="#3b82f6" stroke-width="2"/>
  <circle cx="337" cy="227" r="2.4" fill="#be123c"/>
  <circle cx="360" cy="244" r="7" fill="none" stroke="#3b82f6" stroke-width="2"/>
  <circle cx="355" cy="239" r="2.4" fill="#be123c"/>
  <!-- Classic BANANA / CRESCENT-SHAPED GAMETOCYTE in center-bottom -->
  <path d="M 295 305 Q 340 278 380 315 Q 338 308 295 305 Z" fill="#6366f1" stroke="#312e81" stroke-width="2"/>
  <ellipse cx="338" cy="300" rx="11" ry="5" fill="#9f1239"/>
  <circle cx="334" cy="299" r="2" fill="#0f172a"/><circle cx="342" cy="301" r="2" fill="#0f172a"/>
        """,
    ),

    # 19. Sickle Cell Peripheral Blood Film (Drepanocytes / sickled cells, target cells, Howell-Jolly body)
    "heme-sickle-cell.svg": _micro_shell(
        "LEISHMAN PERIPHERAL BLOOD SMEAR  |  ADOLESCENT WITH BONE PAIN &amp; JAUNDICE",
        "#fdf2f8",
        "#fbcfe8",
        """
  <!-- Normal & hypochromic RBCs -->
  <g fill="#f9a8d4" stroke="#db2777" stroke-width="1.8">
    <circle cx="215" cy="155" r="25"/><circle cx="395" cy="145" r="25"/><circle cx="205" cy="295" r="25"/>
    <circle cx="435" cy="285" r="25"/>
  </g>
  <!-- Target Cells (codocytes — bullseye) -->
  <g>
    <circle cx="310" cy="150" r="26" fill="#fbcfe8" stroke="#be185d" stroke-width="2"/>
    <circle cx="310" cy="150" r="15" fill="#fdf2f8"/>
    <circle cx="310" cy="150" r="8" fill="#db2777"/>

    <circle cx="365" cy="325" r="26" fill="#fbcfe8" stroke="#be185d" stroke-width="2"/>
    <circle cx="365" cy="325" r="15" fill="#fdf2f8"/>
    <circle cx="365" cy="325" r="8" fill="#db2777"/>
  </g>
  <!-- RBC with Howell-Jolly Body (dark purple nuclear remnant = hyposplenism/autosplenectomy) -->
  <circle cx="265" cy="335" r="25" fill="#f9a8d4" stroke="#db2777" stroke-width="1.8"/>
  <circle cx="275" cy="328" r="5" fill="#4c1d95"/>
  <!-- Classic Irreversible SICKLE CELLS (Drepanocytes — crescent/oat shapes) -->
  <g fill="#be185d" stroke="#831843" stroke-width="1.8">
    <path d="M 225 225 Q 275 185 325 225 Q 275 210 225 225 Z"/>
    <path d="M 340 205 Q 395 235 425 185 Q 388 215 340 205 Z"/>
    <path d="M 275 268 Q 332 295 382 252 Q 330 272 275 268 Z"/>
    <path d="M 190 245 Q 230 265 262 232 Q 225 248 190 245 Z"/>
  </g>
        """,
    ),

    # 20. Ziehl-Neelsen Sputum Smear: Bright red/pink beaded Acid-Fast Bacilli on methylene-blue background
    "micro-afb-zn.svg": _micro_shell(
        "ZIEHL–NEELSEN (ZN) SPUTUM SMEAR  |  100x OIL IMMERSION",
        "#dbeafe",
        "#93c5fd",
        """
  <!-- Blue background epithelial / inflammatory cell nuclei & mucus strands -->
  <g fill="#60a5fa" opacity="0.45">
    <ellipse cx="235" cy="180" rx="42" ry="26"/><ellipse cx="410" cy="285" rx="48" ry="30"/>
    <circle cx="295" cy="315" r="22"/><circle cx="390" cy="165" r="20"/>
  </g>
  <g stroke="#3b82f6" stroke-width="2" opacity="0.35" fill="none">
    <path d="M 165 245 Q 275 215 470 255"/><path d="M 185 280 Q 320 255 455 310"/>
  </g>
  <!-- Slender bright red-magenta beaded rods (Acid-Fast Bacilli), some in classic V/cording pairs -->
  <g stroke="#e11d48" stroke-width="3.6" stroke-linecap="round">
    <line x1="255" y1="195" x2="288" y2="182"/>
    <line x1="292" y1="215" x2="322" y2="232"/>
    <line x1="316" y1="228" x2="346" y2="212"/>
    <line x1="352" y1="175" x2="380" y2="195"/>
    <line x1="242" y1="258" x2="274" y2="266"/>
    <line x1="318" y1="274" x2="350" y2="262"/>
    <line x1="365" y1="248" x2="395" y2="255"/>
    <line x1="372" y1="262" x2="404" y2="245"/>
    <line x1="285" y1="305" x2="312" y2="322"/>
  </g>
        """,
    ),

    # 21. CSF Gram Stain: Intracellular Gram-Negative Kidney-Bean Diplococci inside PMNs (Meningitis Belt)
    "micro-gram-diplococci.svg": _micro_shell(
        "CSF GRAM STAIN (100x)  |  NORTHERN NIGERIA DRY-SEASON FEVER &amp; NECK STIFFNESS",
        "#fff7ed",
        "#fed7aa",
        """
  <!-- Large Polymorphonuclear Neutrophils (PMNs) with pink cytoplasm & dark purple multi-lobed nuclei -->
  <g>
    <!-- PMN 1 (center) -->
    <circle cx="315" cy="225" r="64" fill="#fecdd3" stroke="#fb7185" stroke-width="2" opacity="0.8"/>
    <path d="M 278 205 Q 295 178 320 198 Q 342 182 355 208 Q 345 235 322 225 Q 305 248 282 228 Z" fill="#6b21a8" opacity="0.82"/>
    <!-- Intracellular pink-red kidney-bean DIPLOCOCCI inside PMN 1 -->
    <g fill="#e11d48">
      <ellipse cx="322" cy="252" rx="5.5" ry="3.5"/><ellipse cx="332" cy="254" rx="5.5" ry="3.5"/>
      <ellipse cx="292" cy="254" rx="5.5" ry="3.5"/><ellipse cx="302" cy="256" rx="5.5" ry="3.5"/>
      <ellipse cx="348" cy="236" rx="5.5" ry="3.5"/><ellipse cx="358" cy="238" rx="5.5" ry="3.5"/>
    </g>

    <!-- PMN 2 (upper left) -->
    <circle cx="215" cy="160" r="46" fill="#fecdd3" stroke="#fb7185" stroke-width="2" opacity="0.78"/>
    <path d="M 190 150 Q 208 130 228 148 Q 240 165 222 175 Q 198 175 190 150 Z" fill="#6b21a8" opacity="0.8"/>
    <g fill="#e11d48">
      <ellipse cx="222" cy="186" rx="5" ry="3.2"/><ellipse cx="231" cy="188" rx="5" ry="3.2"/>
    </g>

    <!-- PMN 3 (lower right) -->
    <circle cx="415" cy="295" r="52" fill="#fecdd3" stroke="#fb7185" stroke-width="2" opacity="0.78"/>
    <path d="M 386 284 Q 408 265 432 280 Q 445 302 422 315 Q 395 312 386 284 Z" fill="#6b21a8" opacity="0.8"/>
    <g fill="#e11d48">
      <ellipse cx="408" cy="326" rx="5" ry="3.2"/><ellipse cx="418" cy="328" rx="5" ry="3.2"/>
      <ellipse cx="436" cy="272" rx="5" ry="3.2"/><ellipse cx="445" cy="274" rx="5" ry="3.2"/>
    </g>
    <!-- Few extracellular diplococci -->
    <g fill="#e11d48">
      <ellipse cx="402" cy="175" rx="5" ry="3.2"/><ellipse cx="411" cy="177" rx="5" ry="3.2"/>
      <ellipse cx="242" cy="312" rx="5" ry="3.2"/><ellipse cx="251" cy="314" rx="5" ry="3.2"/>
    </g>
  </g>
        """,
    ),

    # 22. Paediatric MUAC Tape reading 10.6 cm (RED zone <11.5 cm)
    "paeds-muac-sam.svg": _instrument_shell(
        "PAEDIATRIC ANTHROPOMETRY SCREENING  |  16-MONTH-OLD CHILD (LEFT MID-UPPER ARM)",
        """
  <!-- Colour-coded Shakir / UNICEF MUAC tape -->
  <!-- Red zone: <11.5 cm -->
  <rect x="65" y="155" width="240" height="78" rx="6" fill="#dc2626" stroke="#7f1d1d" stroke-width="2.5"/>
  <!-- Yellow zone: 11.5 - 12.5 cm -->
  <rect x="305" y="155" width="115" height="78" fill="#facc15" stroke="#854d0e" stroke-width="2.5"/>
  <!-- Green zone: >=12.5 cm -->
  <rect x="420" y="155" width="275" height="78" rx="6" fill="#16a34a" stroke="#14532d" stroke-width="2.5"/>
  <!-- Millimetre ruler ticks & cm numbers -->
  <g stroke="#ffffff" stroke-width="2" font-family="monospace" font-size="15" font-weight="bold" fill="#ffffff">
    <line x1="115" y1="155" x2="115" y2="180"/><text x="104" y="205">9.5</text>
    <line x1="175" y1="155" x2="175" y2="180"/><text x="160" y="205">10.5</text>
    <line x1="245" y1="155" x2="245" y2="180"/><text x="230" y="205">11.0</text>
    <line x1="305" y1="155" x2="305" y2="186"/><text x="288" y="205" fill="#0f172a">11.5</text>
    <line x1="420" y1="155" x2="420" y2="186"/><text x="402" y="205">12.5</text>
    <line x1="535" y1="155" x2="535" y2="180"/><text x="520" y="205">13.5</text>
    <line x1="640" y1="155" x2="640" y2="180"/><text x="625" y="205">14.5</text>
  </g>
  <!-- Reading Window Pointer locked at 10.6 cm -->
  <rect x="172" y="138" width="44" height="112" rx="6" fill="none" stroke="#0f172a" stroke-width="5"/>
  <polygon points="194,112 182,134 206,134" fill="#0f172a"/>
  <text x="148" y="102" font-family="monospace" font-size="16" font-weight="bold" fill="#991b1b">READING: 10.6 cm</text>
  <!-- Clinical footnote -->
  <text x="72" y="295" font-family="sans-serif" font-size="13" font-weight="bold" fill="#334155">Mid-point between acromion and olecranon of non-dominant arm</text>
  <text x="72" y="318" font-family="sans-serif" font-size="12" fill="#475569">Child also has bilateral pitting pedal oedema (+) and poor appetite.</text>
        """,
    ),

    # 23. Direct Ophthalmoscopy / Fundoscopy: Bilateral Papilloedema
    "oph-papilloedema.svg": _micro_shell(
        "DIRECT OPHTHALMOSCOPY (RIGHT FUNDUS)  |  SEVERE MORNING HEADACHE &amp; VOMITING",
        "#ea580c",
        "#7c2d12",
        """
  <!-- Retinal background warmth -->
  <circle cx="320" cy="230" r="180" fill="#c2410c"/>
  <!-- Macula (darker orange temporal) -->
  <circle cx="425" cy="240" r="24" fill="#9a3412" opacity="0.85"/>
  <circle cx="425" cy="240" r="6" fill="#7c2d12"/>
  <!-- Markedly SWOLLEN, HYPERAEMIC OPTIC DISC with BLURRED elevated margins (halo) -->
  <circle cx="245" cy="225" r="56" fill="#fb923c" opacity="0.72"/>
  <circle cx="245" cy="225" r="40" fill="#fde047" opacity="0.82"/>
  <circle cx="245" cy="225" r="26" fill="#fef08a" opacity="0.9"/>
  <!-- Dilated, tortuous engorged retinal veins + arteries emerging & dipping over swollen disc rim -->
  <g fill="none" stroke-linecap="round">
    <path d="M 245 225 Q 270 150 365 110" stroke="#7f1d1d" stroke-width="7"/>
    <path d="M 245 225 Q 280 295 385 345" stroke="#7f1d1d" stroke-width="7"/>
    <path d="M 245 225 Q 190 165 145 135" stroke="#7f1d1d" stroke-width="6"/>
    <path d="M 245 225 Q 185 280 140 325" stroke="#7f1d1d" stroke-width="6"/>
    <!-- Arteries (narrower brighter red) -->
    <path d="M 245 225 Q 290 168 380 140" stroke="#dc2626" stroke-width="3.2"/>
    <path d="M 245 225 Q 300 285 405 322" stroke="#dc2626" stroke-width="3.2"/>
  </g>
  <!-- Peripapillary flame-shaped haemorrhages & cotton-wool exudates -->
  <g fill="#991b1b">
    <path d="M 218 178 L 228 164 L 235 182 Z"/><path d="M 274 268 L 292 276 L 278 286 Z"/>
    <path d="M 205 256 L 192 272 L 214 270 Z"/><path d="M 272 178 L 288 168 L 285 186 Z"/>
  </g>
  <ellipse cx="294" cy="212" rx="9" ry="5" fill="#fef9c3" opacity="0.9"/>
        """,
    ),

    # 24. Anatomy Steeplechase: Circle of Willis (Pin 'X' on Anterior Communicating Artery)
    "anat-circle-of-willis.svg": _instrument_shell(
        "ANATOMY / PRIMARIES STEEPLECHASE  |  BASE OF BRAIN ARTERIAL POLYGON",
        """
  <!-- Faint brain base outline -->
  <ellipse cx="380" cy="215" rx="220" ry="150" fill="#fef2f2" stroke="#fecaca" stroke-width="2"/>
  <!-- Arterial system in vivid anatomical red -->
  <g stroke="#dc2626" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <!-- Vertebral arteries joining into Basilar artery -->
    <path d="M 335 352 L 380 315 L 425 352" stroke-width="7"/>
    <line x1="380" y1="315" x2="380" y2="245" stroke-width="10"/>
    <!-- Posterior Cerebral Arteries (PCA) -->
    <path d="M 380 245 Q 335 235 285 268" stroke-width="7"/>
    <path d="M 380 245 Q 425 235 475 268" stroke-width="7"/>
    <!-- Posterior Communicating Arteries (PCom) -->
    <line x1="332" y1="242" x2="322" y2="188" stroke-width="4.5"/>
    <line x1="428" y1="242" x2="438" y2="188" stroke-width="4.5"/>
    <!-- Internal Carotid Arteries (ICA) stumps & Middle Cerebral Arteries (MCA) -->
    <circle cx="322" cy="188" r="10" fill="#b91c1c"/>
    <circle cx="438" cy="188" r="10" fill="#b91c1c"/>
    <path d="M 322 188 Q 255 182 205 155" stroke-width="8"/>
    <path d="M 438 188 Q 505 182 555 155" stroke-width="8"/>
    <!-- Anterior Cerebral Arteries (ACA A1 & A2) -->
    <path d="M 322 188 L 358 135 L 352 75" stroke-width="6.5"/>
    <path d="M 438 188 L 402 135 L 408 75" stroke-width="6.5"/>
    <!-- Anterior Communicating Artery (ACom) — PINNED 'X' -->
    <line x1="358" y1="135" x2="402" y2="135" stroke="#991b1b" stroke-width="6.5"/>
  </g>
  <!-- Pin X marker on Anterior Communicating Artery -->
  <circle cx="380" cy="135" r="12" fill="#facc15" stroke="#713f12" stroke-width="3"/>
  <text x="374" y="140" font-family="sans-serif" font-size="14" font-weight="bold" fill="#713f12">X</text>
  <!-- Pin Y marker on MCA -->
  <circle cx="255" cy="174" r="11" fill="#38bdf8" stroke="#0c4a6e" stroke-width="2.5"/>
  <text x="250" y="179" font-family="sans-serif" font-size="13" font-weight="bold" fill="#0c4a6e">Y</text>
  <text x="530" y="345" font-family="monospace" font-size="12" fill="#475569">Inferior (ventral) view of cerebrum</text>
        """,
    ),
}


def main() -> None:
    for fname, content in SVGS.items():
        path = OUT_DIR / fname
        path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Generated {len(SVGS)} clinical SVG spotter plates in {OUT_DIR}")


if __name__ == "__main__":
    main()
