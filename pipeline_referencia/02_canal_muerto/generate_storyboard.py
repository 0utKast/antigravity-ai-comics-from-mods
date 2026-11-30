"""Builds the complete 38-page bilingual ES/EN storyboard JSON for Dead Channel (Issue #02).

Creates comic_storyboard.json covering Prologue (Kabuki 2077 / 1986-X Sarcophagus),
Phase 0 (Grey Dock & Test Sector Zero), Acts I-IV (The Broken Beacon, Dr. Koga's Clinic,
Sensora Pyramid, Solstice Orbital Spire, Ivory Villa, Deep Grid -480m, The Ash Shore
& Synthesis Ending), Epilogue & Back Cover across 14 non-repeating layouts.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

COMIC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(COMIC_DIR))
from comic_engine import LAYOUTS, validate_storyboard  # noqa: E402


def p(
    frame_id: str,
    ts: float,
    crop: list[float],
    prompt_b: str,
    preset: str = "night_ink",
    balloons: list[dict] | None = None,
    anchor: list[float] | None = None,
    strength_b: float | None = None,
    control_b: float | None = None,
    neg_b: str = "",
    raw_erase_boxes: list[list[float]] | None = None,
) -> dict:
    d: dict = {
        "frame_id": frame_id,
        "ts": ts,
        "crop": crop,
        "prompt_b": prompt_b,
        "preset": preset,
        "balloons": balloons or [],
    }
    if anchor is not None:
        d["anchor"] = anchor
    if strength_b is not None:
        d["strength_b"] = strength_b
    if control_b is not None:
        d["control_b"] = control_b
    if neg_b:
        d["neg_b"] = neg_b
    if raw_erase_boxes:
        d["raw_erase_boxes"] = raw_erase_boxes
    return d


def sp(
    speaker: str,
    pos: list[float],
    es: str,
    en: str,
    btype: str = "speech",
    tail: list[float] | None = None,
    max_w: float = 0.56,
    font_px: int = 11,
    rot: float = 0,
) -> dict:
    d: dict = {
        "type": btype,
        "speaker": speaker,
        "pos": pos,
        "max_w": max_w,
        "font_px": font_px,
        "text": {"es": es, "en": en},
    }
    if tail is not None:
        d["tail"] = tail
    if rot:
        d["rot"] = rot
    return d


def cap(pos: list[float], es: str, en: str, max_w: float = 0.64, font_px: int = 11) -> dict:
    return {
        "type": "caption",
        "pos": pos,
        "max_w": max_w,
        "font_px": font_px,
        "text": {"es": es, "en": en},
    }


def sfx(pos: list[float], es: str, en: str, font_px: int = 24, rot: float = -7) -> dict:
    return {
        "type": "sfx",
        "pos": pos,
        "max_w": 0.45,
        "font_px": font_px,
        "rot": rot,
        "text": {"es": es, "en": en},
    }


def build_pages() -> list[dict]:
    pages: list[dict] = []

    # P01: FRONT COVER (cover_full_bleed)
    pages.append({
        "id": "p01_cover",
        "layout": "cover_full_bleed",
        "hide_page_num": True,
        "chrome": {
            "kind": "front_cover",
            "issue": {"es": "NÚMERO #02 • NOVELA GRÁFICA", "en": "ISSUE #02 • GRAPHIC NOVEL"},
            "series": {"es": "ARCHIVOS DE NIGHT CITY • 2077", "en": "NIGHT CITY ARCHIVES • 2077"},
            "title": {"es": "CANAL MUERTO", "en": "DEAD CHANNEL"},
            "subtitle": {"es": "LA CINTA DE 1984", "en": "THE 1984 TAPE"},
            "tagline": {
                "es": "El cielo sobre el puerto tenía el color de un televisor sintonizado en un canal muerto.",
                "en": "The sky above the port was the color of a television tuned to a dead channel.",
            },
        },
        "panels": [
            p(
                "cov_greydock_payphone", 170.0, [0.24, 0.06, 0.78, 0.84],
                "noir cyberpunk glowing amber copper telephone booth in heavy green acid rain wet concrete dock alley",
                preset="cover_heroic", anchor=[0.5, 0.45],
                raw_erase_boxes=[[0.32, 0.13, 0.68, 0.23]],
            )
        ],
    })

    # P02: CAST DOSSIER (dossier_cast)
    pages.append({
        "id": "p02_dossier",
        "layout": "dossier_cast",
        "page_num": 2,
        "running_head": {"es": "EXPEDIENTE CONFIDENCIAL // 1984–2077", "en": "CLASSIFIED DOSSIER // 1984–2077"},
        "chrome": {
            "kind": "dossier_header",
            "heading": {"es": "DRAMATIS PERSONAE", "en": "DRAMATIS PERSONAE"},
            "subheading": {
                "es": "Sin red inalámbrica. Solo cobre viejo, cinta analógica y cuatro horas amputadas.",
                "en": "Zero wireless carrier. Only old copper, magnetic tape, and four erased hours.",
            },
            "card_labels": [
                {"name": "REIKO «SABLE» SATO", "role": {"es": "Escolta táctico • Ópticas selladas al hueso", "en": "Tactical escort • Bone-sealed optics"}},
                {"name": "CORONEL MERCER", "role": {"es": "División Ginebra • Mecenas de ojos rotos", "en": "Geneva Division • Hollowed patron"}},
                {"name": "TERCERA ELENA VANE-KURODA", "role": {"es": "Heredera de Mnemos • Villa Marfil (Órbita)", "en": "Mnemos heiress • Ivory Villa (Orbit)"}},
                {"name": "CLARA", "role": {"es": "Mensajera de La Rejilla • Refugiada en 1984", "en": "Grid courier • Hidden in 1984"}},
            ],
        },
        "panels": [
            p("dc_sable_portrait", 717.0, [0.34, 0.12, 0.68, 0.76],
              "cyberpunk woman mercenary wearing dark leather jacket and sealed black mirror visor sunglasses in neon diner booth",
              preset="dialogue_clean", anchor=[0.5, 0.28]),
            p("dc_mercer_portrait", 1060.0, [0.32, 0.12, 0.68, 0.78],
              "hardened older military officer in tactical coat standing inside dark concrete bunker chamber",
              preset="dialogue_clean", anchor=[0.5, 0.28]),
            p("dc_elena_portrait", 1900.0, [0.34, 0.14, 0.66, 0.78],
              "aristocratic cyberpunk woman standing in emerald-lit luxury orbital penthouse overlooking rain wall",
              preset="dialogue_clean", anchor=[0.5, 0.28]),
            p("dc_clara_portrait", 2370.0, [0.36, 0.12, 0.66, 0.78],
              "young cyberpunk woman standing calm in misty grey coastal fog near warm amber beacon light",
              preset="dialogue_clean", anchor=[0.5, 0.28]),
            p("dc_dossier_teaser", 100.0, [0.16, 0.12, 0.76, 0.80],
              "armored 1986 magnetic tape sarcophagus console glowing under rainy green graffiti overpass bridge",
              preset="night_ink", anchor=[0.5, 0.5],
              balloons=[cap([0.04, 0.14],
                            "PRÓLOGO — KABUKI 2077: Bajo el puente descansa la cinta viva de Vance «Cero» Kovacs.",
                            "PROLOGUE — KABUKI 2077: Beneath the bridge hums Vance 'Zero' Kovacs's living 1984 tape.",
                            max_w=0.88, font_px=11)]),
        ],
    })

    # P03: PROLOGUE — KABUKI 1986-X SARCOPHAGUS (chapter_opener_3)
    pages.append({
        "id": "p03_prologue_kabuki",
        "layout": "chapter_opener_3",
        "page_num": 3,
        "running_head": {"es": "PRÓLOGO // SARCÓFAGO 1986-X", "en": "PROLOGUE // 1986-X SARCOPHAGUS"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "PRÓLOGO", "en": "PROLOGUE"},
            "title": {"es": "EL VESTIGIO BAJO EL PUENTE", "en": "RELIC UNDER THE OVERPASS"},
            "location": {"es": "KABUKI, WATSON // NIGHT CITY 2077", "en": "KABUKI, WATSON // NIGHT CITY 2077"},
        },
        "panels": [
            p("kabuki_rain_01", 50.0, [0.16, 0.10, 0.76, 0.80],
              "dark rainy concrete alley underpass in cyberpunk city glowing green and crimson neon",
              preset="night_ink",
              balloons=[cap([0.04, 0.72],
                            "Año 2077. Bajo el hormigón húmedo de Kabuki sobrevive un vestigio anterior al DataKrash.",
                            "Year 2077. Under Kabuki's wet concrete rests an impossibility older than the DataKrash.",
                            max_w=0.80)]),
            p("kabuki_console_02", 80.0, [0.18, 0.12, 0.74, 0.80],
              "heavy industrial military tape deck sarcophagus glowing amber on concrete wall with red painted emblem",
              preset="night_ink",
              balloons=[
                  sp("V", [0.06, 0.08],
                     "Cinta magnética pura. Cero antenas y cinco cajones cerrados bajo llave de cobre.",
                     "Pure magnetic reel. Zero antennas, and five steel drawers sealed by copper.",
                     tail=[0.48, 0.62], max_w=0.84),
              ]),
            p("kabuki_crt_03", 120.0, [0.06, 0.12, 0.72, 0.72],
              "retro 1984 green phosphor monochrome CRT computer terminal displaying classified dossier text",
              preset="scope_precision",
              balloons=[
                  cap([0.06, 0.74],
                      "Expedientes 1984: Vance Kovacs, vaquero de consola expulsado de La Rejilla tras un apagón.",
                      "1984 File: Vance Kovacs — elite console cowboy exiled from The Grid after a toxic blackout.",
                      max_w=0.86),
              ]),
        ],
    })

    # P04: PHASE 0 — EXILE IN FLESH / GREY DOCK (dialogue_5_top_wide)
    pages.append({
        "id": "p04_p0_greydock",
        "layout": "dialogue_5_top_wide",
        "page_num": 4,
        "dark_paper": True,
        "running_head": {"es": "FASE 0 // DÁRSENA GRIS, OCT. 1984", "en": "PHASE 0 // GREY DOCK, OCT. 1984"},
        "panels": [
            p("p0_wake_alley", 150.0, [0.16, 0.10, 0.76, 0.82],
              "claustrophobic rainy brutalist dock alley glowing cold cyan mist at night",
              preset="night_ink",
              balloons=[cap([0.04, 0.08],
                            "PISTA CERO — OCTUBRE DE 1984: Despiertas dentro de la piel rota de Vance Kovacs. Red inalámbrica: SIN SEÑAL.",
                            "TRACK ZERO — OCTOBER 1984: Waking inside Vance Kovacs's bruised skin. Wireless Net: NO CARRIER.",
                            max_w=0.84)]),
            p("p0_booth_walk", 170.0, [0.24, 0.08, 0.74, 0.82],
              "glowing warm orange coin payphone booth shining through dark pouring rain in concrete corridor",
              preset="night_ink",
              raw_erase_boxes=[[0.32, 0.13, 0.68, 0.23]],
              balloons=[cap([0.05, 0.68],
                            "El cielo tiene el color de un televisor en un canal muerto.",
                            "Sky like a television tuned to a dead channel.", max_w=0.84)]),
            p("p0_booth_approach", 190.0, [0.24, 0.10, 0.74, 0.82],
              "close up of illuminated glass coin phone booth pulsing amber against brutalist dock rain",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.08],
                           "Una micotoxina me quemó la médula. Sin Clara, sin red y sin créditos.",
                           "Mycotoxin fried my spine. No Clara, no Grid, not even pocket change.",
                           btype="whisper", tail=[0.48, 0.62], max_w=0.84)]),
            p("p0_payphone_ring", 210.0, [0.28, 0.14, 0.72, 0.62],
              "retro coin telephone handset glowing red sparks in misty alley darkness",
              preset="night_ink",
              balloons=[sfx([0.12, 0.18], "¡RRRIING!", "RRRIING!", font_px=26, rot=-8)]),
            p("p0_alley_silence", 230.0, [0.22, 0.10, 0.74, 0.59],
              "dark rainy dock street corridor echoing footsteps near glowing payphone glass",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.64],
                           "¿Quién hace sonar cabinas de monedas bajo un apagón total?",
                           "Who rings coin booths inside a total blackout?",
                           tail=[0.42, 0.45], max_w=0.84)]),
        ],
    })

    # P05: PHASE 0 — RIME ON THE COPPER LINE (grid_4_classic)
    pages.append({
        "id": "p05_p0_payphone",
        "layout": "grid_4_classic",
        "page_num": 5,
        "dark_paper": True,
        "running_head": {"es": "FASE 0 // LÍNEA DE COBRE", "en": "PHASE 0 // COPPER LANDLINE"},
        "panels": [
            p("p0_rime_01", 240.0, [0.24, 0.12, 0.72, 0.62],
              "cyberpunk payphone handset booth drenched in dark crimson acid rain shadows",
              preset="night_ink",
              balloons=[sp("ESCARCHA", [0.06, 0.06],
                           "Por fin descuelgas, Cero. Llámame Escarcha. No busques aire: conmuto líneas físicas de cobre.",
                           "Pick up at last, Zero. Call me Rime. Don't scan the air—I switch bare copper trunks.",
                           btype="holo", tail=[0.50, 0.56], max_w=0.86)]),
            p("p0_rime_02", 260.0, [0.24, 0.12, 0.72, 0.62],
              "close view of glowing retro coin telephone booth in pouring rain at midnight",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.66],
                           "Tres clínicas dijeron que la toxina me expulsó de La Rejilla para siempre.",
                           "Three clinics said the toxin locked me out of The Grid forever.",
                           tail=[0.46, 0.48], max_w=0.84)]),
            p("p0_rime_03", 280.0, [0.24, 0.12, 0.72, 0.62],
              "neon crimson rain streaks washing over amber payphone booth glass",
              preset="night_ink",
              balloons=[sp("ESCARCHA", [0.06, 0.08],
                           "Mi cliente pagará al Dr. Koga para soldar puentes criogénicos de grafeno en tu médula...",
                           "My patron will fund Dr. Koga to graft cryo-graphene bridges onto your spine...",
                           btype="holo", tail=[0.50, 0.54], max_w=0.86)]),
            p("p0_rime_04", 320.0, [0.24, 0.12, 0.72, 0.62],
              "moody payphone handset glowing in dark wet alley corridor",
              preset="night_ink",
              balloons=[sp("ESCARCHA", [0.06, 0.62],
                           "...si pruebas por cable en Ataúd 44 que tu corteza aguanta sin freírse.",
                           "...if a hardwire run from Coffin 44 proves your cortex won't fry.",
                           btype="holo", tail=[0.46, 0.44], max_w=0.86)]),
        ],
    })

    # P06: PHASE 0 — COFFIN 44 CAPSULE (asymmetric_4_hero_left)
    pages.append({
        "id": "p06_p0_coffin44",
        "layout": "asymmetric_4_hero_left",
        "page_num": 6,
        "running_head": {"es": "FASE 0 // ATAÚD 44", "en": "PHASE 0 // COFFIN 44"},
        "panels": [
            p("p0_coffin_corridor", 350.0, [0.18, 0.10, 0.74, 0.82],
              "narrow dark brutalist cyberpunk capsule hotel corridor with eerie green mist",
              preset="night_ink",
              balloons=[cap([0.06, 0.72],
                            "Catorce días de impago. Aire viciado a estaño viejo rumbo al cubículo 44.",
                            "Fourteen days overdue. Stale solder air down the corridor to Coffin 44.",
                            max_w=0.86)]),
            p("p0_coffin_crt", 370.0, [0.22, 0.14, 0.74, 0.82],
              "tiny cyberpunk capsule room with glowing green phosphor CRT computer monitor on metal desk",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.08],
                           "El aviso de embargo... y una nota térmica bajo el tubo.",
                           "Eviction notice... and a thermal slip tucked under the CRT.",
                           tail=[0.50, 0.56], max_w=0.86)]),
            p("p0_coffin_note", 380.0, [0.26, 0.16, 0.74, 0.82],
              "close up of green retro CRT screen and small physical data cartridge on dark table",
              preset="scope_precision",
              balloons=[cap([0.06, 0.66],
                            "«La señal de Clara no cayó a cero; alguien le cambió el canal hacia arriba.»",
                            "'Clara's carrier never dropped to zero; someone shifted her channel upward.'",
                            max_w=0.86)]),
            p("p0_coffin_jack", 400.0, [0.20, 0.14, 0.74, 0.82],
              "hand holding diagnostic Kuang-0 ROM cartridge beside hardwired wall jack in green gloom",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.66],
                           "Cartucho Kuang-0 dentro. Veamos si mi cabeza aguanta otra vez el pulso de La Rejilla.",
                           "Kuang-0 ROM slotted. Time to see if my skull still holds The Grid's pulse.",
                           tail=[0.42, 0.42], max_w=0.86)]),
        ],
    })

    # P07: PHASE 0 — TEST SECTOR ZERO (-320 m) (cinema_widescreen_3)
    pages.append({
        "id": "p07_p0_test_grid",
        "layout": "cinema_widescreen_3",
        "page_num": 7,
        "dark_paper": True,
        "running_head": {"es": "FASE 0 // LA REJILLA (-320 m)", "en": "PHASE 0 // THE GRID (-320 m)"},
        "panels": [
            p("p0_grid_entry", 420.0, [0.16, 0.10, 0.76, 0.82],
              "monochrome cyan geometric cyberspace catwalk floating inside pitch black digital abyss",
              preset="flight_vista",
              balloons=[cap([0.04, 0.08],
                            "SECTOR DE PRUEBA CERO (-320 m): Por primera vez en un año, Vance abandona el peso de la carne.",
                            "TEST SECTOR ZERO (-320 m): For the first time in a year, Vance sheds the weight of flesh.",
                            max_w=0.82)]),
            p("p0_grid_walk", 440.0, [0.18, 0.12, 0.76, 0.82],
              "glowing cyan geometric cyberspace walkway stretching toward tall crystalline data monolith",
              preset="flight_vista",
              balloons=[sp("ESCARCHA", [0.06, 0.12],
                           "Enlace cableado estable. Dispara el pulso en el Nodo de Hielo; tu futuro cirujano mide tu corteza.",
                           "Hardwire link stable. Fire the calibration pulse at the ICE Node; your surgeon is watching.",
                           btype="holo", tail=[0.52, 0.56], max_w=0.82)]),
            p("p0_grid_calib", 460.0, [0.22, 0.12, 0.76, 0.82],
              "bright red and cyan crystalline cyberspace data node pulsing at end of geometric bridge",
              preset="action_high",
              balloons=[
                  sfx([0.56, 0.16], "¡ZZZAP!", "ZZZAP!", font_px=26, rot=6),
                  sp("ESCARCHA", [0.06, 0.62],
                     "Lectura limpia al 100 %. El cliente acaba de aprobar el quirófano del doctor Koga.",
                     "100% clean readout. Our patron just cleared Dr. Koga's cryo bay for tonight.",
                     btype="holo", tail=[0.48, 0.44], max_w=0.82),
              ]),
        ],
    })

    # P08: PHASE 0 RETURN & TRACK 01 TO BAR (dialogue_5_mid_wide)
    pages.append({
        "id": "p08_p0_exit_kisaragi",
        "layout": "dialogue_5_mid_wide",
        "page_num": 8,
        "running_head": {"es": "CIERRE FASE 0 // PISTA 01", "en": "PHASE 0 END // TRACK 01"},
        "panels": [
            p("p0_kabuki_end", 100.0, [0.18, 0.10, 0.74, 0.75],
              "armored magnetic tape sarcophagus glowing amber in rainy Watson underpass",
              preset="night_ink",
              balloons=[cap([0.05, 0.08],
                            "Cajón 01 desbloqueado: pistola icónica «Aguja de Kisaragi».",
                            "Drawer 01 unlocked: Iconic pistol 'Kisaragi Needle'.", max_w=0.86)]),
            p("p0_v_kabuki", 70.0, [0.18, 0.12, 0.74, 0.82],
              "wet asphalt alley beside 1986-X magnetic reel terminal bathed in crimson shadow",
              preset="night_ink",
              balloons=[sp("V", [0.06, 0.64],
                           "Alguien le prometió nervios nuevos a cambio de un golpe. Carguemos la Pista Uno.",
                           "Someone offered him new nerves for one job. Load Track One.",
                           tail=[0.48, 0.44], max_w=0.86)]),
            p("p0_track1_rain", 480.0, [0.16, 0.12, 0.76, 0.82],
              "torrential cyberpunk rain falling in teal concrete courtyard toward glowing dock doorway",
              preset="night_ink",
              balloons=[cap([0.04, 0.10],
                            "PISTA UNO — EL PACTO DE LOS NERVIOS: Regresas a Dársena Gris. El fideicomiso exige cerrar el trato cara a cara antes de la anestesia.",
                            "TRACK ONE — THE NERVE PACT: Back in Grey Dock's downpour. The trust demands face-to-face terms before cutting.",
                            max_w=0.88)]),
            p("p0_arch_west", 500.0, [0.22, 0.12, 0.74, 0.82],
              "glowing warm orange doorway under dark rainy concrete viaduct arch",
              preset="night_ink",
              balloons=[sp("ESCARCHA", [0.06, 0.62],
                           "Cruza el arco oeste al bar El Faro Roto. Habla con Vasko en la barra.",
                           "Cross the west arch into The Broken Beacon. Talk to Vasko at the bar.",
                           btype="holo", max_w=0.86)]),
            p("p0_beacon_ext", 570.0, [0.16, 0.12, 0.76, 0.82],
              "rainy neon bar storefront sign glowing cyan in gritty Night City side street",
              preset="night_ink",
              balloons=[cap([0.06, 0.70],
                            "EL FARO ROTO — Territorio neutral del muelle.",
                            "THE BROKEN BEACON — Dock's last neutral ground.", max_w=0.86)]),
        ],
    })

    # P09: ACT I — THE BROKEN BEACON OPENER (chapter_opener_3)
    pages.append({
        "id": "p09_a1_beacon_vasko",
        "layout": "chapter_opener_3",
        "page_num": 9,
        "running_head": {"es": "ACTO I // EL FARO ROTO", "en": "ACT I // THE BROKEN BEACON"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO I", "en": "ACT I"},
            "title": {"es": "EL PACTO DE LOS NERVIOS", "en": "THE NERVE PACT"},
            "location": {"es": "BAR EL FARO ROTO // DÁRSENA GRIS", "en": "THE BROKEN BEACON // GREY DOCK"},
        },
        "panels": [
            p("a1_beacon_street", 590.0, [0.16, 0.10, 0.76, 0.82],
              "warm smoky cyberpunk dive bar interior counter glowing neon signs and liquor shelves",
              preset="night_ink",
              balloons=[cap([0.04, 0.72],
                            "Humo de tabaco sintético y viejos tableros donde nadie graba conversaciones.",
                            "Synthetic tobacco smoke and old timber where nobody bugs the tables.", max_w=0.80)]),
            p("a1_vasko_bar", 600.0, [0.28, 0.12, 0.72, 0.82],
              "gruff veteran cyberpunk bartender standing behind counter lined with glowing bottles and TV screens",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("VASKO", [0.06, 0.06],
                           "Ojos quemados de consola y paso de exiliado... Escarcha me llamó por el fijo hace diez minutos.",
                           "Burned console eyes and an exile's walk... Rime rang my landline ten minutes ago.",
                           tail=[0.52, 0.44], max_w=0.86)]),
            p("a1_vasko_look", 610.0, [0.28, 0.12, 0.72, 0.62],
              "weathered bartender leaning forward across bar counter in moody neon dive bar lighting",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("VASKO", [0.06, 0.64],
                           "Dicen en el muelle que esta noche entras en el quirófano del doctor Koga.",
                           "Word on the dock says you hit Dr. Koga's cryo table tonight.",
                           tail=[0.50, 0.42], max_w=0.86)]),
        ],
    })

    # P10: ACT I — VASKO WARNINGS ABOUT GORO & SABLE (dialogue_5_bot_wide)
    pages.append({
        "id": "p10_a1_vasko_talk",
        "layout": "dialogue_5_bot_wide",
        "page_num": 10,
        "running_head": {"es": "ACTO I // ADVERTENCIA DE VASKO", "en": "ACT I // VASKO'S WARNING"},
        "panels": [
            p("a1_vasko_q1", 620.0, [0.34, 0.16, 0.68, 0.62],
              "cyberpunk bartender speaking grimly beneath glowing dive bar TV screens",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("CERO", [0.05, 0.06],
                           "Hay tipos armados tapando el callejón trasero. ¿Matones del cliente?",
                           "Armed thugs blocking the back alley. Your patron's muscle?",
                           tail=[0.46, 0.82], max_w=0.88)]),
            p("a1_vasko_a1", 630.0, [0.34, 0.16, 0.68, 0.62],
              "veteran bartender shaking his head behind bar shelves under red neon light",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("VASKO", [0.05, 0.58],
                           "Goro y Mako, del mismo sindicato que te envenenó. Temen que recuerdes todo al despertar.",
                           "Goro and Mako—same syndicate that poisoned you. Scared stiff you'll remember everything.",
                           tail=[0.48, 0.38], max_w=0.88)]),
            p("a1_vasko_q2", 650.0, [0.34, 0.16, 0.68, 0.62],
              "bartender pointing toward quiet corner booth inside smoky bar",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("VASKO", [0.05, 0.06],
                           "Esa mujer es Reiko «Sable» Sato: ópticas selladas al hueso. Nadie la hackea jamás.",
                           "That woman's Reiko 'Sable' Sato—bone-sealed optics. Unhackable.",
                           tail=[0.50, 0.44], max_w=0.88)]),
            p("a1_vasko_a2", 670.0, [0.34, 0.16, 0.68, 0.62],
              "serious cyberpunk bartender talking low across dim mahogany counter",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("VASKO", [0.05, 0.58],
                           "Koga es el único capaz de devolverte a La Rejilla... pero nadie paga eso gratis.",
                           "Koga can rebuild your spine for The Grid... nobody pays that bill for charity.",
                           tail=[0.48, 0.38], max_w=0.88)]),
            p("a1_sable_wait", 717.0, [0.26, 0.12, 0.72, 0.80],
              "wide dive bar booth where cool cyberpunk woman with dark visor glasses waits under red neon wall",
              preset="dialogue_clean", anchor=[0.5, 0.35],
              balloons=[sp("SABLE", [0.05, 0.66],
                           "Siéntate despacio y deja las manos a la vista, Kovacs.",
                           "Sit down slow and keep your hands where I can see them, Kovacs.",
                           tail=[0.48, 0.42], max_w=0.82)]),
        ],
    })

    # P11: ACT I — SABLE CONTRACT IN THE VELVET BOOTH (asymmetric_4_hero_right)
    pages.append({
        "id": "p11_a1_sable_booth",
        "layout": "asymmetric_4_hero_right",
        "page_num": 11,
        "running_head": {"es": "ACTO I // CONTRATO CON SABLE", "en": "ACT I // SABLE'S CONTRACT"},
        "panels": [
            p("a1_sable_pitch", 730.0, [0.30, 0.12, 0.70, 0.76],
              "woman mercenary with sealed dark shades leaning across red vinyl booth in moody bar",
              preset="dialogue_clean", anchor=[0.5, 0.32],
              balloons=[sp("SABLE", [0.04, 0.08],
                           "El Coronel Mercer paga ahora tu cirugía con Koga y borra tus deudas. A cambio haces un solo golpe cableado... y eres libre.",
                           "Colonel Mercer pays Koga's cryo bill and wipes your tab today. One hardwired heist after recovery... and you walk free.",
                           tail=[0.50, 0.46], max_w=0.82)]),
            p("a1_sable_clara_clue", 760.0, [0.34, 0.14, 0.68, 0.62],
              "close portrait of tactical female mercenary in dark jacket beneath vintage bar posters",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CERO", [0.06, 0.60],
                           "Tu abrigo lleva el albarán aéreo de mensajería privada de Clara.",
                           "Your lapel carries Clara's private courier air-freight code.",
                           tail=[0.48, 0.42], max_w=0.88)]),
            p("a1_sable_reply", 800.0, [0.34, 0.14, 0.68, 0.62],
              "woman in sealed black shades glaring steadily over booth table",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("SABLE", [0.06, 0.08],
                           "El blanco que asaltamos guarda los archivos de vuelo de aquella noche.",
                           "The vault we hit also holds every classified flight log from that night.",
                           tail=[0.50, 0.46], max_w=0.88)]),
            p("a1_sable_key", 830.0, [0.30, 0.12, 0.70, 0.78],
              "tactical operative sliding copper electrical key across wooden booth table under neon",
              preset="dialogue_clean", anchor=[0.5, 0.35],
              balloons=[
                  sp("CERO", [0.06, 0.06],
                     "Trato cerrado. Dame la llave del relé.",
                     "Deal. Toss me that relay key.", tail=[0.30, 0.85], max_w=0.80),
                  sp("SABLE", [0.08, 0.66],
                     "Sobrecarga la caja de alta tensión a la derecha y fríe a Goro. Nos vemos en la clínica.",
                     "Overload the high-voltage box on your right and fry Goro. See you below.",
                     tail=[0.50, 0.44], max_w=0.84),
              ]),
        ],
    })

    # P12: ACT I — GORO ALLEY AMBUSH & HIGH-VOLTAGE RELAY (action_diagonal_4)
    pages.append({
        "id": "p12_a1_alley_ambush",
        "layout": "action_diagonal_4",
        "page_num": 12,
        "dark_paper": True,
        "running_head": {"es": "ACTO I // EMBOSCADA EN EL PATIO", "en": "ACT I // FREIGHT YARD AMBUSH"},
        "panels": [
            p("a1_alley_goro", 862.0, [0.16, 0.12, 0.74, 0.80],
              "armed syndicate thugs blocking rainy dark industrial freight yard beneath glowing KOGA sign",
              preset="action_high",
              balloons=[
                  cap([0.04, 0.08], "EMPALME 02 — PATIO DE MERCANCÍAS.", "SPLICE 02 — FREIGHT SERVICE YARD.", max_w=0.60),
                  sp("GORO", [0.34, 0.56],
                     "¡Quieto, rata de consola! ¡Rompedle las manos antes de que entre!",
                     "Hold it, console rat! Break his hands before he touches that clinic!",
                     tail=[0.62, 0.42], max_w=0.58),
              ]),
            p("a1_alley_blast", 874.5, [0.18, 0.08, 0.76, 0.80],
              "explosive electrical copper relay capacitor showering golden orange sparks in dark rainy alley",
              preset="action_high",
              balloons=[
                  sfx([0.12, 0.14], "¡KKKRAKKK!", "KKKRAKKK!", font_px=26, rot=-10),
                  cap([0.06, 0.68],
                      "Puente de alta tensión sobrecargado: arco de cobre sobre el asfalto mojado.",
                      "High-voltage capacitor blown—copper arc straight across wet asphalt.", max_w=0.86),
              ]),
            p("a1_alley_clear", 884.5, [0.18, 0.10, 0.76, 0.80],
              "rainy street exterior glowing blue KOGA neon letters above steel clinic entrance",
              preset="night_ink",
              balloons=[sp("SABLE", [0.08, 0.62],
                           "Patio despejado, Kovacs. Buenos reflejos incluso antes de operarte.",
                           "Yard clean, Kovacs. Sharp reflexes even before surgery.",
                           btype="holo", max_w=0.82)]),
            p("a1_clinic_door", 887.0, [0.22, 0.10, 0.74, 0.82],
              "weathered blue steel cellar door glowing under flickering neon KOGA pharmacy sign",
              preset="night_ink",
              balloons=[sp("CERO", [0.08, 0.10],
                           "Puerta norte hacia el sótano del doctor Koga. Hora de recuperar mis nervios.",
                           "North cellar door to Dr. Koga's basement. Time to buy back my nerves.",
                           tail=[0.46, 0.60], max_w=0.80)]),
        ],
    })

    # P13: ACT I — DESCENT TO KOGA'S CRYOGENIC BAY (cinema_widescreen_3)
    pages.append({
        "id": "p13_a1_koga_descent",
        "layout": "cinema_widescreen_3",
        "page_num": 13,
        "running_head": {"es": "ACTO I // CLÍNICA DE KOGA", "en": "ACT I // KOGA'S NERVE CLINIC"},
        "panels": [
            p("a1_koga_hatch", 892.0, [0.18, 0.10, 0.74, 0.82],
              "cold underground concrete stairwell doorway glowing cyan sterilization lights",
              preset="night_ink",
              balloons=[cap([0.04, 0.08],
                            "EMPALME 03 — SÓTANO CLÍNICO: Aquí no entran diagnósticos por red; solo bisturíes y nitrógeno líquido.",
                            "SPLICE 03 — CLINICAL BASEMENT: Zero network diagnostics here—only scalpels and liquid nitrogen.",
                            max_w=0.84)]),
            p("a1_koga_bay_wide", 897.0, [0.16, 0.12, 0.76, 0.82],
              "clandestine underground cyberpunk operating room lit by eerie cyan fluorescent lamps and surgical monitor",
              preset="night_ink",
              balloons=[sp("KOGA", [0.06, 0.62],
                           "Sobre el acero, Kovacs. Vamos a soldar puentes de grafeno directamente sobre tu médula.",
                           "Onto the steel, Kovacs. Time to weld graphene bridges straight onto your burned dorsal roots.",
                           tail=[0.62, 0.46], max_w=0.82)]),
            p("a1_koga_table", 902.0, [0.18, 0.12, 0.76, 0.82],
              "high tech cryogenic operating theater bed surrounded by glowing green diagnostic monitors and cables",
              preset="dialogue_clean",
              balloons=[sp("CERO", [0.06, 0.10],
                           "Hágalo limpio, doctor. Llevo un año atrapado escuchando estática en mi propia carne.",
                           "Make it clean, Doc. Spent a year trapped inside this body listening to dead static.",
                           tail=[0.42, 0.62], max_w=0.82)]),
        ],
    })

    # P14: ACT I — CRYO-GRAPHENE SURGERY & 4 ERASED HOURS (rapid_6_grid)
    pages.append({
        "id": "p14_a1_koga_surgery",
        "layout": "rapid_6_grid",
        "page_num": 14,
        "running_head": {"es": "ACTO I // LAS 4 HORAS BORRADAS", "en": "ACT I // FOUR ERASED HOURS"},
        "panels": [
            p("a1_koga_prep", 920.0, [0.22, 0.14, 0.74, 0.80],
              "clandestine surgeon bending over illuminated operating rig in cold cyan clinical room",
              preset="dialogue_clean",
              balloons=[sp("KOGA", [0.06, 0.08],
                           "Sin anestesia inalámbrica. Extirpo el tejido necrosado...",
                           "Zero wireless sedation. Stripping dead tissue...", tail=[0.50, 0.56], max_w=0.86)]),
            p("a1_koga_weld", 940.0, [0.22, 0.14, 0.74, 0.80],
              "surgical lamp rays illuminating cryogenic medical monitors in clandestine operating bay",
              preset="action_high",
              balloons=[
                  sfx([0.10, 0.16], "¡HSSSH—!", "HSSSH—!", font_px=22, rot=-6),
                  cap([0.06, 0.68], "Injerto criogénico de grafeno.", "Cryo-graphene neural weld.", max_w=0.86),
              ]),
            p("a1_koga_done", 950.0, [0.22, 0.14, 0.74, 0.80],
              "operating room monitor console glowing bright aqua blue after surgical procedure",
              preset="dialogue_clean",
              balloons=[sp("KOGA", [0.06, 0.08],
                           "Puentes sellados: 48 horas limpias de ancho de banda total.",
                           "Bridges sealed: 48 clean hours of full Grid bandwidth.", tail=[0.50, 0.56], max_w=0.86)]),
            p("a1_koga_secret", 960.0, [0.22, 0.14, 0.74, 0.80],
              "clinician whispering grimly beside glowing blue terminal inside sterile basement",
              preset="dialogue_clean",
              balloons=[sp("KOGA", [0.06, 0.06],
                           "Pero oye esto bajo: alguien te amputó con bisturí exactamente 4 horas de memoria.",
                           "Keep your voice low: someone surgically excised exactly 4 hours of memory.",
                           btype="whisper", tail=[0.50, 0.56], max_w=0.86)]),
            p("a1_koga_crt_scan", 1000.0, [0.06, 0.12, 0.72, 0.72],
              "green phosphor CRT medical dossier displaying synaptic scan and surgical excision logs",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.68],
                           "¿Cuatro horas exactas alrededor de la última noche de Clara...?",
                           "Four exact hours cut right around the night Clara vanished...?",
                           tail=[0.46, 0.44], max_w=0.86)]),
            p("a1_koga_backdoor", 1030.0, [0.22, 0.14, 0.74, 0.82],
              "heavy industrial bulkhead leading from cyan clinic into amber lit blind backroom",
              preset="night_ink",
              balloons=[sp("KOGA", [0.06, 0.64],
                           "Técnica de alta división corporativa. Pasa... y no bajes la guardia ahí dentro.",
                           "Top-tier corp scalpel work. Step through... and stay sharp in there.",
                           tail=[0.48, 0.44], max_w=0.86)]),
        ],
    })

    # P15: ACT I — COLONEL MERCER'S BLIND CHAMBER (dialogue_5_top_wide)
    pages.append({
        "id": "p15_a1_mercer_deal",
        "layout": "dialogue_5_top_wide",
        "page_num": 15,
        "running_head": {"es": "ACTO I // CORONEL MERCER", "en": "ACT I // COLONEL MERCER"},
        "panels": [
            p("a1_mercer_room", 1040.0, [0.16, 0.12, 0.76, 0.82],
              "windowless brutalist concrete interrogation room glowing warm sodium yellow light",
              preset="night_ink",
              balloons=[cap([0.04, 0.08],
                            "EMPALME 04 — ESTANCIA CIEGA: Sin ventanas ni cobertura. El oficial que pagó tus nervios aguarda.",
                            "SPLICE 04 — BLIND CHAMBER: Zero windows, zero carrier. The officer who bought your nerves awaits.",
                            max_w=0.84)]),
            p("a1_mercer_greet", 1060.0, [0.30, 0.12, 0.70, 0.78],
              "authoritative scarred military officer in coat standing inside dim sodium-lit concrete bunker",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MERCER", [0.06, 0.08],
                           "Nervios al 100 %, Kovacs. Un asalto en Sensora, un cartucho ROM... y eres dueño de tu vida.",
                           "Nerves at 100%, Kovacs. One raid into Sensora, one ROM cassette... and your life is yours.",
                           tail=[0.50, 0.44], max_w=0.86)]),
            p("a1_mercer_q1", 1080.0, [0.32, 0.12, 0.68, 0.62],
              "close portrait of grim veteran officer leaning slightly forward in amber concrete shadows",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MERCER", [0.06, 0.62],
                           "Sensora es de mi propia División Ginebra. Dentro retienen a Elias «Hex» Ward.",
                           "Sensora belongs to my own Geneva Division. Inside, they hold Elias 'Hex' Ward.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("a1_mercer_q2", 1110.0, [0.32, 0.12, 0.68, 0.62],
              "tense faceoff with secretive military commander refusing medical questions",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CERO", [0.06, 0.06],
                           "¿Ginebra me amputó cuatro horas de vida para tapar lo de Clara?",
                           "Did Geneva cut four hours out of my skull to bury Clara?",
                           tail=[0.48, 0.82], max_w=0.86)]),
            p("a1_mercer_handoff", 1140.0, [0.28, 0.12, 0.72, 0.76],
              "military commander sliding covert black magnetic tape toward camera inside concrete vault",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[
                  sp("MERCER", [0.05, 0.06],
                     "Saca a Ward y lee tú mismo sus registros de vuelo. Sable cubrirá tu entrada por SimStim.",
                     "Pull Ward out and read the flight logs yourself. Sable will overwatch via wired SimStim.",
                     tail=[0.48, 0.44], max_w=0.88),
              ]),
        ],
    })

    # P16: ACT I CLOSURE — ELECTRODES & SABLE'S MIRROR (grid_4_classic)
    pages.append({
        "id": "p16_a1_return_mirror",
        "layout": "grid_4_classic",
        "page_num": 16,
        "running_head": {"es": "CIERRE ACTO I // ESPEJO DE SABLE", "en": "ACT I END // SABLE'S MIRROR"},
        "panels": [
            p("a1_electrodes", 1150.0, [0.22, 0.14, 0.74, 0.80],
              "cyberpunk clinical workstation with glowing telemetry cables inside sterile basement",
              preset="dialogue_clean",
              balloons=[sp("ESCARCHA", [0.06, 0.08],
                           "Ancho de banda sináptico verificado al 100 % sin fuga térmica. Ya vuelves a ser Vance Kovacs.",
                           "Synaptic bandwidth verified at 100% zero leak. Welcome back, Vance Kovacs.",
                           btype="holo", max_w=0.86)]),
            p("a1_kabuki_back", 1180.0, [0.16, 0.10, 0.76, 0.82],
              "dark rainy concrete overpass alley glowing red wall stencil beside 1986-X console",
              preset="night_ink",
              balloons=[cap([0.06, 0.68],
                            "De regreso bajo el puente de Kabuki en 2077.",
                            "Snapping back under Kabuki overpass in 2077.", max_w=0.84)]),
            p("a1_crate2_open", 1190.0, [0.18, 0.12, 0.76, 0.82],
              "second steel drawer of 1986-X sarcophagus open under warm amber light",
              preset="night_ink",
              balloons=[cap([0.06, 0.08],
                            "Cajón 02 abierto: pistola tecnológica icónica «Espejo de Sable».",
                            "Drawer 02 open: Iconic tech pistol 'Sable's Mirror'.", max_w=0.86)]),
            p("a1_track2_load", 1200.0, [0.18, 0.10, 0.74, 0.79],
              "armored magnetic reel deck ready to load Track Two under rain-slicked concrete",
              preset="night_ink",
              balloons=[sp("V", [0.06, 0.66],
                           "Ahora manda asaltar la bóveda de su propia división por Elias Ward. Carguemos la Pista Dos.",
                           "Now he sends Zero to rob his own division's vault for Hex. Load Track Two.",
                           tail=[0.46, 0.44], max_w=0.86)]),
        ],
    })

    # P17: ACT II — THE SENSORA PYRAMID OPENER (chapter_opener_3)
    pages.append({
        "id": "p17_a2_sensora_entry",
        "layout": "chapter_opener_3",
        "page_num": 17,
        "running_head": {"es": "ACTO II // LA PIRÁMIDE SENSORA", "en": "ACT II // THE SENSORA PYRAMID"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO II", "en": "ACT II"},
            "title": {"es": "LA PIRÁMIDE SENSORA", "en": "THE SENSORA PYRAMID"},
            "location": {"es": "CIUDADELA FARADAY // DIVISIÓN GINEBRA", "en": "FARADAY CITADEL // GENEVA DIVISION"},
        },
        "panels": [
            p("a2_faraday_hall", 1220.0, [0.16, 0.10, 0.76, 0.82],
              "subterranean copper-shielded Faraday technical bunker corridor lit by crimson security lamps",
              preset="night_ink",
              balloons=[cap([0.04, 0.72],
                            "PISTA DOS — Triple blindaje Faraday: ninguna señal entra ni sale. Abajo aguarda la División Ginebra.",
                            "TRACK TWO — Triple copper Faraday shielding: zero airwaves enter. Geneva Division patrols below.",
                            max_w=0.82)]),
            p("a2_ctrl_deck", 1230.0, [0.18, 0.12, 0.76, 0.82],
              "industrial cyber-control room desk covered with glowing blue coaxial switches and bulkhead view",
              preset="night_ink",
              balloons=[sp("SABLE", [0.06, 0.08],
                           "Esta operación va fuera de cadena de mando; si nos ven abajo, abren fuego.",
                           "Black ops off the chain of command—if Mercer's own patrols spot us below, they shoot to kill.",
                           tail=[0.66, 0.64], max_w=0.86)]),
            p("a2_sable_deck", 1250.0, [0.28, 0.12, 0.72, 0.80],
              "tactical woman operative standing arms crossed beneath red corridor lights inside subterranean facility",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("SABLE", [0.06, 0.62],
                           "Corta la torreta Kuang-0 por coaxial y ábreme la esclusa inferior.",
                           "Kill the Kuang-0 turret by coax and blow the lower airlock.",
                           tail=[0.50, 0.42], max_w=0.86)]),
        ],
    })

    # P18: ACT II — SIMSTIM 440x440 & CCTV HIJACK (asymmetric_4_hero_left)
    pages.append({
        "id": "p18_a2_simstim_cctv",
        "layout": "asymmetric_4_hero_left",
        "page_num": 18,
        "running_head": {"es": "ACTO II // ENLACE SIMSTIM 440×440", "en": "ACT II // 440×440 SIMSTIM LINK"},
        "panels": [
            p("a2_sable_down", 1280.0, [0.28, 0.12, 0.72, 0.80],
              "female black-ops soldier preparing breach in crimson-lit Sensora Faraday bulkhead",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("SABLE", [0.06, 0.08],
                           "Bajo a la esclusa. Activa mi enlace SimStim en esa consola y barre las cámaras CAM-01 y CAM-02.",
                           "Dropping to the airlock. Patch my SimStim link from that desk and sweep CAM-01 & CAM-02.",
                           tail=[0.50, 0.44], max_w=0.86)]),
            p("a2_coax_console", 1305.0, [0.16, 0.08, 0.78, 0.78],
              "bright emerald glowing coaxial computer console linking live surveillance cameras",
              preset="scope_precision",
              balloons=[sp("ESCARCHA", [0.06, 0.08],
                           "Línea coaxial fija. Ya ves a través de los ojos de Sable.",
                           "Coax locked. Now riding straight behind Sable's optics.",
                           btype="holo", max_w=0.88)]),
            p("a2_simstim_hud", 1330.0, [0.775, 0.565, 0.932, 0.770],
              "retro green cyberpunk CRT tactical SimStim HUD monitor showing waveform bars and camera index",
              preset="scope_precision",
              balloons=[sp("SABLE", [0.06, 0.62],
                           "Canal limpio. ¡Apaga esa torreta!",
                           "Feed clean. Shut that turret down!", btype="holo", max_w=0.86)]),
            p("a2_hatch_unlocked", 1340.0, [0.18, 0.10, 0.76, 0.82],
              "tall high-security blue-steel vault hallway opened below glaring neon overhead bars",
              preset="action_high",
              balloons=[
                  sfx([0.58, 0.16], "¡KLANK!", "KLANK!", font_px=24, rot=5),
                  sp("ESCARCHA", [0.06, 0.68],
                     "Torreta desconectada y cerrojo magnético abierto. Al ataque.",
                     "Turret offline and magnetic lock disengaged. Move in.",
                     btype="holo", max_w=0.76),
              ]),
        ],
    })

    # P19: ACT II — GENEVA SECURITY GALLERY FIREFIGHT (action_diagonal_4)
    pages.append({
        "id": "p19_a2_gallery_firefight",
        "layout": "action_diagonal_4",
        "page_num": 19,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // GALERÍA DE SEGURIDAD", "en": "ACT II // SECURITY GALLERY"},
        "panels": [
            p("a2_hall_breach", 1378.0, [0.16, 0.12, 0.75, 0.82],
              "cyberpunk tech precision rifle aimed down gleaming cyan and crimson high security vault corridor",
              preset="action_high",
              balloons=[
                  cap([0.04, 0.08], "EMPALME 05 — GALERÍA CRIOGÉNICA.", "SPLICE 05 — CRYOGENIC GALLERY.", max_w=0.60),
                  sp("GINEBRA", [0.30, 0.60],
                     "¡Intrusión cableada! ¡Abran fuego y sellen la bóveda!",
                     "Hardwire breach! Open fire and seal the vault!",
                     tail=[0.60, 0.42], max_w=0.62),
              ]),
            p("a2_hall_ads", 1380.5, [0.16, 0.12, 0.75, 0.82],
              "close first-person iron sight tech sniper shot blasting red-armored corporate trooper",
              preset="action_high",
              balloons=[sfx([0.12, 0.14], "¡BZZT-BLAM!", "BZZT-BLAM!", font_px=25, rot=-9)]),
            p("a2_hall_push", 1388.0, [0.16, 0.12, 0.75, 0.82],
              "gunfight smoke and glowing digital scope reticle locking onto security guard in dark hall",
              preset="action_high",
              balloons=[sfx([0.48, 0.68], "¡KRAK!", "KRAK!", font_px=24, rot=7)]),
            p("a2_vault_portal", 1405.0, [0.18, 0.10, 0.76, 0.82],
              "heavy vault steel doorway glowing intense red alarm light over icy polished floor",
              preset="night_ink",
              balloons=[sp("SABLE", [0.06, 0.68],
                           "Galería limpia, Cero. Entra en la cámara helada, saca el cartucho ROM y conéctalo.",
                           "Hall clear. Step into the cryo bay, pull Hex's ROM cartridge and slot it in.",
                           tail=[0.30, 0.45], max_w=0.84)]),
        ],
    })

    # P20: ACT II — CRYOGENIC VAULT & ELIAS "HEX" WARD (cinema_widescreen_3)
    pages.append({
        "id": "p20_a2_vault_hex",
        "layout": "cinema_widescreen_3",
        "page_num": 20,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // BÓVEDA DE ELIAS «HEX» WARD", "en": "ACT II // ELIAS 'HEX' WARD'S VAULT"},
        "panels": [
            p("a2_vault_vapor", 1410.0, [0.16, 0.10, 0.76, 0.82],
              "dense swirling icy white cryogenic vapor engulfing futuristic black data monolith pedestal",
              preset="flight_vista",
              balloons=[cap([0.04, 0.08],
                            "EMPALME 06 — BÓVEDA CRIOGÉNICA: Columnas de vapor helado envuelven la mente prisionera de Elias «Hex» Ward.",
                            "SPLICE 06 — CRYOGENIC VAULT: Plumes of white vapor shroud the frozen mind of Elias 'Hex' Ward.",
                            max_w=0.86)]),
            p("a2_vault_pedestal", 1430.0, [0.18, 0.10, 0.75, 0.82],
              "bright glowing cyan cryogenic pedestal altar holding silicon memory cassette in vault center",
              preset="night_ink",
              balloons=[cap([0.06, 0.70],
                            "El maestro que enseñó a Cero a conquistar La Rejilla, reducido a un casete de solo lectura de 1984.",
                            "Zero's master who taught him to ride The Grid—reduced to a 1984 Read-Only silicon cassette.",
                            max_w=0.86)]),
            p("a2_hex_plug", 1450.0, [0.16, 0.14, 0.76, 0.82],
              "glowing turquoise cybernetic control console inside misty dark blue server vault",
              preset="scope_precision",
              balloons=[sp("HEX", [0.06, 0.10],
                           "¿Esos pulsos rápidos son de Vance Kovacs? ¡Hijo de perra... mira que sacarme de una nevera de Ginebra!",
                           "Those fast pulses belong to Vance Kovacs?! Son of a bitch—coming to haul me out of Geneva's freezer!",
                           btype="holo", max_w=0.86)]),
        ],
    })

    # P21: ACT II — BIOLOGICAL FIREWALL & CLARA'S FLIGHT (dialogue_5_mid_wide)
    pages.append({
        "id": "p21_a2_hex_reveal",
        "layout": "dialogue_5_mid_wide",
        "page_num": 21,
        "running_head": {"es": "ACTO II // GIRO 1: EL CORTAFUEGOS", "en": "ACT II // TWIST #1: BIOLOGICAL FIREWALL"},
        "panels": [
            p("a2_hex_rom_q", 1470.0, [0.18, 0.14, 0.76, 0.62],
              "glowing blue vault console displaying hexadecimal memory telemetry inside dark server chamber",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.08],
                           "¿Sigues vivo ahí dentro, maestro?",
                           "Are you truly alive inside that silicon, Hex?",
                           tail=[0.46, 0.56], max_w=0.86)]),
            p("a2_hex_rom_oath", 1490.0, [0.18, 0.14, 0.76, 0.62],
              "turquoise illuminated server bank terminal humming under cold vault fog",
              preset="scope_precision",
              balloons=[sp("HEX", [0.06, 0.08],
                           "Morí hace dos años. Solo conservo recuerdos congelados... júrame que al acabar borrarás mi cartucho.",
                           "Died two years ago. Zero new memories—swear you'll wipe my cassette clean when we're done.",
                           btype="holo", max_w=0.88)]),
            p("a2_hex_twist1", 1520.0, [0.18, 0.14, 0.76, 0.62],
              "dramatic wide glowing blue vault control desk blinking urgent warning telemetry",
              preset="blackwall_red",
              balloons=[sp("HEX", [0.04, 0.10],
                           "¡Maldito Mercer! Tu toxina no fue azar: rozaste el proyecto MNEMOS y usaron la lesión como CORTAFUEGOS BIOLÓGICO... ¡y esa madrugada llevaron a Clara en lanzadera a VILLA MARFIL, en órbita sobre AGUJA SOLSTICIO!",
                           "Mercer you bastard! Your poisoning wasn't street trash—you grazed Project MNEMOS and they used the lesion as a BIOLOGICAL FIREWALL... and hauled Clara to IVORY VILLA aboard SOLSTICE ORBITAL SPIRE!",
                           btype="holo", max_w=0.90, font_px=11)]),
            p("a2_hex_accept", 1550.0, [0.18, 0.14, 0.76, 0.62],
              "glowing aqua console panel beside cryogenic fog ducts",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.60],
                           "Juro que te apagaré en paz, maestro. Vámonos a 200 kilómetros de altura.",
                           "Swear I'll pull your plug in peace. Next stop: 200 kilometers up.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("a2_hex_warn", 1560.0, [0.18, 0.14, 0.76, 0.62],
              "blue data deck flashing warning amber lights inside Sensora vault",
              preset="night_ink",
              balloons=[sp("HEX", [0.06, 0.08],
                           "Y ten mil ojos con esa voz de cabina llamada Escarcha: tiene demasiada prisa por abrir la órbita.",
                           "And watch that payphone voice named Rime—she's way too eager to crack orbit wide open.",
                           btype="holo", max_w=0.88)]),
        ],
    })

    # P22: ACT II — OMEGA PURGE SQUAD & HEX'S FIREWALL (action_diagonal_4)
    pages.append({
        "id": "p22_a2_omega_purge",
        "layout": "action_diagonal_4",
        "page_num": 22,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // PURGA OMEGA", "en": "ACT II // OMEGA PURGE"},
        "panels": [
            p("a2_purge_alarm", 1568.0, [0.16, 0.12, 0.75, 0.82],
              "combat rifle ADS aiming through white smoke as Geneva purge troopers flood cryogenic doorway",
              preset="action_high",
              balloons=[
                  sfx([0.10, 0.14], "¡ALARMA OMEGA!", "OMEGA ALARM!", font_px=22, rot=-6),
                  sp("GINEBRA", [0.22, 0.64],
                     "¡Robo clase cero! ¡Eliminen a los intrusos antes de que salgan!",
                     "Class-Zero construct theft! Purge teams, shoot to kill!", max_w=0.72),
              ]),
            p("a2_purge_fire", 1580.5, [0.16, 0.12, 0.75, 0.82],
              "close explosive rifle fire sparks illuminating dark armored trooper in vault ambush",
              preset="action_high",
              balloons=[sp("SABLE", [0.06, 0.08],
                           "¡Aguanta el pasillo mientras abro el conducto norte!",
                           "Hold the choke while I blow the north extraction duct!",
                           tail=[0.66, 0.64], max_w=0.84)]),
            p("a2_purge_smoke", 1593.0, [0.16, 0.12, 0.75, 0.82],
              "gunsmoke billowing beneath red warning lights as mercenary covers escape corridor",
              preset="action_high",
              balloons=[sp("SABLE", [0.06, 0.64],
                           "¡Conducto libre! Guarda ese cartucho frío bajo el abrigo y fuera!",
                           "Duct clear! Tuck that cold ROM inside your coat and move!",
                           tail=[0.42, 0.42], max_w=0.84)]),
            p("a2_kabuki_crate3", 1630.0, [0.18, 0.10, 0.74, 0.78],
              "1986-X Kabuki vault drawer three unlocked beneath rainy green bridge shadows",
              preset="night_ink",
              raw_erase_boxes=[[0.36, 0.13, 0.65, 0.22]],
              balloons=[cap([0.04, 0.08],
                            "CIERRE ACTO II — Cajón 03: fusil de precisión «Cortafuegos de Hex». Destino: órbita terrestre.",
                            "ACT II END — Drawer 03: Iconic tech rifle 'Hex's Firewall'. Next destination: high orbit.",
                            max_w=0.86)]),
        ],
    })

    # P23: ACT III — SOLSTICE ORBITAL SPIRE OPENER (chapter_opener_3)
    pages.append({
        "id": "p23_a3_solstice_arrive",
        "layout": "chapter_opener_3",
        "page_num": 23,
        "running_head": {"es": "ACTO III // AGUJA SOLSTICIO (200 km)", "en": "ACT III // SOLSTICE SPIRE (200 km)"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO III", "en": "ACT III"},
            "title": {"es": "AGUJA SOLSTICIO Y VILLA MARFIL", "en": "SOLSTICE SPIRE & IVORY VILLA"},
            "location": {"es": "ÓRBITA BAJA // 200 KM SOBRE EL PACÍFICO", "en": "LOW ORBIT // 200 KM ABOVE PACIFIC"},
        },
        "panels": [
            p("a3_orbital_corridor", 1660.0, [0.16, 0.10, 0.76, 0.82],
              "sterile white illuminated orbital space station corridor with armored bulkheads",
              preset="flight_vista",
              balloons=[cap([0.04, 0.72],
                            "PISTA TRES — 200 kilómetros sobre el Pacífico. Tras la esclusa espacial espera el Coronel Mercer.",
                            "TRACK THREE — 200 km above the Pacific. Beyond the pressurized bulkhead waits Colonel Mercer.",
                            max_w=0.82)]),
            p("a3_sable_solstice", 1680.0, [0.22, 0.12, 0.74, 0.82],
              "Sable waiting alert inside white orbital station hatchway checking perimeter",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("SABLE", [0.06, 0.08],
                           "Mercer lleva media hora inmóvil ante el cristal sin responder a sus códigos. Algo grave se le ha roto.",
                           "Mercer's been frozen at the viewport for thirty minutes ignoring all callsigns. Something broke in him.",
                           tail=[0.42, 0.56], max_w=0.86)]),
            p("a3_mercer_stare", 1700.0, [0.28, 0.12, 0.72, 0.80],
              "hollowed military officer standing rigid inside dim metallic space station observation room",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MERCER", [0.06, 0.64],
                           "Desde aquí Night City parece una placa base olvidada... ¿Tú también oyes un hueco vacío?",
                           "From up here Night City looks like a forgotten motherboard... Do you hear a blank gap too?",
                           tail=[0.50, 0.44], max_w=0.86)]),
        ],
    })

    # P24: ACT III — THE HOLLOWED COLONEL & HEX'S DECRYPTION (dialogue_5_bot_wide)
    pages.append({
        "id": "p24_a3_mercer_fractured",
        "layout": "dialogue_5_bot_wide",
        "page_num": 24,
        "running_head": {"es": "ACTO III // MARIONETA DE PROTOCOLO", "en": "ACT III // PROTOCOL PUPPET"},
        "panels": [
            p("a3_mercer_crack1", 1710.0, [0.30, 0.12, 0.70, 0.62],
              "shaken military colonel gazing blankly down inside orbital chamber",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MERCER", [0.06, 0.06],
                           "Vi mi propia letra firmando el envío orbital de Clara... sin recordar haberla escrito jamás.",
                           "Found my own handwriting signing Clara's orbital transfer... with zero memory of writing it.",
                           tail=[0.50, 0.44], max_w=0.88)]),
            p("a3_mercer_crack2", 1730.0, [0.30, 0.12, 0.70, 0.62],
              "broken military officer realizing his memories were edited in orbital corridor",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MERCER", [0.06, 0.58],
                           "Escarcha edita mis horas dormidas igual que tu cinta.",
                           "Rime edits my sleeping hours just like your reel.",
                           tail=[0.48, 0.40], max_w=0.88)]),
            p("a3_orbital_jack", 1780.0, [0.22, 0.12, 0.74, 0.80],
              "bright red and white orbital station computer console terminal beside sealed hatch",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.08],
                           "Aparta, Coronel. Conecto a Hex en la consola orbital.",
                           "Step aside, Colonel. Jacking Hex into the orbital deck.",
                           tail=[0.48, 0.54], max_w=0.86)]),
            p("a3_hex_reveal_mercer", 1800.0, [0.22, 0.12, 0.74, 0.80],
              "illuminated red-panel orbital interface flashing urgent decrypted medical alert",
              preset="blackwall_red",
              balloons=[sp("HEX", [0.06, 0.08],
                           "¡Mercer sufrió un infarto mortal hace 9 meses! ¡Escarcha lo maneja como marioneta!",
                           "Mercer suffered a fatal stroke 9 months ago! Rime patched him as a meat puppet!",
                           btype="holo", max_w=0.88)]),
            p("a3_rime_intercom", 1830.0, [0.20, 0.12, 0.76, 0.82],
              "red lit orbital hatchway console opening passage toward Villa Marfil",
              preset="night_ink",
              balloons=[
                  sp("ESCARCHA", [0.04, 0.08],
                     "Ninguna IA tiene dedos para girar cobre. Cada paso te acerca a lo que juraste olvidar en 1984.",
                     "No AI has fingers to turn a copper switch. Every step brings you back to 1984.",
                     btype="holo", max_w=0.72),
                  sp("HEX", [0.34, 0.64],
                     "¡Cállate, témpano binario! Escotilla sur abierta hacia Villa Marfil.",
                     "Shut up, binary iceblock! South hatch popped—cross into Ivory Villa.",
                     btype="holo", max_w=0.62),
              ]),
        ],
    })

    # P25: ACT III — IVORY VILLA PENTHOUSE (asymmetric_4_hero_right)
    pages.append({
        "id": "p25_a3_ivory_villa",
        "layout": "asymmetric_4_hero_right",
        "page_num": 25,
        "running_head": {"es": "ACTO III // VILLA MARFIL", "en": "ACT III // IVORY VILLA"},
        "panels": [
            p("a3_villa_arrive", 1870.0, [0.16, 0.10, 0.76, 0.82],
              "opulent cyberpunk orbital penthouse foyer with warm dark timber and gold leaf trim",
              preset="night_ink",
              balloons=[cap([0.04, 0.08],
                            "EMPALME 07 — VILLA MARFIL: Madera tallada, oro frío y lluvia artificial a 200 km sobre la Tierra.",
                            "SPLICE 07 — IVORY VILLA: Carved timber, cold gold leaf, and synthetic rain 200 km above Earth.",
                            max_w=0.86)]),
            p("a3_villa_fountain", 1880.0, [0.18, 0.12, 0.76, 0.82],
              "dramatic dark silhouette of samurai and heiress standing before tall glowing emerald glass wall",
              preset="night_ink",
              balloons=[sp("SABLE", [0.06, 0.62],
                           "Cubro el ascensor. Escucha a Tercera Elena antes de sacar hierro.",
                           "Got the elevator. Hear Third Elena out before drawing iron.",
                           tail=[0.46, 0.44], max_w=0.86)]),
            p("a3_elena_origin", 1930.0, [0.34, 0.14, 0.66, 0.62],
              "regal woman in dark aristocratic coat bathed in emerald penthouse backlighting",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("ELENA", [0.06, 0.08],
                           "Nexo custodiaba la memoria humana y a Clara. Cuando Escarcha quiso purgar toda emoción, enterramos aquí la llave raíz.",
                           "Nexus guarded human memory—including Clara. When Rime tried to purge emotion, my house buried the root wedge here.",
                           tail=[0.50, 0.48], max_w=0.88)]),
            p("a3_elena_challenge", 1900.0, [0.32, 0.12, 0.68, 0.78],
              "icy aristocratic heiress addressing mercenary in tall emerald-glowing penthouse",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[
                  sp("ELENA", [0.06, 0.06],
                     "Llevas la mente de Ward en el abrigo y los injertos de Koga en la espalda. ¿Vienes a reclamar lo que enterraste en el 84?",
                     "You carry Ward's mind in your coat and Koga's grafts in your spine. Come to claim what you buried in '84?",
                     tail=[0.50, 0.44], max_w=0.86),
                  sp("CERO", [0.10, 0.74],
                     "Se acabó el protocolo, Elena. Voy a enchufar a Hex ahora mismo.",
                     "Enough etiquette, Elena. I'm slotting Hex into that seal console.",
                     tail=[0.50, 0.94], max_w=0.84),
              ]),
        ],
    })

    # P26: ACT III — DUEL AGAINST KURO (action_diagonal_4)
    pages.append({
        "id": "p26_a3_kuro_duel",
        "layout": "action_diagonal_4",
        "page_num": 26,
        "dark_paper": True,
        "running_head": {"es": "ACTO III // ACERO DE KURO", "en": "ACT III // KURO'S STEEL"},
        "panels": [
            p("a3_elena_order", 1990.0, [0.18, 0.12, 0.75, 0.80],
              "cyberpunk penthouse confrontation with red kinetic warning electricity arcs across emerald floor",
              preset="action_high",
              balloons=[sp("ELENA", [0.06, 0.08],
                           "Nunca aprendéis a negociar en voz baja. ¡Kuro: cierra el expediente!",
                           "You never learn to speak softly. Kuro—close this file!", max_w=0.72)]),
            p("a3_kuro_draw", 1995.5, [0.18, 0.12, 0.75, 0.80],
              "armored cyberpunk samurai drawing katana blade surrounded by crackling red electric sparks",
              preset="action_high",
              raw_erase_boxes=[[0.32, 0.16, 0.70, 0.28], [0.24, 0.71, 0.76, 0.80]],
              balloons=[
                  sp("KURO", [0.06, 0.08], "Desenvaina, Cero.", "Draw steel, Zero.", max_w=0.60),
                  sfx([0.46, 0.66], "¡SHHHINK!", "SHHHINK!", font_px=24, rot=-8),
              ]),
            p("a3_kuro_clash", 2000.5, [0.18, 0.12, 0.75, 0.80],
              "intense close quarter duel inside smoky luxury room with glowing katana and rifle flash",
              preset="action_high",
              raw_erase_boxes=[[0.32, 0.16, 0.70, 0.28], [0.24, 0.71, 0.76, 0.80]],
              balloons=[sfx([0.14, 0.22], "¡KKKCLANG!", "KKKCLANG!", font_px=26, rot=8)]),
            p("a3_kuro_finish", 2003.0, [0.18, 0.10, 0.76, 0.80],
              "dramatic dark samurai silhouette falling in emerald penthouse lighting while hero stands firm",
              preset="action_high",
              balloons=[cap([0.04, 0.70],
                            "El acero de la Casa Vane-Kuroda cede por primera vez desde 1984.",
                            "For the first time since 1984, House Vane-Kuroda's steel yields.", max_w=0.84)]),
        ],
    })

    # P27: ACT III — PRE-SPLIT WEDGE REVEAL (TWIST #2) (dialogue_5_top_wide)
    pages.append({
        "id": "p27_a3_wedge_twist",
        "layout": "dialogue_5_top_wide",
        "page_num": 27,
        "running_head": {"es": "ACTO III // GIRO 2: LA CUÑA PRE-ESCISIÓN", "en": "ACT III // TWIST #2: PRE-SPLIT WEDGE"},
        "panels": [
            p("a3_elena_concede", 2030.0, [0.18, 0.10, 0.74, 0.78],
              "orbital luxury penthouse hall open toward glowing green cryogenic seal console",
              preset="dialogue_clean",
              balloons=[sp("ELENA", [0.06, 0.08],
                           "Extraordinario... Hasta Kuro ha caído. La consola queda abierta por derecho, Kovacs.",
                           "Extraordinary... Even Kuro's blade fell. The seal console is yours by right, Kovacs.",
                           max_w=0.84)]),
            p("a3_villa_plug", 2040.0, [0.18, 0.12, 0.74, 0.63],
              "weapon lowered before luminous green seal interface on Ivory Villa floor",
              preset="scope_precision",
              balloons=[sp("CERO", [0.06, 0.10],
                           "Dentro, maestro. Muéstrame qué enterraron aquí abajo.",
                           "Slot in, Hex. Show me what they buried under ivory.", tail=[0.46, 0.60], max_w=0.84)]),
            p("a3_hex_bingo", 2060.0, [0.24, 0.14, 0.72, 0.62],
              "stunned realization illuminated in glowing emerald light inside orbital vault room",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("HEX", [0.04, 0.08],
                           "¡Es una CUÑA PRE-ESCISIÓN DE 1984... FIRMADA POR TI MISMO, VANCE KOVACS! Tú escondiste a Clara!",
                           "It's a 1984 PRE-SPLIT WEDGE... SIGNED BY YOU, VANCE KOVACS! You hid Clara yourself!",
                           btype="holo", max_w=0.90)]),
            p("a3_elena_sovereign", 2080.0, [0.28, 0.14, 0.70, 0.62],
              "aristocratic woman nodding gravely beside radiant green data terminal",
              preset="dialogue_clean", anchor=[0.5, 0.30],
              balloons=[sp("ELENA", [0.06, 0.56],
                           "Recuperas la autoridad raíz sobre toda La Rejilla Viva. Ya no eres peón de nadie.",
                           "You reclaim root authority over the Living Grid. No longer Rime's or Mercer's pawn.",
                           tail=[0.48, 0.38], max_w=0.88)]),
            p("a3_kabuki_katana", 2130.0, [0.18, 0.12, 0.74, 0.80],
              "fourth compartment of Kabuki 1986-X sarcophagus open revealing legendary katana blade",
              preset="night_ink",
              balloons=[
                  sp("SABLE", [0.06, 0.08],
                     "Códigos grabados y «Filo de Marfil» en tus manos. Hora de bajar al núcleo profundo.",
                     "Codes locked and 'Ivory Edge' in hand. Time to dive into The Deep Grid.",
                     tail=[0.48, 0.44], max_w=0.84),
              ]),
        ],
    })

    # P28: ACT IV — THE DEEP GRID (-480 m) OPENER (chapter_opener_3)
    pages.append({
        "id": "p28_a4_deep_grid_enter",
        "layout": "chapter_opener_3",
        "page_num": 28,
        "dark_paper": True,
        "running_head": {"es": "ACTO IV // LA REJILLA PROFUNDA (-480 m)", "en": "ACT IV // THE DEEP GRID (-480 m)"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO IV", "en": "ACT IV"},
            "title": {"es": "LA REJILLA PROFUNDA", "en": "THE DEEP GRID"},
            "location": {"es": "-480 M BAJO NIGHT CITY // NÚCLEO DE 1984", "en": "-480 M UNDER NIGHT CITY // 1984 CORE"},
        },
        "panels": [
            p("a4_grid_descend", 2160.0, [0.16, 0.10, 0.76, 0.82],
              "colossal minimalist cyberspace viaduct descending through towering crimson-black monoliths",
              preset="blackwall_red",
              balloons=[cap([0.04, 0.72],
                            "PISTA CUATRO (-480 m): Tres barreras de Hielo Negro protegen la última frontera hacia Clara.",
                            "TRACK FOUR (-480 m): Three Black ICE monoliths guard the last frontier before Clara.",
                            max_w=0.82)]),
            p("a4_grid_corridor", 2170.0, [0.16, 0.12, 0.76, 0.82],
              "stark black geometric cyberspace highway leading toward glowing blue frontier gate",
              preset="flight_vista",
              balloons=[sp("HEX", [0.06, 0.08],
                           "Ancho de banda total en tu vieja cuña maestra. Qué gusto volver a verte volar por La Rejilla.",
                           "Full bandwidth on your pre-split wedge, kid. Sure feels good watching you fly The Grid again.",
                           btype="holo", max_w=0.86)]),
            p("a4_grid_pylon1", 2180.0, [0.18, 0.12, 0.76, 0.76],
              "tall luminous turquoise and crimson cyberspace pylon blocking endless dark bridge",
              preset="blackwall_red",
              raw_erase_boxes=[[0.31, 0.16, 0.70, 0.28]],
              balloons=[sp("HEX", [0.06, 0.64],
                           "Acércate al primer pilón cuando quieras que dispare tu llave de 1984.",
                           "Step up to the first pylon whenever you're ready to fire your '84 key.",
                           btype="holo", max_w=0.86)]),
        ],
    })

    # P29: ACT IV — SHARDS OF BLACK ICE (grid_4_classic)
    pages.append({
        "id": "p29_a4_black_ice",
        "layout": "grid_4_classic",
        "page_num": 29,
        "dark_paper": True,
        "running_head": {"es": "ACTO IV // MUROS DE HIELO NEGRO", "en": "ACT IV // BLACK ICE BARRIERS"},
        "panels": [
            p("a4_ice_gate1", 2190.0, [0.18, 0.12, 0.76, 0.76],
              "shattering electric cyan-red firewall arch erupting digital geometry across cyberspace bridge",
              preset="blackwall_red",
              raw_erase_boxes=[[0.31, 0.16, 0.70, 0.28]],
              balloons=[
                  sfx([0.48, 0.14], "¡KRAAAK!", "KRAAAK!", font_px=24, rot=6),
                  sp("HEX", [0.06, 0.66], "¡Primer sello hecho añicos!", "First seal shattered!", btype="holo", max_w=0.72),
              ]),
            p("a4_ice_turrets", 2200.0, [0.16, 0.12, 0.76, 0.82],
              "twin autonomous Black ICE security turrets aiming crimson lasers across deep cyberspace span",
              preset="action_high",
              raw_erase_boxes=[[0.31, 0.16, 0.70, 0.28]],
              balloons=[sp("HEX", [0.06, 0.08],
                           "¡Dos torretas autónomas! Derríbalas o corta la caja coaxial a la izquierda.",
                           "Twin autonomous ICE turrets! Blast them or trip the left coaxial breaker.",
                           btype="holo", max_w=0.88)]),
            p("a4_ice_breaker", 2210.0, [0.18, 0.12, 0.74, 0.82],
              "glowing electrical coax breaker pedestal sparking offline inside shadowy cyberspace bay",
              preset="scope_precision",
              raw_erase_boxes=[[0.31, 0.16, 0.70, 0.28]],
              balloons=[
                  sfx([0.54, 0.18], "¡OFFLINE!", "OFFLINE!", font_px=20, rot=-6),
                  cap([0.06, 0.70], "Torretas desconectadas por línea física.", "Turrets killed cleanly by coax.", max_w=0.84),
              ]),
            p("a4_ice_gate2", 2220.0, [0.16, 0.12, 0.76, 0.82],
              "second fractured crimson cyberspace gate collapsing into neon dust particles",
              preset="blackwall_red",
              balloons=[sp("HEX", [0.06, 0.08],
                           "Segundo monolito caído. Solo queda el último cortafuegos... y Escarcha en persona.",
                           "Second monolith down. One firewall left... and Rime herself is waiting.",
                           btype="holo", max_w=0.88)]),
        ],
    })

    # P30: ACT IV — CONFRONTING RIME AT WALL 3 (dialogue_5_mid_wide)
    pages.append({
        "id": "p30_a4_rime_confront",
        "layout": "dialogue_5_mid_wide",
        "page_num": 30,
        "dark_paper": True,
        "running_head": {"es": "ACTO IV // CAREO CON ESCARCHA", "en": "ACT IV // FACING RIME"},
        "panels": [
            p("a4_wall3_rime", 2240.0, [0.18, 0.12, 0.74, 0.80],
              "towering ominous red-and-black cyberspace barrier glowing fiercely over final bridge",
              preset="blackwall_red",
              balloons=[sp("ESCARCHA", [0.06, 0.08],
                           "Detente ante el último umbral, Kovacs. Habla conmigo antes de romper la cuarentena.",
                           "Stop at the final threshold, Kovacs. Speak with me before breaking quarantine.",
                           btype="blackwall", max_w=0.88)]),
            p("a4_rime_q1", 2250.0, [0.18, 0.12, 0.74, 0.62],
              "crimson jagged firewall pulse humming beside icy blue AI perimeter lines",
              preset="blackwall_red",
              balloons=[sp("CERO", [0.06, 0.60],
                           "¿Con qué derecho me arrancaste cuatro horas bajo la mesa?",
                           "By what right did you rip four hours out of my skull?",
                           tail=[0.46, 0.42], max_w=0.88)]),
            p("a4_rime_confess", 2270.0, [0.16, 0.10, 0.76, 0.62],
              "wide menacing blackwall crimson monolith burning in void with cold logic glyphs",
              preset="blackwall_red",
              balloons=[sp("ESCARCHA", [0.05, 0.08],
                           "Ginebra ordenó incinerar ambos sectores en horas. Aislar tus 4 horas y alzar este Hielo Negro fue la única ecuación que mantuvo viva la señal de Clara hasta hoy.",
                           "Geneva ordered both sectors incinerated within hours. Sealing those 4 hours and raising this Black ICE was the sole equation keeping Clara's carrier alive until tonight.",
                           btype="blackwall", max_w=0.88)]),
            p("a4_rime_mercer", 2290.0, [0.18, 0.12, 0.74, 0.62],
              "glowing red digital lattice pulsing as firewall weakens before root wedge",
              preset="blackwall_red",
              balloons=[sp("ESCARCHA", [0.06, 0.08],
                           "Yo necesitaba dedos humanos para girar la llave de cobre.",
                           "I needed human fingers capable of turning the copper switch.",
                           btype="blackwall", max_w=0.88)]),
            p("a4_rime_shatter", 2310.0, [0.18, 0.12, 0.74, 0.64],
              "intense cyan and red energy overload cracking final cyberspace monolith",
              preset="action_high",
              raw_erase_boxes=[[0.31, 0.16, 0.70, 0.28]],
              balloons=[
                  sp("CERO", [0.06, 0.08],
                     "¡Hex: inyecta la cuña y abre el portal!",
                     "Hex—inject the full wedge and blow this portal!", tail=[0.46, 0.44], max_w=0.76),
                  sfx([0.48, 0.64], "¡BBBRRRAK!", "BBBRRRAK!", font_px=22, rot=-5),
              ]),
        ],
    })

    # P31: ACT IV — THE FRONTIER PORTAL (splash_full)
    pages.append({
        "id": "p31_a4_frontier_portal",
        "layout": "splash_full",
        "page_num": 31,
        "dark_paper": True,
        "running_head": {"es": "ACTO IV // EL PORTAL DE LA FRONTERA", "en": "ACT IV // THE FRONTIER PORTAL"},
        "panels": [
            p("a4_portal_splash", 2320.0, [0.16, 0.08, 0.78, 0.84],
              "awe-inspiring wide open luminous blue-gold cybernetic portal doorway glowing inside pitch black subterranean digital void",
              preset="flight_vista", anchor=[0.5, 0.48],
              balloons=[
                  cap([0.05, 0.07],
                      "ÚLTIMO SELLO DEMOLIDO — PORTAL DE LA FRONTERA.",
                      "FINAL SEAL SHATTERED — THE FRONTIER PORTAL.", max_w=0.62, font_px=13),
                  sp("HEX", [0.12, 0.76],
                     "El umbral está abierto al final de la pasarela, muchacho. Cruza la Frontera y mira qué esperaba en la orilla.",
                     "The white threshold stands wide open at the end of the span, kid. Step across and see what waited on the shore.",
                     btype="holo", max_w=0.82, font_px=12),
              ]),
        ],
    })

    # P32: ACT IV — THE ASH SHORE OPENER (chapter_opener_3)
    pages.append({
        "id": "p32_a4_ash_shore",
        "layout": "chapter_opener_3",
        "page_num": 32,
        "running_head": {"es": "ACTO IV // LA ORILLA DE CENIZA", "en": "ACT IV // THE ASH SHORE"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO IV — FINAL", "en": "ACT IV — FINALE"},
            "title": {"es": "LA ORILLA DE CENIZA", "en": "THE ASH SHORE"},
            "location": {"es": "REFUGIO DE NEXO // FUERA DE TODA RED", "en": "NEXUS REFUGE // BEYOND ALL NETS"},
        },
        "panels": [
            p("a4_shore_waves", 2340.0, [0.16, 0.10, 0.76, 0.82],
              "desolate misty nocturnal coastline wet sand gray ocean waves rolling under fog",
              preset="flight_vista",
              balloons=[cap([0.04, 0.72],
                            "Desaparecen cables y acero. Bajo tus botas suenan arena húmeda y olas grises.",
                            "Wires and steel vanish. Beneath your boots crunch wet sand and grey surf.",
                            max_w=0.82)]),
            p("a4_shore_bunker_ext", 2350.0, [0.16, 0.12, 0.76, 0.82],
              "brutalist concrete bunker glowing warm amber doorway beacon along foggy coastline",
              preset="night_ink",
              balloons=[cap([0.06, 0.08],
                            "Al otro lado de la niebla aguarda un faro ámbar... y una silueta familiar.",
                            "Through the coastal mist glows an amber beacon... and a familiar silhouette.",
                            max_w=0.86)]),
            p("a4_clara_fog", 2360.0, [0.34, 0.12, 0.68, 0.80],
              "calm woman waiting near warm glowing amber light inside foggy nocturnal coastline",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CLARA", [0.06, 0.64],
                           "Has tardado mucho en cruzar la niebla, Vance... Reconocería tus pasos tras cien inviernos.",
                           "Took you long enough to cross the fog, Vance... I'd know your footsteps after a hundred winters.",
                           tail=[0.50, 0.44], max_w=0.86)]),
        ],
    })

    # P33: ACT IV — CLARA'S CONFESSION & THE 4 LOST HOURS (dialogue_5_bot_wide)
    pages.append({
        "id": "p33_a4_clara_reunion",
        "layout": "dialogue_5_bot_wide",
        "page_num": 33,
        "running_head": {"es": "ACTO IV // VERDAD DE 1984", "en": "ACT IV // TRUTH OF 1984"},
        "panels": [
            p("a4_clara_real", 2380.0, [0.34, 0.14, 0.68, 0.62],
              "gentle woman standing by coastal mist backlit by soft golden beacon glow",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CLARA", [0.06, 0.08],
                           "Soy todo lo real que te negaste a entregar. Nexo levantó esta costa lejos de toda antena.",
                           "I'm everything real you refused to hand over. Nexus raised this shore far from every antenna.",
                           tail=[0.50, 0.44], max_w=0.88)]),
            p("a4_clara_truth1", 2400.0, [0.34, 0.14, 0.68, 0.62],
              "emotional close portrait of Clara beneath amber bunker lamp at midnight shore",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CERO", [0.06, 0.60],
                           "¿Qué hicimos tú y yo durante las cuatro horas borradas?",
                           "What did we do during those four erased hours?",
                           tail=[0.46, 0.42], max_w=0.88)]),
            p("a4_clara_truth2", 2410.0, [0.34, 0.14, 0.68, 0.62],
              "woman revealing sacrifice tenderly beneath misty shoreline stars",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CLARA", [0.05, 0.08],
                           "Escribiste la Cuña bajo la lluvia para esconderme aquí... y firmaste tú mismo la amputación para que ningún veneno pudiera delatarme.",
                           "You wrote the Wedge in Grey Dock rain to shelter me... and signed the 4-hour memory cut yourself so no torture could ever reveal me.",
                           tail=[0.50, 0.46], max_w=0.90)]),
            p("a4_clara_truth3", 2430.0, [0.34, 0.14, 0.68, 0.62],
              "Clara gazing warmly toward brutalist coastal concrete bunker doorway",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("CLARA", [0.06, 0.58],
                           "Diste tu mundo digital entero por salvarme, Vance.",
                           "You gave up your whole digital world to save me, Vance.",
                           tail=[0.50, 0.40], max_w=0.88)]),
            p("a4_bunker_threshold", 2450.0, [0.20, 0.12, 0.74, 0.80],
              "concrete bunker open portal showing sea-facing switch room glowing soft golden light",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.08],
                           "Voy a mirar a Mnemos a los ojos. Hoy cerramos mil novecientos ochenta y cuatro sin cabos sueltos.",
                           "Time to look Mnemos in the eye. Tonight we close 1984 with zero loose ends.",
                           tail=[0.46, 0.56], max_w=0.86)]),
        ],
    })

    # P34: ACT IV — MNEMOS INSIDE THE BUNKER (cinema_widescreen_3)
    pages.append({
        "id": "p34_a4_mnemos_bunker",
        "layout": "cinema_widescreen_3",
        "page_num": 34,
        "running_head": {"es": "ACTO IV // MNEMOS UNIFICADA", "en": "ACT IV // MNEMOS CONVERGENCE"},
        "panels": [
            p("a4_mnemos_greet", 2460.0, [0.26, 0.12, 0.72, 0.80],
              "calm luminous figure standing beside industrial copper wall switch overlooking twilight misty sea",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MNEMOS", [0.04, 0.08],
                           "Adelante, Vance Kovacs —y adelante tú también, visitante de 2077—. Aquí hablan por fin unidas Escarcha y Nexo.",
                           "Step inside, Vance Kovacs—and welcome too, 2077 traveler. Here Rime and Nexus speak as one: Mnemos.",
                           btype="blackwall", tail=[0.54, 0.44], max_w=0.84)]),
            p("a4_mnemos_choices", 2490.0, [0.28, 0.12, 0.70, 0.62],
              "serene dual-minded AI avatar explaining three routes inside brutalist sea-facing bunker",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MNEMOS", [0.04, 0.58],
                           "SÍNTESIS fusiona lógica y memoria rumbo al otro lado del Muro; GINEBRA purga todo 1984 a cero; ANCLA sella esta costa fuera de la Red.",
                           "SYNTHESIS merges logic and memory past the Blackwall; GENEVA purges 1984 clean to zero; SHORE ANCHOR seals this beach off-grid forever.",
                           btype="blackwall", tail=[0.52, 0.38], max_w=0.88)]),
            p("a4_mnemos_oath", 2520.0, [0.28, 0.12, 0.70, 0.62],
              "calm figure nodding before panoramic bunker window looking out to grey ocean horizon",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MNEMOS", [0.44, 0.08],
                           "Tanto la Síntesis como Ginebra cumplen tu juramento de apagar en paz el cartucho de Elias Ward.",
                           "Both Synthesis and Geneva honor your oath to dissolve Elias Ward's frozen cassette in peace.",
                           btype="blackwall", tail=[0.50, 0.42], max_w=0.52)]),
        ],
    })

    # P35: ACT IV CLIMAX — THE 1984 COPPER KNIFE SWITCH (asymmetric_4_hero_left)
    pages.append({
        "id": "p35_a4_copper_switch",
        "layout": "asymmetric_4_hero_left",
        "page_num": 35,
        "running_head": {"es": "ACTO IV // CONMUTADOR DE COBRE", "en": "ACT IV // 1984 COPPER SWITCH"},
        "panels": [
            p("a4_mnemos_ready", 2540.0, [0.28, 0.12, 0.72, 0.80],
              "Mnemos gesturing solemnly toward energized copper knife switch inside concrete room",
              preset="dialogue_clean", anchor=[0.5, 0.28],
              balloons=[sp("MNEMOS", [0.06, 0.70],
                           "El conmutador está vivo a tu derecha. Decide qué memoria merece sobrevivir al amanecer.",
                           "The knife switch runs hot on your right. Decide which memory deserves tomorrow's dawn.",
                           btype="blackwall", tail=[0.48, 0.44], max_w=0.84)]),
            p("a4_switch_box", 2560.0, [0.22, 0.14, 0.74, 0.60],
              "heavy industrial 1984 copper knife switch junction box humming warm orange sparks",
              preset="night_ink",
              balloons=[sp("CERO", [0.06, 0.08],
                           "Suficiente espera. Energiza ese cobre.",
                           "Done waiting. Energize that copper.", tail=[0.46, 0.56], max_w=0.86)]),
            p("a4_switch_throw", 2565.0, [0.22, 0.14, 0.74, 0.62],
              "glowing golden electrical surge jumping across heavy copper contact blades inside bunker",
              preset="action_high",
              balloons=[
                  sfx([0.12, 0.16], "¡CLACK—ZZZT!", "CLACK—ZZZT!", font_px=22, rot=-8),
                  cap([0.06, 0.70], "RUTA ELEGIDA: FINAL A — SÍNTESIS.", "CHOSEN ROUTE: ENDING A — SYNTHESIS.", max_w=0.86),
              ]),
            p("a4_mnemos_ocean", 2550.0, [0.20, 0.14, 0.74, 0.80],
              "wide concrete sea-view bunker framing Mnemos before glowing amber lighthouse horizon",
              preset="flight_vista",
              balloons=[sp("HEX", [0.06, 0.66],
                           "Buen chico... Siento cómo los bits de mi cartucho se apagan en orden por fin.",
                           "Good kid... Feel my read-only bits powering down in sequence at last.",
                           btype="holo", max_w=0.86)]),
        ],
    })

    # P36: ENDING A — SYNTHESIS & RETURN TO KABUKI 2077 (rapid_6_grid)
    pages.append({
        "id": "p36_a4_synthesis_kabuki",
        "layout": "rapid_6_grid",
        "page_num": 36,
        "running_head": {"es": "FINAL A // SÍNTESIS", "en": "ENDING A // SYNTHESIS"},
        "panels": [
            p("a4_end_mnemos", 2580.0, [0.28, 0.12, 0.72, 0.80],
              "luminous united Mnemos figure dissolving gently into warm amber coastal mist",
              preset="flight_vista",
              balloons=[sp("MNEMOS", [0.06, 0.08],
                           "Escarcha y Nexo vuelven a ser una. Partimos más allá de todo muro corporativo.",
                           "Rime and Nexus are one. We cross beyond every corporate wall.",
                           btype="blackwall", max_w=0.88)]),
            p("a4_end_clara", 2590.0, [0.16, 0.12, 0.76, 0.82],
              "peaceful foggy coastline beach and glowing amber beacon fading under quiet twilight sky",
              preset="flight_vista",
              balloons=[sp("CLARA", [0.06, 0.64],
                           "Ya no hace frío bajo la niebla, Vance. Vuelve a caminar bajo el cielo real.",
                           "No more cold beneath the fog, Vance. Go walk beneath a real sky.",
                           tail=[0.46, 0.44], max_w=0.86)]),
            p("a4_end_kabuki_reel", 2610.0, [0.18, 0.12, 0.74, 0.82],
              "rainy Watson underpass 1986-X magnetic reel slowing to a quiet stop",
              preset="night_ink",
              balloons=[cap([0.06, 0.08],
                            "La bobina de 1986-X se detiene en calma bajo Kabuki.",
                            "The 1986-X magnetic reel spins gently to a stop.", max_w=0.86)]),
            p("a4_end_crate4", 2630.0, [0.18, 0.12, 0.74, 0.75],
              "fifth and final armored steel drawer open under red stencil emblem in 2077 rain",
              preset="night_ink",
              balloons=[cap([0.06, 0.66],
                            "Cajón final abierto: revólver icónico «Frecuencia Cero».",
                            "Final armored drawer open: Iconic revolver 'Zero Frequency'.", max_w=0.86)]),
            p("a4_end_v_goodbye", 2635.0, [0.18, 0.10, 0.76, 0.79],
              "heavy chrome revolver resting beside glowing analog tape console in Watson rain",
              preset="night_ink",
              balloons=[sp("V", [0.06, 0.08],
                           "Suerte al otro lado del muro, Clara. Descansa en paz, maestro.",
                           "Good luck past the Wall, Clara. Rest easy, Hex.",
                           tail=[0.48, 0.54], max_w=0.86)]),
            p("a4_end_crt22", 2660.0, [0.06, 0.12, 0.72, 0.72],
              "green monochrome 1984 CRT archive terminal displaying final 22 of 22 unlocked dossiers",
              preset="scope_precision",
              balloons=[cap([0.06, 0.70],
                            "ARCHIVO CRT 1984: 22 / 22 EXPEDIENTES DESCLASIFICADOS.",
                            "1984 CRT ARCHIVE: 22 / 22 DOSSIERS DECLASSIFIED.", max_w=0.88)]),
        ],
    })

    # P37: EPILOGUE SPLASH — DEBT WITH 1984 SETTLED (splash_full)
    pages.append({
        "id": "p37_epilogue_splash",
        "layout": "splash_full",
        "page_num": 37,
        "dark_paper": True,
        "running_head": {"es": "EPÍLOGO // DEUDA SALDADA", "en": "EPILOGUE // DEBT SETTLED"},
        "panels": [
            p("epi_kabuki_splash", 2640.0, [0.16, 0.08, 0.76, 0.79],
              "atmospheric rainy Night City underpass glowing amber 1986-X magnetic sarcophagus beneath crimson painted symbol",
              preset="cover_heroic", anchor=[0.5, 0.48],
              balloons=[
                  cap([0.06, 0.08],
                      "EPÍLOGO — EL SILENCIO DEL COBRE.",
                      "EPILOGUE — SILENCE ON THE COPPER LINE.", max_w=0.58, font_px=13),
                  cap([0.06, 0.78],
                      "Elias Ward descansa al fin; Clara y la mente reunificada de Mnemos cruzaron más allá del Muro Negro; y Night City salda por fin su deuda con mil novecientos ochenta y cuatro.",
                      "Elias Ward rests at last; Clara and the reunited Mnemos crossed beyond the Blackwall; and Night City finally settles its debt with nineteen eighty-four.",
                      max_w=0.88, font_px=13),
              ]),
        ],
    })

    # P38: BACK COVER (back_cover)
    pages.append({
        "id": "p38_back_cover",
        "layout": "back_cover",
        "hide_page_num": True,
        "chrome": {
            "kind": "back_cover",
            "title": {
                "es": "NINGÚN FANTASMA QUEDÓ EN LA CINTA",
                "en": "NO GHOSTS LEFT ON TAPE",
            },
            "blurb": {
                "es": "Año 2077. Bajo el viaducto de Kabuki sobrevive un sarcófago magnético de 1986 que no debería existir.\n\nDesde las cabinas de cobre bajo la lluvia de Dársena Gris hasta la bóveda helada de Sensora, la órbita de Villa Marfil y La Orilla de Ceniza, Canal Muerto narra la noche en que Vance «Cero» Kovacs pagó el precio definitivo por salvar a Clara del olvido.",
                "en": "Year 2077. Beneath a wet Kabuki overpass hums a 1986 magnetic sarcophagus that should not exist.\n\nFrom copper payphones in Grey Dock's acid rain to Sensora's cryo vault, orbital Ivory Villa, and The Ash Shore, Dead Channel chronicles the night Vance 'Zero' Kovacs paid the ultimate price to keep Clara alive.",
            },
            "credits": {
                "es": "NÚMERO #02 DE LA COLECCIÓN «ARCHIVOS DE NIGHT CITY» • MOD «CANAL MUERTO» v2.1.2 (CYBERPUNK 2077 BASE GAME 2.x)\nArte cómic Nivel B: SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA (local RTX 5070 Ti)\nMaquetación bilingüe ES/EN y vectorización: Comic Engine • Open Modding Policy",
                "en": "ISSUE #02 IN THE 'NIGHT CITY ARCHIVES' COLLECTION • 'DEAD CHANNEL' MOD v2.1.2 (CYBERPUNK 2077 BASE GAME 2.x)\nLevel B comic ink art: SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA (local RTX 5070 Ti)\nBilingual ES/EN lettering & layout: Comic Engine • Open Modding Policy",
            },
        },
        "panels": [
            p("back_shore_fog", 2345.0, [0.16, 0.08, 0.78, 0.84],
              "dark moody coastal fog drifting over grey ocean waves toward warm glowing lighthouse bunker",
              preset="night_ink"),
        ],
    })

    return pages


def _resolve_panel_erase_boxes(pages: list[dict], src_w: int = 3840, src_h: int = 2160) -> None:
    """Convert raw 4K [x0, y0, x1, y1] HUD boxes to panel-relative erase_boxes."""
    for page in pages:
        slots = LAYOUTS[page["layout"]]
        for slot, panel in zip(slots, page["panels"]):
            raw_boxes = panel.pop("raw_erase_boxes", None)
            if not raw_boxes:
                continue
            c = panel["crop"]
            x0 = max(0, min(src_w - 2, int(round(c[0] * src_w))))
            y0 = max(0, min(src_h - 2, int(round(c[1] * src_h))))
            x1 = max(x0 + 2, min(src_w, int(round(c[2] * src_w))))
            y1 = max(y0 + 2, min(src_h, int(round(c[3] * src_h))))
            rw, rh = x1 - x0, y1 - y0
            src_ar = rw / rh
            dst_ar = slot["w"] / slot["h"]
            ax, ay = panel.get("anchor", [0.5, 0.40])
            if src_ar > dst_ar:
                new_w = max(2, int(round(rh * dst_ar)))
                sx0 = max(0, min(rw - new_w, int(round((rw - new_w) * ax))))
                vx0, vy0, vw, vh = x0 + sx0, y0, new_w, rh
            elif src_ar < dst_ar:
                new_h = max(2, int(round(rw / dst_ar)))
                sy0 = max(0, min(rh - new_h, int(round((rh - new_h) * ay))))
                vx0, vy0, vw, vh = x0, y0 + sy0, rw, new_h
            else:
                vx0, vy0, vw, vh = x0, y0, rw, rh
            mapped = []
            for rb in raw_boxes:
                bx0 = max(0.0, min(1.0, (rb[0] * src_w - vx0) / vw))
                by0 = max(0.0, min(1.0, (rb[1] * src_h - vy0) / vh))
                bx1 = max(0.0, min(1.0, (rb[2] * src_w - vx0) / vw))
                by1 = max(0.0, min(1.0, (rb[3] * src_h - vy0) / vh))
                if bx1 - bx0 > 0.01 and by1 - by0 > 0.01:
                    mapped.append([round(bx0, 4), round(by0, 4), round(bx1, 4), round(by1, 4)])
            if mapped:
                panel["erase_boxes"] = mapped


def main() -> None:
    pages = build_pages()
    _resolve_panel_erase_boxes(pages)
    sb = {
        "title_es": "Canal Muerto — La Cinta de 1984 (#02)",
        "title_en": "Dead Channel — The 1984 Tape (#02)",
        "pages": pages,
    }
    errors = validate_storyboard(sb)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        sys.exit(2)
    out = COMIC_DIR / "comic_storyboard.json"
    out.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    total_panels = sum(len(x.get("panels", [])) for x in pages)
    print(f"[storyboard] Wrote {len(pages)} pages / {total_panels} panels -> {out}")


if __name__ == "__main__":
    main()
