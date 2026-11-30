"""Builds the complete 38-page bilingual ES/EN storyboard JSON for Crimson Veil (Issue #03).

Creates comic_storyboard.json covering Prologue (Esoterica Back Alley, Rooftop 22:00,
Arcana Spread UI & Northside Oilfields UV Raid), Act I (Kabuki Canal Shrine, Dr. Adrian
Valdes in Little China, West Pier Cryo Checkpoint & Misty Rooftop Debrief), Act II
(Biotechnica Flats Convoy Ambush, Geothermal Bunker & Lucia Reyes, Sublevel -1 Dialysis
Wing, Sublevel -2 UV Overload, Studio NOX-9B Confrontation & Ending A: The Second Serum),
Epilogue Reunion & Back Cover across all 14 non-repeating layouts.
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
    src: str = "V2",
    raw_erase_boxes: list[list[float]] | None = None,
) -> dict:
    d: dict = {
        "frame_id": frame_id,
        "src": src,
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


def _resolve_panel_erase_boxes(pages: list[dict], src_w: int = 3840, src_h: int = 2160) -> None:
    """Convert raw 4K [x0, y0, x1, y1] HUD boxes into panel-relative erase_boxes."""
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


def build_pages() -> list[dict]:
    pages: list[dict] = []

    # P01: FRONT COVER (cover_full_bleed)
    pages.append({
        "id": "p01_cover",
        "layout": "cover_full_bleed",
        "hide_page_num": True,
        "chrome": {
            "kind": "front_cover",
            "issue": {"es": "NÚMERO #03 • NOVELA GRÁFICA", "en": "ISSUE #03 • GRAPHIC NOVEL"},
            "series": {"es": "ARCHIVOS DE NIGHT CITY • 2077", "en": "NIGHT CITY ARCHIVES • 2077"},
            "title": {"es": "VELO CARMESÍ", "en": "CRIMSON VEIL"},
            "subtitle": {"es": "SANGRE BAJO EL NEÓN", "en": "BLOOD BENEATH THE NEON"},
            "tagline": {
                "es": "La Luna significaba lo mismo en ambos lados de Watson: estoy despierta en la oscuridad, pero no puedo salir a la luz.",
                "en": "The Moon carried one secret code: I am awake in the darkness, yet I cannot step into the light.",
            },
        },
        "panels": [
            p(
                "cov_alley_shrine", 156.0, [0.20, 0.02, 0.72, 0.72],
                "moody gothic noir cyberpunk mystic woman beside candlelit crimson Tarot alley shrine at night",
                preset="cover_heroic", anchor=[0.46, 0.30], src="V1",
            )
        ],
    })

    # P02: CAST DOSSIER (dossier_cast)
    pages.append({
        "id": "p02_dossier",
        "layout": "dossier_cast",
        "page_num": 2,
        "running_head": {"es": "EXPEDIENTE CONFIDENCIAL // NOX-9", "en": "CLASSIFIED DOSSIER // NOX-9"},
        "chrome": {
            "kind": "dossier",
            "title": {"es": "DRAMATIS PERSONAE", "en": "DRAMATIS PERSONAE"},
            "subtitle": {
                "es": "Cirios en el callejón, hemoglobina sintética NOX-9 y el culto nocturno de Watson.",
                "en": "Rain-soaked votives, synthetic NOX-9 hemoglobin, and Watson's nocturnal cult.",
            },
            "cards": [
                {"name": {"es": "MISTY OLSZEWSKI", "en": "MISTY OLSZEWSKI"}, "role": {"es": "Dueña de Esoterica • Código del Tarot", "en": "Esoterica Owner • Tarot Lifeline"}},
                {"name": {"es": "LUCÍA REYES (L-14)", "en": "LUCÍA REYES (L-14)"}, "role": {"es": "Vecina de Kabuki • Sujeto fototóxico NOX-9", "en": "Kabuki Local • NOX-9 Phototoxic Subject"}},
                {"name": {"es": "DR. ADRIÁN VALDÉS", "en": "DR. ADRIÁN VALDÉS"}, "role": {"es": "Ex hematólogo de BioTechnica • Creador NOX-9", "en": "Ex-Biotechnica Hematologist • NOX-9 Creator"}},
                {"name": {"es": "DRA. HELENA SOLÍS («LA CANTORA»)", "en": "DR. HELENA SOLÍS ('THE CANTOR')"}, "role": {"es": "Directora del Coro Pálido • Estudio NOX-9B", "en": "Pale Chorus Architect • Studio NOX-9B"}},
            ],
        },
        "panels": [
            p("cv_cast_misty", 312.0, [0.26, 0.14, 0.72, 0.70],
              "cyberpunk mystic woman portrait illuminated by amber candles on neon rooftop",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1"),
            p("cv_cast_lucia", 1308.0, [0.24, 0.12, 0.68, 0.70],
              "young cyberpunk survivor woman with mohawk and red armbands outside night bunker",
              preset="dialogue_clean", anchor=[0.48, 0.28], src="V2"),
            p("cv_cast_valdes", 318.0, [0.42, 0.14, 0.68, 0.70],
              "gray-haired cyberpunk doctor in sleeveless vest and stethoscope inside rainy Little China court",
              preset="dialogue_clean", anchor=[0.50, 0.30], src="V2"),
            p("cv_cast_solis", 1590.0, [0.38, 0.08, 0.64, 0.68],
              "cold silver-haired corporate cult leader in black and crimson tailored suit inside underground lab",
              preset="dialogue_clean", anchor=[0.50, 0.26], src="V2"),
            p("cv_dossier_teaser", 180.0, [0.16, 0.14, 0.76, 0.70],
              "crimson glowing Tarot vigil candles and cryogenic canister along wet Kabuki canal",
              preset="night_ink", src="V2"),
        ],
    })

    # P03: PROLOGUE OPENER — THE STAINED MOON (chapter_opener_3)
    pages.append({
        "id": "p03_p0_moon_opener",
        "layout": "chapter_opener_3",
        "page_num": 3,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // LA LUNA MANCHADA", "en": "PROLOGUE // THE STAINED MOON"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "PRÓLOGO", "en": "PROLOGUE"},
            "title": {"es": "LA LUNA MANCHADA", "en": "THE STAINED MOON"},
            "location": {"es": "BADLANDS Y CALLEJÓN DE ESOTERICA // 22:08", "en": "BADLANDS & ESOTERICA ALLEY // 22:08"},
        },
        "panels": [
            p("p0_badlands_dusk", 12.0, [0.14, 0.10, 0.78, 0.72],
              "lonely desert road under sodium towers and dark evening clouds in cyberpunk Badlands",
              preset="night_ink", src="V1",
              balloons=[cap([0.05, 0.72],
                            "22:05 — Night City rara vez avisa antes de sangrar, pero esa holollamada de Misty rompió la estática del desierto.",
                            "22:05 — Night City rarely asks before bleeding, yet Misty's urgent holo tore straight through Badlands static.",
                            max_w=0.86)]),
            p("p0_misty_call", 24.0, [0.02, 0.14, 0.76, 0.72],
              "night highway holocall alert on cyberpunk visor beside lonely industrial lights",
              preset="night_ink", src="V1",
              balloons=[sp("MISTY", [0.22, 0.08],
                           "¿V? Gracias al cielo contestas. Ven al callejón trasero de Esoterica ya: desaparece gente y dejaron un altar con una carta manchada.",
                           "V? Thank God you picked up. Get to Esoterica's back alley fast—neighbors are vanishing and someone left a stained Tarot card.",
                           btype="holo", max_w=0.74)]),
            p("p0_watson_arrival", 96.0, [0.16, 0.10, 0.76, 0.74],
              "steaming neon alleyways and skyscrapers of Watson Little China under midnight mist",
              preset="night_ink", src="V1",
              balloons=[cap([0.06, 0.68],
                            "Los carroñeros roban cromo a voces; nadie deja cirios húmedos antes del alba.",
                            "Scavengers hunt loud chrome; nobody arranges melted beeswax before sunrise.",
                            max_w=0.84)]),
        ],
    })

    # P04: PROLOGUE — ALLEY CANDLE SHRINE & KIROSHI SCAN (dialogue_5_top_wide)
    pages.append({
        "id": "p04_p0_alley_shrine",
        "layout": "dialogue_5_top_wide",
        "page_num": 4,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // EL ALTAR DE ESOTERICA", "en": "PROLOGUE // ESOTERICA SHRINE"},
        "panels": [
            p("p0_shrine_wide", 120.0, [0.18, 0.10, 0.76, 0.70],
              "flickering array of golden votive candles beneath brick overhang beside distressed woman in cyberpunk alley",
              preset="night_ink", anchor=[0.5, 0.34], src="V1",
              balloons=[sp("MISTY", [0.05, 0.08],
                           "No la toques todavía. Escanéala primero. La dejaron antes del alba sin que nadie viera quién fue.",
                           "Don't touch it yet, V. Scan it first. They left it before dawn without anyone seeing who it was.",
                           tail=[0.46, 0.42], max_w=0.86)]),
            p("p0_kiroshi_scan", 132.0, [0.20, 0.14, 0.76, 0.70],
              "glowing golden votive grid and Tarot card on narrow steel table under warm amber light",
              preset="scope_precision", src="V1",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.24]],
              balloons=[
                  sfx([0.52, 0.16], "¡ZZZT-SCAN!", "ZZZT-SCAN!", font_px=20, rot=-5),
                  cap([0.06, 0.68], "Ópticas Kiroshi: lectura bioquímica sobre la carta.", "Kiroshi Optics: biochemical sweep active.", max_w=0.84),
              ]),
            p("p0_porphyrin_find", 144.0, [0.22, 0.14, 0.74, 0.70],
              "candlelit table and solemn woman staring down at stained Tarot card in warm amber glow",
              preset="dialogue_clean", anchor=[0.5, 0.30], src="V1",
              balloons=[sp("V", [0.06, 0.62],
                           "No es sangre común: es hemoglobina sintética con porfirinas reactivas. Quien sangró sufriría quemaduras internas al sol.",
                           "That's synthetic hemoglobin loaded with reactive porphyrins. Whoever bled here would suffer internal burns in direct sunlight.",
                           max_w=0.88)]),
            p("p0_misty_shock", 158.0, [0.28, 0.12, 0.72, 0.68],
              "close portrait of worried misty woman illuminated warmly against brick wall graffiti",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Es de Lucía... la chica del abrigo verde que barre el escaparate.",
                           "It belongs to Lucía... the girl in the green coat who sweeps my storefront.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("p0_moon_notches", 168.0, [0.24, 0.14, 0.74, 0.70],
              "two tall black pillar candles and dozens of flickering votives beside Tarot card",
              preset="night_ink", src="V1",
              balloons=[sp("MISTY", [0.05, 0.60],
                           "Dos muescas con la uña en La Luna: «Estoy despierta en la oscuridad, sin poder salir a la luz».",
                           "Two fingernail notches on The Moon: 'Awake in the dark, unable to step into the light.'",
                           tail=[0.46, 0.40], max_w=0.88)]),
        ],
    })

    # P05: PROLOGUE — MATEO, THE BLACK VAN & ROOFTOP RENDEZVOUS (grid_4_classic)
    pages.append({
        "id": "p05_p0_van_clue",
        "layout": "grid_4_classic",
        "page_num": 5,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // EL CORO PÁLIDO", "en": "PROLOGUE // THE PALE CHORUS"},
        "panels": [
            p("p0_mateo_lead", 180.0, [0.24, 0.14, 0.74, 0.70],
              "cyberpunk woman explaining missing neighborhood friends beside glowing candlelight",
              preset="dialogue_clean", anchor=[0.5, 0.30], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Tres noches sin volver a Kabuki. Y antes cayó Mateo, técnico nocturno de Northside.",
                           "Missing three nights from Kabuki. Days earlier, Mateo vanished from Northside docks.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("p0_black_van", 204.0, [0.24, 0.14, 0.74, 0.70],
              "shadowy brick alley behind Esoterica illuminated by yellow votives at night",
              preset="night_ink", src="V1",
              balloons=[sp("MISTY", [0.06, 0.66],
                           "Un furgón negro sin matrícula vigiló esta esquina dos madrugadas y apagaron las farolas.",
                           "An unmarked black van idled opposite this corner two nights straight before the streetlights died.",
                           tail=[0.46, 0.44], max_w=0.86)]),
            p("p0_night_clinic", 216.0, [0.26, 0.14, 0.72, 0.70],
              "dramatic shadowed portrait of anxious woman whispering beside Tarot table",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Aceptó un tratamiento nocturno gratuito contra el smog... llamado «El Coro Pálido».",
                           "She signed up for a free night-shift smog clinic calling itself 'The Pale Chorus.'",
                           tail=[0.48, 0.44], max_w=0.86)]),
            p("p0_rooftop_ask", 240.0, [0.24, 0.14, 0.74, 0.70],
              "warm amber candle shrine below brick awning at night",
              preset="night_ink", src="V1",
              balloons=[sp("MISTY", [0.06, 0.64],
                           "Sube a la azotea cuando anochezca del todo. A las diez te muestro sus notas.",
                           "Meet me up on the rooftop after full dark. At ten I'll show you everything she left.",
                           tail=[0.48, 0.42], max_w=0.86)]),
        ],
    })

    # P06: PROLOGUE — NIGHTFALL OVER LITTLE CHINA TO ROOFTOP (cinema_widescreen_3)
    pages.append({
        "id": "p06_p0_nightfall_climb",
        "layout": "cinema_widescreen_3",
        "page_num": 6,
        "running_head": {"es": "PRÓLOGO // AZOTEA DE ESOTERICA", "en": "PROLOGUE // ESOTERICA ROOFTOP"},
        "panels": [
            p("p0_alley_wait", 264.0, [0.22, 0.14, 0.76, 0.70],
              "warm candlelit alleyway shrine waiting under darkening Watson sky",
              preset="night_ink", src="V1",
              balloons=[cap([0.05, 0.08],
                            "22:00 EN PUNTO — La lluvia limpia el hollín sobre Little China mientras V sube a la sexta planta.",
                            "22:00 SHARP — Rain washes neon soot off Little China as V climbs to the sixth-floor cornice.",
                            max_w=0.86)]),
            p("p0_littlechina_neon", 612.0, [0.16, 0.10, 0.76, 0.72],
              "rainy neon Little China street flanked by towering holograms and wet asphalt",
              preset="flight_vista", src="V1",
              balloons=[cap([0.05, 0.66],
                            "Donde las corporaciones cobran el oxígeno por minuto, la soledad recluta más rápido que la fuerza.",
                            "Where corporations meter breath by the minute, loneliness recruits faster than handcuffs.",
                            max_w=0.86)]),
            p("p0_rooftop_arrive", 300.0, [0.24, 0.12, 0.74, 0.72],
              "misty woman seated at rooftop Tarot table surrounded by yellow latticework and city neon glow",
              preset="dialogue_clean", anchor=[0.5, 0.30], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Gracias por subir a las diez, V. Aquí arriba el tráfico no tapa lo que Lucía escribió.",
                           "Thank you for coming at ten, V. Up here rain drowns out street noise and prying ears.",
                           tail=[0.48, 0.44], max_w=0.84)]),
        ],
    })

    # P07: PROLOGUE — ROOFTOP THREE-CARD SPREAD (dialogue_5_mid_wide)
    pages.append({
        "id": "p07_p0_tarot_spread",
        "layout": "dialogue_5_mid_wide",
        "page_num": 7,
        "running_head": {"es": "PRÓLOGO // TRES ARCANOS BAJO LA LLUVIA", "en": "PROLOGUE // THREE ARCANA IN THE RAIN"},
        "panels": [
            p("p0_roof_cards", 315.0, [0.26, 0.12, 0.72, 0.70],
              "cyberpunk mystic woman leaning forward over illuminated Tarot deck against gold wall mural",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Me preguntó si uno puede entregar un trozo de sí mismo para no morir solo en esta ciudad.",
                           "She asked if you could surrender part of yourself just to keep from dying alone here.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("p0_roof_chemistry", 324.0, [0.24, 0.14, 0.74, 0.70],
              "glowing Tarot cards and spiral notebook on dark brass-rimmed table under rooftop rain",
              preset="night_ink", src="V1",
              balloons=[sp("V", [0.06, 0.64],
                           "Misty, no es magia ni maldición: es química sucia y porfirinas que hierven bajo luz UV.",
                           "It isn't a curse, Misty—it's dirty chemistry and porphyrins boiling under ultraviolet light.",
                           max_w=0.88)]),
            p("p0_roof_cult_truth", 336.0, [0.26, 0.12, 0.72, 0.70],
              "wide rooftop sanctuary framing Misty beside luminous neon skyline behind yellow screens",
              preset="dialogue_clean", anchor=[0.5, 0.30], src="V1",
              balloons=[sp("MISTY", [0.04, 0.08],
                           "Quienes aceptan esa sangre no huyen solo de la enfermedad: buscan pertenecer a algo que no los descarte al amanecer.",
                           "Kids accepting that serum aren't fleeing illness alone—they want someone who won't cast them aside at dawn.",
                           tail=[0.48, 0.42], max_w=0.88)]),
            p("p0_roof_tower_card", 348.0, [0.28, 0.14, 0.70, 0.68],
              "close view of third Tarot card held under candlelight over Esoterica rooftop table",
              preset="night_ink", src="V1",
              balloons=[sp("V", [0.06, 0.08],
                           "Espera... gira La Torre. Hay cera pegada con arena grasa.",
                           "Wait—flip The Tower over. Oily grit pressed straight into the wax.",
                           max_w=0.84)]),
            p("p0_roof_uv_lamp", 360.0, [0.26, 0.14, 0.72, 0.70],
              "golden ultraviolet inspection glow lighting card margin on Esoterica rooftop",
              preset="scope_precision", src="V1",
              balloons=[sp("V", [0.06, 0.64],
                           "Residuo petroquímico bajo 365 nm: viene de los campos petrolíferos abandonados de Northside.",
                           "Petrochemical residue glowing under 365 nm UV—straight from Northside's abandoned oilfields.",
                           max_w=0.88)]),
        ],
    })

    # P08: PROLOGUE — CUSTOM ARCANA UI & NORTHSIDE DEPARTURE (asymmetric_4_hero_left)
    pages.append({
        "id": "p08_p0_arcana_ui",
        "layout": "asymmetric_4_hero_left",
        "page_num": 8,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // CARTA FORENSE UV", "en": "PROLOGUE // UV FORENSIC TRACE"},
        "panels": [
            p("p0_roof_misty_vow", 372.0, [0.26, 0.12, 0.72, 0.72],
              "solemn mystic woman beneath glowing skyline lattice urging nighttime rescue",
              preset="dialogue_clean", anchor=[0.5, 0.30], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "La Luna, el Colgado invertido y la Torre apuntan al mismo sitio. Tráela de vuelta antes del relevo.",
                           "The Moon, Inverted Hanged Man, and The Tower converge there. Reach Northside before shift change.",
                           tail=[0.48, 0.44], max_w=0.86)]),
            p("p0_tarot_codeware_ui", 408.0, [0.14, 0.14, 0.86, 0.76],
              "crisp dark cyberpunk forensic Codex Tarot Spread UI showing Moon Inverted Hanged Man and Tower cards",
              preset="scope_precision", src="V1",
              balloons=[cap([0.05, 0.06],
                            "LENTE FORENSE // CÓDICE DE ARCANOS Y TRAZA NOX-9.",
                            "FORENSIC LENS // ARCANA SPREAD & NOX-9 TRACE.",
                            max_w=0.88)]),
            p("p0_codex_shards", 456.0, [0.14, 0.14, 0.86, 0.78],
              "glowing holographic cyberpunk Arcana tactical dossier interface on dark crimson slate",
              preset="scope_precision", src="V1",
              balloons=[cap([0.05, 0.68],
                            "Lámpara 365 nm: fotólisis oxidativa apaga regeneración nocturna.",
                            "365 nm UV triggers oxidative photolysis, shutting down regen.",
                            max_w=0.88)]),
            p("p0_northside_approach", 492.0, [0.16, 0.10, 0.76, 0.72],
              "dark silhouetted industrial oil rigs and blinking lights across wet Northside mudflats",
              preset="night_ink", src="V1",
              balloons=[cap([0.05, 0.68],
                            "Campos petrolíferos de Northside — medianoche cerrado.",
                            "Northside Industrial Oilfields — deep past midnight.",
                            max_w=0.84)]),
        ],
    })

    # P09: PROLOGUE CLIMAX — NORTHSIDE OILFIELDS & 365nm UV RAID (action_diagonal_4)
    pages.append({
        "id": "p09_p0_northside_uv",
        "layout": "action_diagonal_4",
        "page_num": 9,
        "dark_paper": True,
        "running_head": {"es": "PRÓLOGO // ULTRAVIOLETA SOBRE NORTHSIDE", "en": "PROLOGUE // ULTRAVIOLET OVER NORTHSIDE"},
        "panels": [
            p("p0_oil_yard_entry", 504.0, [0.16, 0.12, 0.76, 0.72],
              "rusted steel oilfield yard lit by amber votives and eerie industrial tripod lamp at night",
              preset="night_ink", src="V1",
              balloons=[cap([0.04, 0.08],
                            "Un santuario clandestino bajo bombas oxidadas, protegido por un emisor UV de 365 nm.",
                            "An improvised shrine beneath rusted pumpjacks—flooded by an industrial 365 nm UV tripod.",
                            max_w=0.86)]),
            p("p0_acolyte_ambush", 516.0, [0.16, 0.12, 0.76, 0.74],
              "shadowy pale chorus cult guards opening fire around glowing oilfield candles",
              preset="action_high", src="V1",
              balloons=[sp("ACÓLITO", [0.06, 0.08],
                           "¡La noche pertenece al Coro! ¡Arrodíllate o sangra sobre el polvo!",
                           "Night belongs to the Chorus! Bleed into the grit or kneel before the Veil!",
                           max_w=0.86)]),
            p("p0_uv_overload_warn", 528.0, [0.16, 0.12, 0.76, 0.72],
              "fierce gunfight sparks beside glowing crimson altar and nanite regenerative cultist",
              preset="action_high", src="V1",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.25]],
              balloons=[
                  sfx([0.12, 0.16], "¡BLAMM!", "BLAMM!", font_px=24, rot=-8),
                  sp("V", [0.06, 0.64], "¡Sus heridas se cierran solas! ¡Sobrecarga ese emisor UV!", "Chrome stitches their flesh shut! Overload that UV rig!", max_w=0.86),
              ]),
            p("p0_uv_detonation", 552.0, [0.16, 0.12, 0.76, 0.74],
              "heavy tactical shotgun firing crimson-violet electrical flash flooding Northside shrine",
              preset="action_high", src="V1",
              balloons=[
                  sfx([0.50, 0.14], "¡KKK-ZAP!", "KKK-ZAP!", font_px=24, rot=6),
                  cap([0.05, 0.70], "Fotólisis UV 365 nm: cromo dérmico frito al instante.", "365 nm UV burst fries subdermal regen on impact.", max_w=0.84),
              ]),
        ],
    })

    # P10: PROLOGUE CLOSURE — NOX-9 VIAL, PALE FANG & ROOFTOP DEBRIEF (rapid_6_grid)
    pages.append({
        "id": "p10_p0_closure",
        "layout": "rapid_6_grid",
        "page_num": 10,
        "running_head": {"es": "CIERRE PRÓLOGO // COLMILLO PÁLIDO", "en": "PROLOGUE END // PALE FANG"},
        "panels": [
            p("p0_shrine_loot", 540.0, [0.18, 0.25, 0.76, 0.74],
              "glowing altar table strewn with clinical plasma vials and candle trays beside oil barrels",
              preset="scope_precision", src="V1",
              balloons=[cap([0.05, 0.08],
                            "Vial vacío NOX-9 + albarán: «Sujeto L-14 — Lucía Reyes. Trasladar antes del relevo».",
                            "Empty NOX-9 vial & torn slip: 'Subject L-14 — Lucía Reyes. Transfer before pier change.'",
                            max_w=0.88)]),
            p("p0_pale_fang_find", 564.0, [0.16, 0.12, 0.76, 0.72],
              "darkened industrial yard holding recovered iconic neurotoxin knife weapon stash",
              preset="night_ink", src="V1",
              balloons=[cap([0.06, 0.66],
                            "Recuperada del alijo: hoja neurotóxica «Colmillo Pálido» (+1.200 €$).",
                            "Recovered from shrine stash: Iconic neurotoxin blade 'Pale Fang' (+1,200 €$).",
                            max_w=0.86)]),
            p("p0_watson_return", 576.0, [0.16, 0.12, 0.76, 0.74],
              "illuminated night expressway leading back toward Watson district towers",
              preset="flight_vista", src="V1",
              balloons=[cap([0.06, 0.08],
                            "Sigue viva. Regreso bajo la lluvia a Little China.",
                            "She is alive. Racing rain back toward Little China.",
                            max_w=0.84)]),
            p("p0_debrief_hope", 660.0, [0.26, 0.12, 0.72, 0.70],
              "relieved Misty standing warmly beside Tarot altar on sixth-floor rooftop",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "¿Sigue con vida? Gracias al cielo, V. Ese lote médico demuestra que aún llegamos a tiempo.",
                           "Still alive? Thank heaven, V. That medical batch code proves we aren't too late.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("p0_debrief_batch", 672.0, [0.26, 0.14, 0.72, 0.70],
              "glowing Tarot candles and misty rooftop horizon gleaming warmly over Watson",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("V", [0.06, 0.64],
                           "Vik y tus contactos pueden rastrear quién firmó este lote NOX-9.",
                           "Vik and your clinic contacts can trace who signed off on Batch NOX-9.",
                           max_w=0.86)]),
            p("p0_debrief_oath", 684.0, [0.26, 0.14, 0.72, 0.70],
              "determined mystic nodding softly beside burning pillar candles on rooftop",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V1",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "En cuanto sepamos quién firma la fórmula, iremos a por Lucía.",
                           "The second we know whose name sits on that compound, we go bring Lucía home.",
                           tail=[0.48, 0.44], max_w=0.86)]),
        ],
    })

    # P11: ACT I OPENER — PULSE OF BATCH NOX-9 (chapter_opener_3)
    pages.append({
        "id": "p11_a1_nox9_opener",
        "layout": "chapter_opener_3",
        "page_num": 11,
        "dark_paper": True,
        "running_head": {"es": "ACTO I // EL PULSO DEL LOTE NOX-9", "en": "ACT I // PULSE OF BATCH NOX-9"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO I", "en": "ACT I"},
            "title": {"es": "EL PULSO DEL LOTE NOX-9", "en": "PULSE OF BATCH NOX-9"},
            "location": {"es": "CANAL DE KABUKI Y LITTLE CHINA // 22:45", "en": "KABUKI CANAL & LITTLE CHINA // 22:45"},
        },
        "panels": [
            p("a1_misty_ping", 36.0, [0.16, 0.12, 0.76, 0.72],
              "shadowy Watson concrete stairwell pulsing crimson warning beside distant neon doors",
              preset="night_ink", src="V2",
              balloons=[sp("MISTY", [0.06, 0.08],
                           "Un viejo archivero de BioTechnica reconoció la firma NOX-9-K4: Dr. Adrián Valdés. Saltó una baliza en el canal de Kabuki.",
                           "An old Biotechnica patent clerk matched Batch NOX-9-K4 to Dr. Adrián Valdés—a live relay just pinged Kabuki Canal.",
                           btype="holo", max_w=0.88)]),
            p("a1_kabuki_sky", 120.0, [0.16, 0.10, 0.78, 0.72],
              "towering neon holographic buildings above foggy Watson Kabuki overpass at night",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Lote NOX-9-K4 — Rastro vivo hacia el muelle de drenaje.",
                            "Batch NOX-9-K4 — Live telemetry down toward the drainage dock.",
                            max_w=0.86)]),
            p("a1_canal_walk", 132.0, [0.16, 0.12, 0.76, 0.74],
              "wet nocturnal urban street leading down toward glowing crimson canal corridor",
              preset="night_ink", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Niebla negra sobre el hormigón húmedo de Kabuki.",
                            "Mist curling off black canal concrete in Kabuki.",
                            max_w=0.84)]),
        ],
    })

    # P12: ACT I — KABUKI CANAL SHRINE & BIOTECHNICA COOLER (grid_4_classic)
    pages.append({
        "id": "p12_a1_kabuki_canal",
        "layout": "grid_4_classic",
        "page_num": 12,
        "dark_paper": True,
        "running_head": {"es": "ACTO I // ALTAR DEL CANAL DE KABUKI", "en": "ACT I // KABUKI CANAL SHRINE"},
        "panels": [
            p("a1_canal_beacon", 144.0, [0.18, 0.12, 0.76, 0.72],
              "glowing turquoise cryo box and crimson flickering flare lighting dark urban drainage walkway",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "Muelle de drenaje: tres rastros abandonados a toda prisa bajo la neblina.",
                            "Drainage dock: three pieces left in haste beside black canal water.",
                            max_w=0.86)]),
            p("a1_cooler_blades", 156.0, [0.18, 0.24, 0.76, 0.74],
              "scarred white and blue biomedical cryogenic cooler glowing amber under dark concrete overhang",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.66],
                            "Nevera criogénica de BioTechnica raspada a cuchillo: frascos NOX-9-K4 y fichas L-14 / M-09.",
                            "Bladed Biotechnica cryo cooler holding empty NOX-9-K4 flasks for Lucía (L-14) and Mateo (M-09).",
                            max_w=0.88)]),
            p("a1_priestess_card", 168.0, [0.18, 0.12, 0.76, 0.72],
              "circle of burning golden votive candles pinning inverted High Priestess Tarot card on concrete",
              preset="night_ink", src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25]],
              balloons=[cap([0.06, 0.08],
                            "La Suma Sacerdotisa invertida — con la licencia médica revocada de Adrián Valdés grapada detrás.",
                            "The High Priestess inverted—with Dr. Adrián Valdés's revoked license stapled across the back.",
                            max_w=0.88)]),
            p("a1_telemetry_lock", 180.0, [0.16, 0.14, 0.76, 0.72],
              "red lit microwave telemetry beacon glowing beside votive tray in shadowy Kabuki alley",
              preset="blackwall_red", src="V2",
              balloons=[
                  sfx([0.52, 0.16], "¡PING-LOCK!", "PING-LOCK!", font_px=20, rot=5),
                  cap([0.05, 0.68], "No era culto: era una amenaza directa.", "Not worship: a warning to keep quiet.", max_w=0.84),
              ]),
        ],
    })

    # P13: ACT I — TRIANGULATING SOUTHERN LITTLE CHINA (cinema_widescreen_3)
    pages.append({
        "id": "p13_a1_littlechina_alley",
        "layout": "cinema_widescreen_3",
        "page_num": 13,
        "running_head": {"es": "ACTO I // PATIO SUR DE LITTLE CHINA", "en": "ACT I // SOUTHERN LITTLE CHINA COURT"},
        "panels": [
            p("a1_canal_exit", 192.0, [0.16, 0.12, 0.76, 0.72],
              "blinking microwave relay device beside rainy concrete bollards at night",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.08],
                            "La baliza de microondas tarda cinco segundos en triangular un patio cerrado al sur de Little China.",
                            "Five seconds is all the microwave relay needs to triangulate a hidden pedestrian court south of Little China.",
                            max_w=0.88)]),
            p("a1_city_pipes", 228.0, [0.16, 0.10, 0.76, 0.72],
              "massive overhead industrial utility pipes beneath twilight Night City megabuildings",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Lejos de las avenidas, detrás de puestos de fideos y tuberías muertas...",
                            "Tucked behind shuttered noodle stalls and overhead utility mains...",
                            max_w=0.84)]),
            p("a1_valdes_cornered", 240.0, [0.18, 0.12, 0.76, 0.72],
              "gray-haired fugutive doctor standing beside metal table with coffee cups and shard inside concrete courtyard",
              preset="dialogue_clean", anchor=[0.5, 0.34], src="V2",
              balloons=[sp("VALDÉS", [0.06, 0.08],
                           "¡Quietos—no des un paso más! Si te manda La Cantora a callarme, dispara de una vez.",
                           "Stop—don't take another step! If The Cantor sent you to silence me, just pull the trigger.",
                           tail=[0.66, 0.42], max_w=0.84)]),
        ],
    })

    # P14: ACT I — DR. ADRIÁN VALDÉS'S CONFESSION (dialogue_5_top_wide)
    pages.append({
        "id": "p14_a1_valdes_truth",
        "layout": "dialogue_5_top_wide",
        "page_num": 14,
        "running_head": {"es": "ACTO I // LA CONFESIÓN DE VALDÉS", "en": "ACT I // VALDÉS'S CONFESSION"},
        "panels": [
            p("a1_valdes_confront", 252.0, [0.22, 0.12, 0.76, 0.70],
              "older hematologist facing protagonist beside metal research table under rainy market neon",
              preset="dialogue_clean", anchor=[0.55, 0.32], src="V2",
              balloons=[sp("V", [0.05, 0.08],
                           "Tranquilo, Adrián. No soy del Coro Pálido. Vengo por el lote NOX-9-K4, por Lucía Reyes y por Mateo.",
                           "Easy, Dr. Valdés. Not Pale Chorus. I'm here about Batch NOX-9-K4, Lucía Reyes, and Mateo.",
                           max_w=0.88)]),
            p("a1_valdes_smog", 264.0, [0.34, 0.12, 0.74, 0.70],
              "tired scientist wearing stethoscope explaining failed pulmonary medicine under dim strips",
              preset="dialogue_clean", anchor=[0.54, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.05, 0.08],
                           "Creé NOX-9 para salvar pulmones obreros sin cromo caro.",
                           "I built NOX-9 to heal choked dockworker lungs without pricey chrome.",
                           tail=[0.56, 0.42], max_w=0.86)]),
            p("a1_valdes_porphyrin", 276.0, [0.30, 0.12, 0.75, 0.59],
              "dramatic closeup of cornered doctor confessing phototoxic disaster",
              preset="dialogue_clean", anchor=[0.55, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.05, 0.66],
                           "Las porfirinas saturaron la piel: el sol convertía cada capilar en ácido y BioTechnica me echó.",
                           "Reactive porphyrins saturated skin until sunlight turned veins to acid—so Biotechnica purged my lab.",
                           tail=[0.54, 0.40], max_w=0.88)]),
            p("a1_valdes_solis", 288.0, [0.36, 0.12, 0.72, 0.70],
              "remorseful doctor looking down beside illuminated courtyard stalls",
              preset="dialogue_clean", anchor=[0.52, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.06, 0.08],
                           "Vendí las patentes a la Dra. Helena Solís creyendo que depuraría el compuesto.",
                           "I sold my patents to Dr. Helena Solís, trusting she had funds to finish purifying it.",
                           tail=[0.50, 0.44], max_w=0.86)]),
            p("a1_valdes_cult", 300.0, [0.24, 0.12, 0.76, 0.70],
              "veteran scientist gesturing helplessly in neon-drenched back alley",
              preset="dialogue_clean", anchor=[0.55, 0.30], src="V2",
              balloons=[sp("VALDÉS", [0.05, 0.60],
                           "Se autonombró «La Cantora» e hizo del miedo al alba una jaula química semanal.",
                           "She renamed herself 'The Cantor' and weaponized fear of sunrise into a chemical leash.",
                           tail=[0.56, 0.40], max_w=0.88)]),
        ],
    })

    # P15: ACT I — NOCTURNAL CHOIR & MERCY ON THE LEDGER (dialogue_5_mid_wide)
    pages.append({
        "id": "p15_a1_valdes_mercy",
        "layout": "dialogue_5_mid_wide",
        "page_num": 15,
        "running_head": {"es": "ACTO I // EL CORO EN LAS BADLANDS", "en": "ACT I // BUNKER CHOIR"},
        "panels": [
            p("a1_valdes_dialysis", 306.0, [0.32, 0.12, 0.74, 0.70],
              "quiet fugitive doctor speaking softly beside stacked courtyard crates",
              preset="dialogue_clean", anchor=[0.54, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.05, 0.66],
                           "Bajo diálisis profunda dibujan Arcanos y oyen un coro resonando desde un búnker en las Badlands.",
                           "Under deep dialysis initiates sketch Arcana and hear a choir humming from a Badlands bunker.",
                           tail=[0.52, 0.42], max_w=0.88)]),
            p("a1_valdes_esoterica", 312.0, [0.22, 0.12, 0.76, 0.70],
              "ambient rainy courtyard glowing under overhead market lamps",
              preset="dialogue_clean", anchor=[0.55, 0.30], src="V2",
              balloons=[sp("VALDÉS", [0.06, 0.68],
                           "Solís vigilaba Esoterica como si la tienda de Misty resonara con esa misma frecuencia.",
                           "Solís fixated on Esoterica as if Misty's shop echoed that exact sub-audible carrier.",
                           tail=[0.54, 0.42], max_w=0.86)]),
            p("a1_valdes_table", 248.0, [0.20, 0.26, 0.56, 0.72],
              "steel research table scattered with encrypted shard cold coffee cups and hematology printouts",
              preset="night_ink", src="V2",
              balloons=[sp("V", [0.05, 0.08],
                           "Aún puedes deshacer parte de esto, Adrián. Dame tus códigos, el muelle oeste y los archivos NOX-9. Voy a sacar a Lucía y Mateo.",
                           "You can still undo part of this ledger, Adrián. Hand over your codes, the pier coords, and NOX-9 files—I'm pulling them out.",
                           max_w=0.88)]),
            p("a1_valdes_relief", 318.0, [0.36, 0.12, 0.72, 0.70],
              "exhausted scientist exhaling in relief upon receiving compassion instead of execution",
              preset="dialogue_clean", anchor=[0.52, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.06, 0.08],
                           "Gracias por escuchar antes de juzgar. Coge el pincho de la mesa.",
                           "Thank you for hearing me out before judging. Take the shard on the table.",
                           tail=[0.50, 0.42], max_w=0.86)]),
            p("a1_valdes_phrase", 324.0, [0.26, 0.12, 0.75, 0.70],
              "doctor clasping hands beside neon-lit court pointing toward West Pier route",
              preset="dialogue_clean", anchor=[0.55, 0.28], src="V2",
              balloons=[sp("VALDÉS", [0.05, 0.60],
                           "Santo y seña nocturno: «La sombra bebe antes del alba». Y cuidado... dicen que terminó el suero NOX-9B sin porfirinas.",
                           "Passphrase: 'The shadow drinks before dawn.' And hurry—Solís claims NOX-9B nearly beats UV burns.",
                           tail=[0.54, 0.40], max_w=0.88)]),
        ],
    })

    # P16: ACT I — HEADING FOR WATSON WEST PIER (asymmetric_4_hero_right)
    pages.append({
        "id": "p16_a1_pier_transit",
        "layout": "asymmetric_4_hero_right",
        "page_num": 16,
        "dark_paper": True,
        "running_head": {"es": "ACTO I // RUMBO AL MUELLE OESTE", "en": "ACT I // BOUND FOR WEST PIER"},
        "panels": [
            p("a1_pier_street1", 444.0, [0.16, 0.10, 0.76, 0.74],
              "rain-drenched neon avenue in Watson under midnight overcast sky",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "Pincho cifrado cargado tras las ópticas.",
                            "Valdés's cipher shard slotted behind optics.",
                            max_w=0.84)]),
            p("a1_pier_alley_kiosk", 456.0, [0.16, 0.12, 0.76, 0.72],
              "glowing holographic kiosk and neon green sign along damp Watson crosswalk",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Sin desenfundar. Un farol limpio ahorra sangre.",
                            "Holstered iron. A clean bluff saves bloodshed.",
                            max_w=0.86)]),
            p("a1_pier_gate_approach", 480.0, [0.16, 0.10, 0.76, 0.74],
              "industrial harbor checkpoint lit by billboards and yellow dock security lamps",
              preset="night_ink", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Muelle Oeste de Watson — 23:26.",
                            "Watson West Pier Cryo Checkpoint — 23:26.",
                            max_w=0.84)]),
            p("a1_pier_checkpoint", 492.0, [0.18, 0.10, 0.76, 0.72],
              "armored cryo berth entrance framed by twin violet UV floodlamps and night sentries",
              preset="night_ink", src="V2",
              balloons=[sp("V", [0.06, 0.08],
                           "Torres UV de 365 nm flanqueando la pasarela y tres centinelas en puerta. Hora de probar el santo y seña.",
                           "Twin 365 nm UV towers flanking the berth and three sentries watching. Time to test Valdés's cipher.",
                           max_w=0.86)]),
        ],
    })

    # P17: ACT I — WEST PIER STEALTH CIPHER BLUFF (asymmetric_4_hero_left)
    pages.append({
        "id": "p17_a1_pier_stealth",
        "layout": "asymmetric_4_hero_left",
        "page_num": 17,
        "running_head": {"es": "ACTO I // LA SOMBRA BEBE ANTES DEL ALBA", "en": "ACT I // SHADOW DRINKS BEFORE DAWN"},
        "panels": [
            p("a1_pier_sentinel", 516.0, [0.22, 0.12, 0.74, 0.70],
              "tall tattooed Pale Chorus sentry blocking glowing cryogenic pier booth between UV lamps",
              preset="dialogue_clean", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("CENTINELA", [0.06, 0.08],
                           "Alto ahí, sangre tibia. Nadie pisa el muelle criogénico sin pronunciar el velo de La Cantora.",
                           "Halt right there, warmblood. Nobody steps onto the cryo pier without speaking The Cantor's veil.",
                           tail=[0.46, 0.44], max_w=0.86)]),
            p("a1_pier_bluff_speak", 509.0, [0.24, 0.12, 0.72, 0.68],
              "tense night sentry facing intruder under red and emerald pier lamps",
              preset="dialogue_clean", anchor=[0.48, 0.30], src="V2",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.25]],
              balloons=[sp("V", [0.05, 0.64],
                           "«La sombra bebe antes del alba». El doctor Valdés me envía a verificar el manifiesto nocturno.",
                           "'The shadow drinks before dawn.' Dr. Valdés sent me to verify tonight's cryo manifest.",
                           max_w=0.88)]),
            p("a1_pier_yield", 522.0, [0.24, 0.14, 0.74, 0.70],
              "harbor sentry stepping aside respectfully before illuminated shipping container",
              preset="night_ink", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("CENTINELA", [0.06, 0.08],
                           "Que el frío te guarde, iniciado. La terminal del fondo está abierta para el relevo.",
                           "May the cold keep you, initiate. Far terminal's unlocked for handoff—don't linger near the vats.",
                           tail=[0.48, 0.44], max_w=0.86)]),
            p("a1_pier_terminal", 528.0, [0.18, 0.14, 0.76, 0.72],
              "glowing crimson cryogenic manifest terminal beside armored pier containment van",
              preset="scope_precision", src="V2",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.25]],
              balloons=[cap([0.05, 0.08],
                            "CERO DISPAROS. LEDGER COPIADO: Sujeto L-14 y M-09 rumbo a las Badlands...",
                            "ZERO SHOTS FIRED. LEDGER PULLED: Subject L-14 & M-09 routed to the Badlands...",
                            max_w=0.88)]),
        ],
    })

    # P18: ACT I — NEXUS OF SILENCE & RETURN TO ESOTERICA (grid_4_classic)
    pages.append({
        "id": "p18_a1_nexus_return",
        "layout": "grid_4_classic",
        "page_num": 18,
        "dark_paper": True,
        "running_head": {"es": "ACTO I // NEXO DE SILENCIO", "en": "ACT I // NEXUS OF SILENCE"},
        "panels": [
            p("a1_pier_red_alert", 540.0, [0.16, 0.12, 0.76, 0.74],
              "darkened Watson docks corner lit by glaring neon green billboard after stealth extraction",
              preset="blackwall_red", src="V2",
              balloons=[cap([0.05, 0.08],
                            "ÚLTIMA LÍNEA DEL REGISTRO: «ESOTERICA DE MISTY // DESIGNACIÓN: NEXO DE SILENCIO — VIGILANCIA PRIORITARIA».",
                            "PRIORITY LOG FOOTER: 'MISTY'S ESOTERICA // DESIGNATION: NEXUS OF SILENCE — PRIORITY WATCH.'",
                            max_w=0.88)]),
            p("a1_tunnel_transit", 564.0, [0.16, 0.10, 0.76, 0.72],
              "narrow rainy cyberpunk canyon alley overhead cables glowing misty dawn haze",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Si Solís acaba el NOX-9B sin porfirinas, la luz UV dejará de frenar al Coro.",
                            "Once Solís finishes NOX-9B, ultraviolet traps stop burning the Chorus forever.",
                            max_w=0.86)]),
            p("a1_esoterica_stair", 576.0, [0.16, 0.12, 0.76, 0.74],
              "cyan-lit tenement stairwell leading back up to Misty's rooftop sanctuary",
              preset="night_ink", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Regreso urgente a Little China antes de que cierren la trampa.",
                            "Racing back up to Esoterica before the Chorus seals Watson.",
                            max_w=0.84)]),
            p("a1_misty_welcomes", 588.0, [0.26, 0.12, 0.72, 0.70],
              "relieved Misty raising both hands warmly behind rooftop Tarot altar",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25]],
              balloons=[sp("MISTY", [0.06, 0.08],
                           "¡Has vuelto intacto del Muelle Oeste! Dime qué encontraste en ese registro.",
                           "You walked off West Pier clean! Tell me what showed up in that manifest.",
                           tail=[0.48, 0.42], max_w=0.86)]),
        ],
    })

    # P19: ACT I CLOSURE — SILENT VEIL & TRIANGULATION (dialogue_5_top_wide)
    pages.append({
        "id": "p19_a1_debrief_weapon",
        "layout": "dialogue_5_top_wide",
        "page_num": 19,
        "running_head": {"es": "CIERRE ACTO I // VELO SILENCIOSO", "en": "ACT I END // SILENT VEIL"},
        "panels": [
            p("a1_debrief_nox9b", 600.0, [0.26, 0.12, 0.72, 0.70],
              "serious Misty listening across burning candles on neon-ringed rooftop terrace",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V2",
              balloons=[sp("MISTY", [0.05, 0.08],
                           "¿«Nexo de Silencio»? Si termina el suero NOX-9B, cerrará Esoterica como tapó cada puerta detrás de Lucía.",
                           "'Nexus of Silence'? If she completes NOX-9B, she'll erase Esoterica just like every clue behind Lucía.",
                           tail=[0.48, 0.42], max_w=0.88)]),
            p("a1_debrief_vik", 636.0, [0.28, 0.12, 0.72, 0.70],
              "determined mystic gesturing beside golden wall emblem on Little China terrace",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V2",
              balloons=[sp("MISTY", [0.05, 0.08],
                           "Voy a bajar la verja con Vik y triangular los repetidores del desierto.",
                           "Vik and I will bolt the shutters and cross-check those convoy beacons across the Badlands.",
                           tail=[0.48, 0.44], max_w=0.86)]),
            p("a1_debrief_gift", 672.0, [0.26, 0.12, 0.72, 0.70],
              "Misty sliding suppressed pistol and credchip forward beside glowing Tarot cards",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V2",
              balloons=[cap([0.05, 0.66],
                            "CIERRE ACTO I: +2.500 €$ y pistola silenciada «Velo Silencioso» (Nue neurotóxica).",
                            "ACT I END: +2,500 € & Iconic suppressed Nue pistol 'Silent Veil' (porphyrin rounds).",
                            max_w=0.88)]),
            p("a1_debrief_promise", 684.0, [0.26, 0.14, 0.72, 0.70],
              "steady protagonist oath exchanged across candlelit rooftop altar",
              preset="dialogue_clean", anchor=[0.5, 0.28], src="V2",
              balloons=[sp("V", [0.06, 0.64],
                           "Baja las persianas y ten el holo cerca, Misty. En cuanto fijes ese búnker, voy a las Badlands.",
                           "Keep the shutters locked and your holo close. The moment you ping that bunker, I ride south.",
                           max_w=0.86)]),
            p("a1_codex_full", 708.0, [0.12, 0.08, 0.88, 0.80],
              "crisp dark red cyberpunk quest journal UI summarizing West Pier and Badlands NOX-9B briefing",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.06],
                            "ARCHIVO DE MISIÓN: SEÑALES TRIANGULADAS AL SUR DE BIOTECHNICA FLATS.",
                            "MISSION LOG: SOUTHERN REPEATERS LOCKED ONTO BIOTECHNICA FLATS.",
                            max_w=0.88)]),
        ],
    })

    # P20: ACT II OPENER — LITURGY OF ASH (chapter_opener_3)
    pages.append({
        "id": "p20_a2_badlands_opener",
        "layout": "chapter_opener_3",
        "page_num": 20,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // LITURGIA DE CENIZA", "en": "ACT II // LITURGY OF ASH"},
        "chrome": {
            "kind": "act_opener",
            "act": {"es": "ACTO II", "en": "ACT II"},
            "title": {"es": "LITURGIA DE CENIZA", "en": "LITURGY OF ASH"},
            "location": {"es": "LLANURAS DE BIOTECHNICA // NOCHE", "en": "BIOTECHNICA FLATS // NIGHT"},
        },
        "panels": [
            p("a2_misty_triang", 732.0, [0.02, 0.14, 0.76, 0.72],
              "darkened urban alley corridor receiving urgent Badlands holocall alert",
              preset="night_ink", src="V2",
              balloons=[sp("MISTY", [0.22, 0.08],
                           "¡Triangulado! El convoy nocturno hizo parada en un patio de servicio de las Llanuras de BioTechnica antes de bajar al búnker.",
                           "Locked on! The convoy paused at a deserted Biotechnica Flats service yard before dropping into Solís's bunker.",
                           btype="holo", max_w=0.74)]),
            p("a2_edge_of_flats", 816.0, [0.16, 0.10, 0.76, 0.74],
              "dark desert highway border lit by solitary sodium lamps and distant factory haze",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Dejando atrás los neones de Night City hacia el viento rojo del sur.",
                            "Leaving Watson's neon behind for scrub brush and desert sodium lamps.",
                            max_w=0.86)]),
            p("a2_apollo_highway", 840.0, [0.16, 0.12, 0.76, 0.74],
              "cyberpunk off-road motorcycle racing down dark wet desert road at midnight",
              preset="flight_vista", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Rumbo al sur en la Apollo — último rastro del convoy L-14.",
                            "Throttling south on Scorpion's Apollo—last trace of Convoy L-14.",
                            max_w=0.84)]),
        ],
    })

    # P21: ACT II — RIDING THROUGH BIOTECHNICA FLATS (cinema_widescreen_3)
    pages.append({
        "id": "p21_a2_flats_ride",
        "layout": "cinema_widescreen_3",
        "page_num": 21,
        "running_head": {"es": "ACTO II // LLANURAS DE BIOTECHNICA", "en": "ACT II // BIOTECHNICA FLATS"},
        "panels": [
            p("a2_ride_dish", 864.0, [0.16, 0.12, 0.76, 0.74],
              "motorcycle silhouette riding past massive radio dishes against bruised Badlands night horizon",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.08],
                            "22:26 — Más allá de los invernaderos de proteína y las antenas ciegas...",
                            "22:26 — Past protein farms and dead microwave dishes along the perimeter...",
                            max_w=0.86)]),
            p("a2_ride_flares", 900.0, [0.16, 0.12, 0.76, 0.74],
              "red signal flares burning beside abandoned cargo trailer in dark desert compound",
              preset="blackwall_red", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Bengalas rojas en un patio de servicio cerrado: un equipo de limpieza aún custodia la carga.",
                            "Red floodlamps burning round a desert trailer drop—a Pale Chorus cleanup crew still holds the gravel.",
                            max_w=0.88)]),
            p("a2_ambush_sight", 912.0, [0.16, 0.12, 0.76, 0.74],
              "armed night mercenaries illuminated by crimson flares near desert convoy trailer",
              preset="action_high", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Aquí fuera nadie pide santo y seña.",
                            "No passphrases work out here in red dirt.",
                            max_w=0.82)]),
        ],
    })

    # P22: ACT II — CONVOY DROP SKIRMISH (action_diagonal_4)
    pages.append({
        "id": "p22_a2_flats_ambush",
        "layout": "action_diagonal_4",
        "page_num": 22,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // TIROTEO EN EL CONVOY", "en": "ACT II // CONVOY DROP SKIRMISH"},
        "panels": [
            p("a2_flats_shotgun1", 924.0, [0.16, 0.12, 0.76, 0.74],
              "heavy Carnage shotgun aimed through red flare smoke at desert cleanup squad",
              preset="action_high", src="V2",
              balloons=[sfx([0.12, 0.16], "¡KA-BOOM!", "KA-BOOM!", font_px=26, rot=-8)]),
            p("a2_flats_flank", 948.0, [0.16, 0.12, 0.76, 0.74],
              "gunfire flashes erupting across wet dirt past crimson convoy barriers",
              preset="action_high", src="V2",
              balloons=[sp("CORO", [0.06, 0.08],
                           "¡Quemen las pruebas y cubran el remolque!",
                           "Torch the manifest and cover the drop trailer!",
                           max_w=0.84)]),
            p("a2_flats_blast", 972.0, [0.16, 0.12, 0.76, 0.74],
              "blazing shotgun muzzle blast illuminating nocturnal sentry behind cryo cables",
              preset="action_high", src="V2",
              balloons=[sfx([0.52, 0.16], "¡BLAM-BLAM!", "BLAM-BLAM!", font_px=22, rot=6)]),
            p("a2_flats_finish", 984.0, [0.16, 0.12, 0.76, 0.74],
              "explosive close-quarters shotgun recoil lighting crimson desert compound",
              preset="action_high", src="V2",
              balloons=[cap([0.05, 0.70],
                            "Último centinela abatido junto al remolque.",
                            "Last nocturnal sentry down beside the convoy.",
                            max_w=0.84)]),
        ],
    })

    # P23: ACT II — SWEEPING THE SERVICE YARD (grid_4_classic)
    pages.append({
        "id": "p23_a2_yard_sweep",
        "layout": "grid_4_classic",
        "page_num": 23,
        "running_head": {"es": "ACTO II // REGISTRO DEL PATIO", "en": "ACT II // SWEEPING THE YARD"},
        "panels": [
            p("a2_yard_flash", 996.0, [0.16, 0.12, 0.76, 0.74],
              "sparks flying beneath floodlit desert trailer during final perimeter sweep",
              preset="action_high", src="V2",
              balloons=[sfx([0.14, 0.16], "¡KRAK!", "KRAK!", font_px=24, rot=-6)]),
            p("a2_yard_push", 1008.0, [0.16, 0.12, 0.76, 0.74],
              "merc crossing shadowy container corridor checking fallen sentries",
              preset="night_ink", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Olor a pólvora fría y cable criogénico roto.",
                            "Cordite cooling over severed cryo umbilicals.",
                            max_w=0.84)]),
            p("a2_yard_radar", 1020.0, [0.16, 0.12, 0.76, 0.74],
              "desert night compound quiet beneath towering microwave dish silhouette",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "Silencio en la grava. Tres piezas cuentan qué ocurrió aquí hace dos noches.",
                            "Silence over the gravel. Three fragments tell what happened here two nights back.",
                            max_w=0.88)]),
            p("a2_cryopod_l14", 1044.0, [0.18, 0.12, 0.76, 0.74],
              "opened blue cryogenic transfer pod surrounded by vials marked NOX-9B on desert floor",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Crio-cápsula abierta: «Sujeto L-14 — Lucía Reyes» junto a muestras NOX-9B.",
                            "Unsealed Cryo-Pod: 'Subject L-14 — Lucía Reyes' beside NOX-9B vials.",
                            max_w=0.88)]),
        ],
    })

    # P24: ACT II — MATEO'S SACRIFICE & RELAY HANDSHAKE (dialogue_5_bot_wide)
    pages.append({
        "id": "p24_a2_mateo_clue",
        "layout": "dialogue_5_bot_wide",
        "page_num": 24,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // EL SACRIFICIO DE MATEO", "en": "ACT II // MATEO'S SACRIFICE"},
        "panels": [
            p("a2_mateo_badge", 1056.0, [0.18, 0.14, 0.76, 0.72],
              "severed cryo cables beside battered work crates and stained Tarot card in desert light",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "Cables de alimentación cortados a propósito junto a otra carta de La Luna.",
                            "Cut cryo umbilicals splayed beside another stained Moon Tarot card.",
                            max_w=0.88)]),
            p("a2_mateo_truth", 1068.0, [0.18, 0.25, 0.76, 0.74],
              "blood-dusted identification tag of dock technician Mateo lying next to plastic chair",
              preset="blackwall_red", src="V2",
              balloons=[cap([0.05, 0.66],
                            "Placa rota de Mateo (M-09): saboteó el transporte para dar a Lucía ocasión de huir. Solís lo ejecutó aquí.",
                            "Mateo's (M-09) shattered dock badge: he cut pod power so Lucía could run—Solís executed him here.",
                            max_w=0.88)]),
            p("a2_relay_box", 1080.0, [0.18, 0.25, 0.76, 0.74],
              "glowing red relay transmitter box emitting directional handshake beside UV spotlight",
              preset="scope_precision", src="V2",
              balloons=[
                  sfx([0.52, 0.16], "¡BEEP-PING!", "BEEP-PING!", font_px=20, rot=-5),
                  cap([0.06, 0.08], "Caja repetidora aún caliente.", "Relay still holds last handshake.", max_w=0.80),
              ]),
            p("a2_relay_coords", 1092.0, [0.18, 0.25, 0.76, 0.74],
              "microwave transceiver pointing northeast across shadowy Badlands plateau",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.66],
                            "1 km al noreste: bajo la vieja planta geotérmica cerrada.",
                            "1 km northeast: beneath Biotechnica's closed geothermal plant.",
                            max_w=0.88)]),
            p("a2_misty_grief", 1032.0, [0.22, 0.10, 0.74, 0.74],
              "menacing crimson-eyed Pale Chorus sentinel standing in red desert flare smoke",
              preset="blackwall_red", src="V2",
              balloons=[sp("V", [0.05, 0.08],
                           "Mateo no murió en vano. Vamos a por Lucía al pozo geotérmico y cerraremos ese búnker para siempre.",
                           "Mateo didn't die in silence. Riding straight to the geothermal plant to pull Lucía out.",
                           max_w=0.88)]),
        ],
    })

    # P25: ACT II — GEOTHERMAL PLANT APPROACH (cinema_widescreen_3)
    pages.append({
        "id": "p25_a2_geothermal_ride",
        "layout": "cinema_widescreen_3",
        "page_num": 25,
        "running_head": {"es": "ACTO II // PLANTA GEOTÉRMICA", "en": "ACT II // GEOTHERMAL PLANT"},
        "panels": [
            p("a2_geo_night_ride", 1140.0, [0.16, 0.10, 0.76, 0.74],
              "midnight Badlands trail stretching beneath distant city orange skyglow",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.08],
                            "23:23 — Rumbo al noreste por terreno quebrado de ceniza y grava.",
                            "23:23 — Cutting northeast across dark scrub toward the geothermal sink.",
                            max_w=0.86)]),
            p("a2_geo_horizon", 1164.0, [0.16, 0.10, 0.76, 0.74],
              "corrugated industrial geothermal foundry looming darkly on desert horizon",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.68],
                            "La vieja central geotérmica se alza como una fundición dormida...",
                            "Biotechnica's decommissioned geothermal plant rises like a sleeping foundry...",
                            max_w=0.86)]),
            p("a2_geo_gate", 1188.0, [0.16, 0.18, 0.76, 0.74],
              "fortified cargo container yard guarded by nocturnal riflemen beneath violet UV tower",
              preset="action_high", src="V2",
              balloons=[cap([0.06, 0.68],
                            "...protegida fuera por otro emisor UV de 365 nm y escolta armada.",
                            "...ringed by another 365 nm UV tower and nocturnal riflemen.",
                            max_w=0.84)]),
        ],
    })

    # P26: ACT II — PERIMETER BATTLE & UV TOWER BREAK (action_diagonal_4)
    pages.append({
        "id": "p26_a2_geo_battle",
        "layout": "action_diagonal_4",
        "page_num": 26,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // ASALTO AL PERÍMETRO", "en": "ACT II // PERIMETER BREACH"},
        "panels": [
            p("a2_geo_burn", 1200.0, [0.16, 0.12, 0.76, 0.74],
              "cyberpunk sentinel engulfed in violet-orange thermal sparks beside container barrier",
              preset="action_high", src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25], [0.20, 0.08, 0.34, 0.34]],
              balloons=[
                  sfx([0.10, 0.14], "¡ZZZT-FUEGO!", "ZZZT-BURN!", font_px=22, rot=-7),
                  cap([0.05, 0.68], "Cae la regeneración bajo la descarga UV.", "365 nm burn breaks their dermal regen.", max_w=0.84),
              ]),
            p("a2_geo_clash", 1212.0, [0.16, 0.12, 0.76, 0.74],
              "close shotgun combat exchange amid flying sparks beside stacked steel shipping crates",
              preset="action_high", src="V2",
              balloons=[sfx([0.52, 0.18], "¡KRAAAK!", "KRAAAK!", font_px=24, rot=7)]),
            p("a2_geo_detonate", 1224.0, [0.16, 0.12, 0.76, 0.74],
              "blinding golden explosive fireball illuminating entire industrial courtyard",
              preset="action_high", src="V2",
              balloons=[sfx([0.14, 0.16], "¡KABOOOOM!", "KABOOOOM!", font_px=26, rot=-6)]),
            p("a2_geo_aim", 1236.0, [0.16, 0.12, 0.76, 0.74],
              "tactical shotgun barrel smoking beneath dark floodlamps after perimeter clear",
              preset="action_high", src="V2",
              balloons=[cap([0.05, 0.70],
                            "Patio exterior asegurado.",
                            "Outer courtyard swept clean.",
                            max_w=0.80)]),
        ],
    })

    # P27: ACT II — SECURING THE BUNKER HATCH (asymmetric_4_hero_right)
    pages.append({
        "id": "p27_a2_hatch_approach",
        "layout": "asymmetric_4_hero_right",
        "page_num": 27,
        "running_head": {"es": "ACTO II // ACCESO AL BÚNKER", "en": "ACT II // BUNKER ACCESS HATCH"},
        "panels": [
            p("a2_hatch_clear1", 1248.0, [0.16, 0.24, 0.76, 0.74],
              "industrial geothermal container yard bathed in crisp blue floodlight beams",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "Últimos centinelas neutralizados entre los contenedores.",
                            "Final perimeter sentries cleared between cargo bays.",
                            max_w=0.86)]),
            p("a2_hatch_alley", 1260.0, [0.16, 0.12, 0.76, 0.74],
              "wet asphalt lane curving between steel cargo modules toward subterranean access",
              preset="night_ink", src="V2",
              raw_erase_boxes=[[0.41, 0.37, 0.63, 0.53]],
              balloons=[cap([0.05, 0.68],
                            "Escotilla acorazada al fondo del patio.",
                            "Heavy stairwell hatch at yard's far edge.",
                            max_w=0.84)]),
            p("a2_hatch_sight", 1272.0, [0.16, 0.12, 0.76, 0.74],
              "protagonist aiming down dimly lit compound corridor toward lone survivor silhouette",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Alguien espera junto al acceso...",
                            "Someone standing right beside the hatch...",
                            max_w=0.84)]),
            p("a2_hatch_reveal", 1284.0, [0.18, 0.10, 0.74, 0.74],
              "defiant young woman with mohawk and red armbands leaning beside bunker gate",
              preset="dialogue_clean", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("LUCÍA", [0.06, 0.08],
                           "¡¿V?! ¡Sabía que Misty leería las dos muescas de La Luna!",
                           "V?! I knew Misty would read the two notches carved into The Moon!",
                           tail=[0.48, 0.44], max_w=0.86)]),
        ],
    })

    # P28: ACT II — REUNION WITH LUCÍA REYES (dialogue_5_top_wide)
    pages.append({
        "id": "p28_a2_lucia_reunion",
        "layout": "dialogue_5_top_wide",
        "page_num": 28,
        "running_head": {"es": "ACTO II // ENCUENTRO CON LUCÍA (L-14)", "en": "ACT II // FINDING LUCÍA (L-14)"},
        "panels": [
            p("a2_lucia_alive", 1296.0, [0.20, 0.10, 0.74, 0.72],
              "exhausted relieved young woman wearing studded collar and vest outside subterranean facility",
              preset="dialogue_clean", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("V", [0.05, 0.08],
                           "Misty puso medio Watson patas arriba para encontrarte. Estás a salvo arriba; dime qué hay ahí abajo.",
                           "Misty tore half of Watson apart finding you. You're clear up here—tell me what waits down that stairwell.",
                           max_w=0.88)]),
            p("a2_lucia_mateo", 1308.0, [0.24, 0.12, 0.70, 0.70],
              "close portrait of Lucia Reyes remembering Mateo's sacrifice in desert rain",
              preset="dialogue_clean", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("LUCÍA", [0.06, 0.08],
                           "Mateo descubrió la trampa química y cortó la energía de mi cápsula para que huyera.",
                           "Mateo realized the serum was chemical chains—he severed my cryo power lines so I could bolt.",
                           tail=[0.48, 0.42], max_w=0.86)]),
            p("a2_lucia_98pct", 1332.0, [0.24, 0.12, 0.70, 0.70],
              "urgent expression of survivor warning about sublevel bioreactor synthesis",
              preset="dialogue_clean", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("LUCÍA", [0.05, 0.62],
                           "El biorreactor inferior lleva el NOX-9B sin porfirinas al 98 %. Ya ordenaron borrar Esoterica.",
                           "Solís's lower bioreactor hit 98% synthesis on porphyrin-free NOX-9B—and she ordered Esoterica erased.",
                           tail=[0.48, 0.40], max_w=0.88)]),
            p("a2_lucia_cover", 1344.0, [0.22, 0.12, 0.72, 0.70],
              "protective stance directing Lucia behind reinforced concrete barrier outside bunker",
              preset="dialogue_clean", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("V", [0.06, 0.08],
                           "Quédate cubierta detrás de la barrera exterior. Bajo a cerrar ese laboratorio.",
                           "Stay low behind the perimeter barrier. I'm heading down to shut her core.",
                           max_w=0.86)]),
            p("a2_lucia_descent", 1356.0, [0.20, 0.12, 0.72, 0.72],
              "young survivor watching gravely as hero drops into subterranean geothermal bunker",
              preset="night_ink", anchor=[0.48, 0.30], src="V2",
              balloons=[sp("LUCÍA", [0.06, 0.64],
                           "Cuidado abajo: dos subniveles llenos de luz negra y escoltas de Solís.",
                           "Watch yourself down there—two sublevels packed with UV guards and Solís's honor blades.",
                           tail=[0.48, 0.42], max_w=0.86)]),
        ],
    })

    # P29: ACT II — SUBLEVEL -1: THE DIALYSIS WING (asymmetric_4_hero_left)
    pages.append({
        "id": "p29_a2_sub1_dialysis",
        "layout": "asymmetric_4_hero_left",
        "page_num": 29,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // SUBNIVEL -1: ALA DE DIÁLISIS", "en": "ACT II // SUBLEVEL -1: DIALYSIS WING"},
        "panels": [
            p("a2_sub1_lock", 1380.0, [0.16, 0.25, 0.76, 0.74],
              "crimson-violet underground clinical hall glowing with medical consoles and laser seals",
              preset="blackwall_red", src="V2",
              balloons=[cap([0.05, 0.08],
                            "SUBNIVEL -1 (ALA DE DIÁLISIS) — Olor a hierro, lejía e incienso rancio.",
                            "SUBLEVEL -1 (DIALYSIS WING) — Iron, bleach, and stale incense underground.",
                            max_w=0.86)]),
            p("a2_sub1_seal", 1390.0, [0.16, 0.24, 0.76, 0.74],
              "armored security doorway opening into deep pink-crimson underground laboratory chamber",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.68],
                            "1/4 — Relé de sellado criogénico purgado.",
                            "1/4 — Cryogenic access seal relay bypassed.",
                            max_w=0.86)]),
            p("a2_sub1_hall_glow", 1400.0, [0.16, 0.14, 0.76, 0.74],
              "vivid magenta and crimson illuminated subterranean medical wing under tension",
              preset="action_high", src="V2",
              balloons=[cap([0.05, 0.68],
                            "2/4 — A la carga por el emisor UV del pasillo.",
                            "2/4 — Sprinting across tile for the hall's 365 nm UV rig.",
                            max_w=0.86)]),
            p("a2_sub1_uv_console", 1410.0, [0.16, 0.12, 0.76, 0.74],
              "violet ultraviolet surgical spotlight flaring over clinical dialysis consoles",
              preset="action_high", src="V2",
              balloons=[sfx([0.14, 0.16], "¡UV FLASH!", "UV FLASH!", font_px=22, rot=-6)]),
        ],
    })

    # P30: ACT II — CLOSE QUARTERS IN THE DIALYSIS HALL (action_diagonal_4)
    pages.append({
        "id": "p30_a2_sub1_battle",
        "layout": "action_diagonal_4",
        "page_num": 30,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // COMBATE EN DIÁLISIS", "en": "ACT II // DIALYSIS SKIRMISH"},
        "panels": [
            p("a2_sub1_breach", 1420.0, [0.16, 0.12, 0.76, 0.74],
              "advancing through doorway with weapon raised into smoke-filled red dialysis hall",
              preset="action_high", src="V2",
              balloons=[cap([0.05, 0.08],
                            "3/4 — Cazando a los acosadores bajo el resplandor violeta.",
                            "3/4 — Sweeping Pale Chorus stalkers in blinding violet haze.",
                            max_w=0.86)]),
            p("a2_sub1_guard", 1430.0, [0.16, 0.12, 0.76, 0.74],
              "armored nocturnal cult enforcer rushing across dark red medical station",
              preset="action_high", src="V2",
              balloons=[sfx([0.52, 0.18], "¡TAK-TAK!", "TAK-TAK!", font_px=24, rot=6)]),
            p("a2_sub1_sparks", 1440.0, [0.16, 0.12, 0.76, 0.74],
              "explosive golden muzzle fire ripping through shadowy clinical hall",
              preset="action_high", src="V2",
              balloons=[sfx([0.14, 0.18], "¡KRAKOOM!", "KRAKOOM!", font_px=24, rot=-8)]),
            p("a2_sub1_stair_open", 1450.0, [0.16, 0.24, 0.76, 0.74],
              "crimson graffitied clinic counter cleared beside stairwell hatch to Sublevel -2",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.70],
                            "4/4 — Escotilla abierta hacia Subnivel -2: El Santuario Carmesí.",
                            "4/4 — Hatch unlocked down to Sublevel -2: The Crimson Sanctum.",
                            max_w=0.86)]),
        ],
    })

    # P31: ACT II — SUBLEVEL -2: CORRIDOR UV BLAST (cinema_widescreen_3)
    pages.append({
        "id": "p31_a2_sub2_sanctum",
        "layout": "cinema_widescreen_3",
        "page_num": 31,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // SUBNIVEL -2: SANTUARIO CARMESÍ", "en": "ACT II // SUBLEVEL -2: CRIMSON SANCTUM"},
        "panels": [
            p("a2_sub2_corridor", 1470.0, [0.16, 0.24, 0.76, 0.74],
              "cyan-lit underground utility stairwell vibrating with sub-audible resonant choir hum",
              preset="scope_precision", src="V2",
              balloons=[cap([0.05, 0.08],
                            "SUBNIVEL -2 — Un zumbido grave hace vibrar las placas Kiroshi bajo el suelo.",
                            "SUBLEVEL -2 — A sub-audible carrier hum vibrates behind V's temple plates.",
                            max_w=0.88)]),
            p("a2_sub2_uv_arc", 1490.0, [0.16, 0.24, 0.76, 0.74],
              "violent electric 365 nm UV discharge flooding subterranean plastic strip corridor",
              preset="action_high", src="V2",
              balloons=[
                  sfx([0.52, 0.16], "¡ZZZT-365NM!", "ZZZT-365NM!", font_px=22, rot=5),
                  cap([0.05, 0.66], "Sobrecarga UV en el corredor: vanguardia cegada sin regeneración.", "Corridor UV discharge strips vanguard chrome of regen.", max_w=0.86),
              ]),
            p("a2_sub2_curtains", 1510.0, [0.16, 0.12, 0.76, 0.74],
              "violet-and-amber mist drifting past industrial strip curtains toward Studio NOX-9B core",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.68],
                            "Al otro lado de las cortinas de plástico espera la terraza del reactor: Estudio NOX-9B.",
                            "Past those plastic strip curtains lies the bioreactor terrace: Studio NOX-9B.",
                            max_w=0.88)]),
        ],
    })

    # P32: ACT II SPLASH — ENTERING STUDIO NOX-9B / THE CANTOR (splash_full)
    pages.append({
        "id": "p32_a2_cantor_splash",
        "layout": "splash_full",
        "page_num": 32,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // ESTUDIO NOX-9B", "en": "ACT II // STUDIO NOX-9B"},
        "panels": [
            p("a2_solis_splash", 1590.0, [0.36, 0.06, 0.68, 0.76],
              "dramatic cyberpunk villainess in black-and-crimson tailored suit standing among silent white mannequins inside neon laboratory",
              preset="cover_heroic", anchor=[0.50, 0.28], src="V2",
              balloons=[
                  cap([0.06, 0.08],
                      "ESTUDIO NOX-9B — DRA. HELENA SOLÍS («LA CANTORA»).",
                      "STUDIO NOX-9B — DR. HELENA SOLÍS ('THE CANTOR').", max_w=0.72, font_px=13),
                  cap([0.06, 0.80],
                      "Entre maniquíes mudos, servidores rojos y camillas de ensayo aguarda la arquitecta del Coro Pálido.",
                      "Flanked by silent white mannequins and glowing crimson consoles stands The Pale Chorus's architect.",
                      max_w=0.88, font_px=13),
              ]),
        ],
    })

    # P33: ACT II — CONFRONTING HELENA SOLÍS (dialogue_5_mid_wide)
    pages.append({
        "id": "p33_a2_solis_debate",
        "layout": "dialogue_5_mid_wide",
        "page_num": 33,
        "running_head": {"es": "ACTO II // LA CANTORA Y EL SEGUNDO SUERO", "en": "ACT II // THE CANTOR & SECOND SERUM"},
        "panels": [
            p("a2_solis_greet", 1550.0, [0.22, 0.12, 0.70, 0.70],
              "composed antagonist leader in crimson lapels facing intruder calmly inside studio lab",
              preset="dialogue_clean", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("SOLÍS", [0.06, 0.08],
                           "Así que eres el sabueso de Misty Olszewski. Esperaba limpieza de BioTechnica o pánico de Valdés, no sentimentalismos.",
                           "So you're Misty's hound. Expected Biotechnica clean-up or Valdés panicking—not someone chasing sentimental rescues.",
                           tail=[0.44, 0.42], max_w=0.86)]),
            p("a2_solis_mateo", 1580.0, [0.22, 0.12, 0.68, 0.70],
              "hero challenging poised corporate cult director across glowing medical mats",
              preset="dialogue_clean", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("V", [0.05, 0.64],
                           "Valdés creó NOX-9 para curar pulmones. Tú lo convertiste en secta y ejecutaste a Mateo al marcharse.",
                           "Valdés built NOX-9 to heal lungs. You twisted it into a cult and executed Mateo when he tried to walk.",
                           max_w=0.88)]),
            p("a2_solis_defense", 1590.0, [0.28, 0.08, 0.72, 0.72],
              "wide fluorescent sanctuary terrace framing Helena Solis defending her cult amidst white mannequins",
              preset="dialogue_clean", anchor=[0.54, 0.28], src="V2",
              balloons=[sp("SOLÍS", [0.05, 0.08],
                           "BioTechnica dejó asfixiarse a los obreros de Watson sin cromo. Yo les di regeneración y pertenencia; Mateo rompió el juramento.",
                           "Biotechnica left Watson workers choking because they lacked chrome. I gave them belonging and regeneration; Mateo broke oath.",
                           tail=[0.46, 0.42], max_w=0.88)]),
            p("a2_solis_choice", 1600.0, [0.24, 0.12, 0.68, 0.70],
              "tense standoff over NOX-9B purifier core terminal inside crimson chamber",
              preset="dialogue_clean", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("V", [0.06, 0.08],
                           "Se acabó comerciar con venas ajenas. Me llevo NOX-9B vivo para Valdés y saco a Lucía.",
                           "Done trading in other people's veins. I'm taking purified NOX-9B alive to Valdés and walking Lucía out.",
                           max_w=0.86)]),
            p("a2_solis_order", 1610.0, [0.24, 0.12, 0.68, 0.70],
              "furious armored leader raising gloved hand ordering honor guards to seal chamber",
              preset="action_high", anchor=[0.46, 0.28], src="V2",
              balloons=[sp("SOLÍS", [0.06, 0.64],
                           "¡Entonces arde bajo el Coro Pálido! ¡Sellen la terraza y manténganlo lejos del núcleo!",
                           "Then burn beneath the Pale Chorus! Lock the reactor terrace and keep them off that core!",
                           tail=[0.46, 0.42], max_w=0.86)]),
        ],
    })

    # P34: ACT II CLIMAX — STUDIO NOX-9B SHOWDOWN (action_diagonal_4)
    pages.append({
        "id": "p34_a2_nox9b_showdown",
        "layout": "action_diagonal_4",
        "page_num": 34,
        "dark_paper": True,
        "running_head": {"es": "ACTO II // DUELO POR EL NÚCLEO NOX-9B", "en": "ACT II // STUDIO NOX-9B SHOWDOWN"},
        "panels": [
            p("a2_boss_rush", 1620.0, [0.16, 0.12, 0.76, 0.74],
              "honor blades and reinforcement stalkers lunging across red chamber floor",
              preset="action_high", src="V2",
              balloons=[sfx([0.12, 0.16], "¡BRECHA!", "BREACH!", font_px=24, rot=-7)]),
            p("a2_boss_fire", 1640.0, [0.16, 0.12, 0.76, 0.74],
              "furious automatic gunfire sweeping laboratory consoles under flickering crimson glass",
              preset="action_high", src="V2",
              balloons=[sp("SOLÍS", [0.06, 0.08],
                           "¡Fase Dos en la puerta! ¡No dejaré que nos devuelvan a las sombras!",
                           "Phase Two at the doorway! Nobody drags us back into Watson's gutter!",
                           max_w=0.86)]),
            p("a2_boss_uv_tripod", 1650.0, [0.16, 0.12, 0.76, 0.74],
              "smashed tripod ultraviolet floodlight igniting blinding phototoxic arc behind console",
              preset="action_high", src="V2",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.25]],
              balloons=[
                  sfx([0.50, 0.14], "¡ZZZT-ARCO!", "ZZZT-ARC!", font_px=24, rot=6),
                  cap([0.05, 0.68], "Trípode UV destrozado: el arco violeta fríe el visor de La Cantora.", "Tripod UV overloaded—phototoxic glare shorts The Cantor's visor.", max_w=0.88),
              ]),
            p("a2_boss_overload", 1670.0, [0.16, 0.12, 0.76, 0.74],
              "violet flash exploding across Studio NOX-9B as Solis's barrier collapses",
              preset="action_high", src="V2",
              raw_erase_boxes=[[0.31, 0.13, 0.69, 0.25]],
              balloons=[sfx([0.16, 0.18], "¡KRAKOOM!", "KRAKOOM!", font_px=26, rot=-6)]),
        ],
    })

    # P35: ACT II ENDING A — THE SECOND SERUM (grid_4_classic)
    pages.append({
        "id": "p35_a2_ending_a",
        "layout": "grid_4_classic",
        "page_num": 35,
        "running_head": {"es": "FINAL A // EL SEGUNDO SUERO", "en": "ENDING A // THE SECOND SERUM"},
        "panels": [
            p("a2_solis_down", 1680.0, [0.16, 0.12, 0.76, 0.74],
              "graffitied Studio NOX-9B wall smoke clearing after battle beside crimson reactor core",
              preset="night_ink", src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25]],
              balloons=[cap([0.05, 0.08],
                            "Helena Solís cae junto al terminal del reactor.",
                            "The Cantor collapses beside the NOX-9B core terminal.",
                            max_w=0.86)]),
            p("a2_final_sweeps", 1690.0, [0.16, 0.12, 0.76, 0.74],
              "scarlet laboratory corridor silenced beneath pulsing security strips",
              preset="night_ink", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Sin refuerzos. La cámara central queda abierta.",
                            "Escort neutralised. Reactor core unlocked.",
                            max_w=0.84)]),
            p("a2_core_extract", 1700.0, [0.16, 0.12, 0.76, 0.74],
              "protagonist moving across crimson floor toward gleaming NOX-9B bioreactor core",
              preset="scope_precision", src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25]],
              balloons=[cap([0.05, 0.08],
                            "ELECCIÓN FINAL A — EL SEGUNDO SUERO: Fórmula NOX-9B depurada extraída intacta para Valdés y Vik.",
                            "FINAL CHOICE A — THE SECOND SERUM: Purified NOX-9B extracted intact for Dr. Valdés & Viktor.",
                            max_w=0.88)]),
            p("a2_sub_exit", 1710.0, [0.16, 0.12, 0.76, 0.74],
              "recovered cryogenic formula cartridge carried past fallen mannequins toward bunker stairwell",
              preset="night_ink", src="V2",
              raw_erase_boxes=[[0.31, 0.12, 0.69, 0.25]],
              balloons=[cap([0.05, 0.68],
                            "Lucía podrá volver a caminar bajo el sol.",
                            "Lucía gets her shot at walking under sunlight again.",
                            max_w=0.84)]),
        ],
    })

    # P36: EXTRACTION & RETURN TO WATSON DAWN (rapid_6_grid)
    pages.append({
        "id": "p36_a2_extraction_home",
        "layout": "rapid_6_grid",
        "page_num": 36,
        "running_head": {"es": "RETORNO // HACIA LITTLE CHINA", "en": "EXTRACTION // BACK TO LITTLE CHINA"},
        "panels": [
            p("a2_lucia_safe", 1730.0, [0.22, 0.12, 0.72, 0.72],
              "Lucia Reyes exhaling safely outside desert geothermal bunker in cool night air",
              preset="dialogue_clean", anchor=[0.48, 0.28], src="V2",
              balloons=[sp("V", [0.06, 0.08],
                           "Se acabó, Lucía. Tengo la fórmula NOX-9B intacta. Volvemos a Little China.",
                           "It's over, Lucía. Got purified NOX-9B intact—we're taking you home to Watson.",
                           max_w=0.86)]),
            p("a2_badlands_leave", 1750.0, [0.16, 0.10, 0.76, 0.74],
              "dark industrial geothermal outpost fading behind desert perimeter fence",
              preset="flight_vista", src="V2",
              balloons=[cap([0.05, 0.68],
                            "El culto del búnker queda enterrado en ceniza.",
                            "The desert sanctuary burns out behind them.",
                            max_w=0.84)]),
            p("a2_highway_dawn", 1760.0, [0.16, 0.10, 0.76, 0.74],
              "desert highway lights gleaming ahead toward Night City skyline before dawn",
              preset="flight_vista", src="V2",
              balloons=[cap([0.06, 0.08],
                            "De regreso a Watson bajo la lluvia tibia.",
                            "Riding back into Watson beneath clean rain.",
                            max_w=0.84)]),
            p("a2_little_china_rain", 1810.0, [0.16, 0.10, 0.76, 0.74],
              "quiet misty street corner outside Esoterica neon sign under pale dawn glow",
              preset="flight_vista", src="V2",
              balloons=[cap([0.06, 0.68],
                            "Ya no esperan furgones negros sin matrícula.",
                            "No black vans wait outside Esoterica anymore.",
                            max_w=0.84)]),
            p("a2_rooftop_altar_final", 1820.0, [0.22, 0.14, 0.74, 0.72],
              "candlelit Tarot table glowing softly between two pillar candles above Watson rooftops",
              preset="night_ink", src="V2",
              balloons=[cap([0.05, 0.08],
                            "La Luna sigue sobre el paño, pero ya no es un grito de auxilio.",
                            "The Moon still rests between candles—no longer an SOS.",
                            max_w=0.86)]),
            p("a2_duo_greeting", 1845.0, [0.22, 0.08, 0.70, 0.74],
              "Lucia Reyes and Misty Olszewski smiling side by side behind Esoterica Tarot table",
              preset="dialogue_clean", anchor=[0.48, 0.28], src="V2",
              balloons=[sp("LUCÍA", [0.05, 0.64],
                           "No sé cómo darte las gracias, V... oír la lluvia sin temer el alba parecía imposible.",
                           "Don't know how to thank you, V—hearing rain without dreading dawn felt impossible until today.",
                           tail=[0.32, 0.42], max_w=0.88)]),
        ],
    })

    # P37: EPILOGUE SPLASH — MISTY & LUCÍA REUNITED + CRIMSON DAWN (splash_full)
    pages.append({
        "id": "p37_epilogue_splash",
        "layout": "splash_full",
        "page_num": 37,
        "dark_paper": True,
        "running_head": {"es": "EPÍLOGO // ALBA CARMESÍ", "en": "EPILOGUE // CRIMSON DAWN"},
        "panels": [
            p("epi_reunion_splash", 1865.0, [0.44, 0.08, 0.74, 0.76],
              "iconic cyberpunk graphic novel finale showing Misty Olszewski smiling warmly beside candlelit Tarot altar beneath golden mural",
              preset="cover_heroic", anchor=[0.52, 0.32], src="V2",
              balloons=[
                  sp("MISTY", [0.06, 0.08],
                     "Vik y Valdés ya revisan tu fórmula NOX-9B. Toma «Alba Carmesí» y 4.000 €$: mañana abrimos la verja y Mateo no murió en vano.",
                     "Vik & Valdés are already reviewing NOX-9B. Take 'Crimson Dawn' & 4,000 €—tomorrow Esoterica opens again, and Mateo won't be forgotten.",
                     tail=[0.52, 0.44], max_w=0.82, font_px=12),
                  cap([0.06, 0.80],
                      "EPÍLOGO — En Night City casi nadie pregunta por qué desaparece la gente entre turnos. Esta noche, un escaparate de Little China cumplió su promesa.",
                      "EPILOGUE — In Night City most people vanish between shifts and nobody asks why. Tonight, one storefront in Little China kept its promise.",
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
                "es": "NINGÚN CORO CALLARÁ ESTA NOCHE",
                "en": "THE MOON IS NO LONGER AN SOS",
            },
            "blurb": {
                "es": "Año 2077. Seis cirios húmedos y una carta del Tarot manchada con porfirinas reactivas en el callejón de Esoterica desatan una cacería nocturna desde los campos petrolíferos de Northside hasta el búnker geotérmico de las Badlands.\n\nVelo Carmesí retrata el rescate de Lucía Reyes, la caída de La Cantora en Estudio NOX-9B y las armas icónicas «Colmillo Pálido», «Velo Silencioso» y «Alba Carmesí».",
                "en": "Year 2077. Six wet votive candles and a porphyrin-stained Tarot card outside Esoterica spark a nocturnal manhunt from Northside's oilfields and Kabuki Canal to a sealed Badlands geothermal bunker.\n\nCrimson Veil chronicles Lucía Reyes's rescue, The Cantor's stand in Studio NOX-9B, and the three iconic weapons Pale Fang, Silent Veil, and Crimson Dawn.",
            },
            "credits": {
                "es": "NÚMERO #03 DE LA COLECCIÓN «ARCHIVOS DE NIGHT CITY» • MOD «VELO CARMESÍ» v0.9.1 (CYBERPUNK 2077 BASE GAME 2.x)\nArte cómic Nivel B: SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA (local RTX 5070 Ti)\nMaquetación bilingüe ES/EN y vectorización: Comic Engine • Open Modding Policy",
                "en": "ISSUE #03 IN THE 'NIGHT CITY ARCHIVES' COLLECTION • 'CRIMSON VEIL' MOD v0.9.1 (CYBERPUNK 2077 BASE GAME 2.x)\nLevel B comic ink art: SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA (local RTX 5070 Ti)\nBilingual ES/EN lettering & layout: Comic Engine • Open Modding Policy",
            },
        },
        "panels": [
            p("back_watson_night", 1880.0, [0.16, 0.08, 0.78, 0.76],
              "dark moody neon Watson night stairs glowing teal and crimson rain after clean storm",
              preset="night_ink", src="V2"),
        ],
    })

    return pages


def main() -> None:
    pages = build_pages()
    _resolve_panel_erase_boxes(pages)
    sb = {
        "title_es": "Velo Carmesí — Sangre Bajo el Neón (#03)",
        "title_en": "Crimson Veil — Blood Beneath the Neon (#03)",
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
