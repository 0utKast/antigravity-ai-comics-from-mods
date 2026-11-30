# -*- coding: utf-8 -*-
"""
Constructor maestro Camtasia 10.0 (3840x2160 @ 60 fps) — Curso:
De Mod de Videojuego a Novela Grafica 4K con IA Local (Antigravity + Gemini 4 Neon High).

REGLA DE ORO DE PRODUCCION (DC-EP-002):
  Este script se ejecuta UNA SOLA VEZ con `--force-reset-from-scratch` tras validar
  las hojas de prueba con `--dry-run-proofs`. Una vez entregado `.tscproj`, queda
  bloqueado contra sobreescrituras para preservar las ediciones manuales en Track 1/3/4.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import pathlib
import subprocess
import sys
from datetime import datetime
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EDIT_RATE = 705600000
FPS = 60
TICKS_PER_FRAME = EDIT_RATE // FPS  # 11760000
W, H = 3840, 2160

TRANS_WIPE_TICKS = int(round(0.50 * FPS)) * TICKS_PER_FRAME  # 352800000
DRAW_FADE_TICKS = int(round(0.80 * FPS)) * TICKS_PER_FRAME   # 564480000
FADE_OUT_TICKS = int(round(1.40 * FPS)) * TICKS_PER_FRAME    # 987840000

INTRO_S = 10.05  # Intro musical limpia (603 frames exactos)
TAIL_S = 1.50    # Cola musical de salida tras finalizar locucion

COURSE_DIR = pathlib.Path(__file__).resolve().parent
CAM_DIR = pathlib.Path(r"C:\Videotutoriales\DesarrolloCursos\003ComicsIANivelB\003ComicsIANivelB.tscproj")
OUT_TSCPROJ = CAM_DIR / "003ComicsIANivelB.tscproj"
TEMPLATE_TSCPROJ = pathlib.Path(
    r"C:\proyectos_python\Mods_Fallout\cronicas_refugio_13\KIT_CAMTASIA_TRAILER_V2_ES\CronicasRefugio13_v2_Trailer_ES.tscproj"
)
SVG_PATH = pathlib.Path(r"C:\Program Files\TechSmith\Camtasia\Media\Studio\Callouts\anim_drawnperfectrectangle.svg")

SCRATCH_DIR = pathlib.Path(
    r"C:\Users\educa\.gemini\antigravity\brain\76afb989-961c-4dbc-99f2-445a2173e84a\scratch\comics_video"
)
COLORS_JSON = COURSE_DIR / "curated_slide_colors.json"
SCRIBE_WORDS_JSON = COURSE_DIR / "es_comics_ia_scribe_words.json"

OUT_WORD_AUDIT = SCRATCH_DIR / "es_comics_ia_callout_word_audit.txt"
OUT_PROOF_SLIDES_1 = SCRATCH_DIR / "callout_comics_proof_1.jpg"
OUT_PROOF_SLIDES_2 = SCRATCH_DIR / "callout_comics_proof_2.jpg"

AUDIO_VO = "locucion_comics_ia_desde_mods_4k_jesus_conde_completa.mp3"
AUDIO_BG = "Nuclear Baby.mp3"


def s2t(seconds: float) -> int:
    return int(round(seconds * FPS)) * TICKS_PER_FRAME


def t2s(ticks: int) -> float:
    return ticks / float(EDIT_RATE)


def probe_media(path: pathlib.Path) -> dict[str, Any]:
    cmd = ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)]
    data = json.loads(subprocess.check_output(cmd, text=True))
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    dur = float(data["format"]["duration"]) if "duration" in data["format"] else 0.0
    return {"video": v, "audio": a, "duration": dur}


def pick_contrasting_slide_color(
    img_cache: dict[str, np.ndarray],
    slide_colors: dict[str, Any],
    slide_name: str,
    rect_4k: list[int],
    rank: int = 0,
) -> tuple[float, float, float]:
    """
    Selecciona un color de acento autentico de `slide_name` comprobando contraste local
    en el anillo perimetral de `rect_4k` (evitando tonos mimetizados o neones desconectados).
    """
    cands = [c["rgb01"] for c in slide_colors.get(slide_name, {}).get("colors", [])]
    if not cands:
        return (0.290196, 0.560784, 0.658824)

    if slide_name not in img_cache:
        with Image.open(CAM_DIR / slide_name) as im:
            img_cache[slide_name] = np.asarray(im.convert("RGB"), dtype=np.float32)

    arr = img_cache[slide_name]
    x1, y1, x2, y2 = [max(0, min(lim, v)) for v, lim in zip(rect_4k, (W - 1, H - 1, W - 1, H - 1))]
    pad = 14
    ox1, oy1 = max(0, x1 - pad), max(0, y1 - pad)
    ox2, oy2 = min(W, x2 + pad), min(H, y2 + pad)

    samples = []
    if oy1 < y1:
        samples.append(arr[oy1:y1, ox1:ox2].reshape(-1, 3))
    if y2 < oy2:
        samples.append(arr[y2:oy2, ox1:ox2].reshape(-1, 3))
    if ox1 < x1:
        samples.append(arr[oy1:oy2, ox1:x1].reshape(-1, 3))
    if x2 < ox2:
        samples.append(arr[oy1:oy2, x2:ox2].reshape(-1, 3))

    ring_rgb = np.median(np.vstack(samples), axis=0) if samples else np.array([128.0, 128.0, 128.0])

    scored: list[tuple[int, float, tuple[float, float, float]]] = []
    for idx, rgb01 in enumerate(cands):
        rgb255 = np.array([c * 255.0 for c in rgb01], dtype=np.float32)
        dist = float(np.linalg.norm(rgb255 - ring_rgb))
        sat = (max(rgb01) - min(rgb01)) / max(max(rgb01), 1e-4)
        pref_bonus = 1 if idx == (rank % len(cands)) else 0
        ok_dist = 1 if dist >= 48.0 else 0
        scored.append((ok_dist * 10 + pref_bonus, dist + sat * 25.0, (float(rgb01[0]), float(rgb01[1]), float(rgb01[2]))))

    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    chosen = list(scored[0][2])
    m = max(chosen)
    if m > 0.90:
        fac = 0.88 / m
        chosen = [round(v * fac, 6) for v in chosen]
    return float(chosen[0]), float(chosen[1]), float(chosen[2])


class IdGen:
    def __init__(self, start: int = 1) -> None:
        self.val = start

    def next(self) -> int:
        v = self.val
        self.val += 1
        return v


def build_source_bin(ids: IdGen, media_files: list[str]) -> tuple[list[dict], dict[str, dict]]:
    sb: list[dict] = []
    meta_map: dict[str, dict] = {}
    for fname in media_files:
        fpath = CAM_DIR / fname
        assert fpath.exists(), f"Falta archivo en carpeta Camtasia: {fpath}"
        ext = fpath.suffix.lower()
        sid = ids.next()
        mtime = datetime.fromtimestamp(fpath.stat().st_mtime).strftime("%Y%m%dT%H%M%S")

        if ext == ".png":
            with Image.open(fpath) as im:
                assert im.size == (W, H), f"Dimension invalida en {fname}: {im.size}"
            sb.append(
                {
                    "id": sid,
                    "src": fname,
                    "rect": [0, 0, W, H],
                    "lastMod": mtime,
                    "loudnessNormalization": True,
                    "sourceTracks": [
                        {
                            "range": [0, 1],
                            "type": 1,
                            "editRate": 10000000,
                            "trackRect": [0, 0, W, H],
                            "sampleRate": 0,
                            "bitDepth": 32,
                            "numChannels": 0,
                            "integratedLUFS": 100.0,
                            "peakLevel": -1.0,
                            "tag": 0,
                            "metaData": f"{fname};",
                            "parameters": {},
                        }
                    ],
                    "metadata": {"timeAdded": datetime.now().strftime("%Y%m%dT%H%M%S.000000")},
                }
            )
            meta_map[fname] = {"id": sid, "type": "png", "duration": 0.0, "channels": 0}
        elif ext == ".mp3":
            info = probe_media(fpath)
            dur = info["duration"]
            a = info["audio"]
            sr, ch = int(a["sample_rate"]), int(a["channels"])
            rng_end = int(math.floor(dur * 10000000))
            sb.append(
                {
                    "id": sid,
                    "src": fname,
                    "rect": [0, 0, 0, 0],
                    "lastMod": mtime,
                    "loudnessNormalization": True,
                    "sourceTracks": [
                        {
                            "range": [0, rng_end],
                            "type": 2,
                            "editRate": 10000000,
                            "trackRect": [0, 0, 0, 0],
                            "sampleRate": sr,
                            "bitDepth": 0,
                            "numChannels": ch,
                            "integratedLUFS": -19.2,
                            "peakLevel": 0.87,
                            "tag": 0,
                            "metaData": f"{fname};",
                            "parameters": {},
                        }
                    ],
                    "metadata": {"timeAdded": datetime.now().strftime("%Y%m%dT%H%M%S.000000")},
                }
            )
            meta_map[fname] = {"id": sid, "type": "mp3", "duration": dur, "channels": ch}
        else:
            raise ValueError(f"Tipo de medio no soportado: {fname}")

    return sb, meta_map


def make_gradient_wipe(left_id: int | None = None, right_id: int | None = None, dur: int = TRANS_WIPE_TICKS) -> dict:
    tr: dict[str, Any] = {
        "name": "GradientWipe",
        "duration": dur,
        "attributes": {
            "Angle": 0.0,
            "Width": 0.2,
            "bypass": False,
            "reverse": False,
            "trivial": False,
            "useAudioPreRoll": True,
            "useVisualPreRoll": True,
        },
    }
    if left_id is not None:
        tr["leftMedia"] = left_id
    if right_id is not None:
        tr["rightMedia"] = right_id
    return tr


def make_rect_callout(
    ids: IdGen,
    svg_xml: str,
    label: str,
    start_s: float,
    end_s: float,
    rect_4k: list[int],
    rgb01: tuple[float, float, float],
    border_w: float = 12.0,
) -> dict:
    x1, y1, x2, y2 = rect_4k
    assert 0 <= x1 < x2 <= W and 0 <= y1 < y2 <= H, f"Rect fuera de 4K ({label}): {rect_4k}"
    st, en = s2t(start_s), s2t(end_s)
    dur = en - st
    assert dur >= 15 * TICKS_PER_FRAME, f"Callout demasiado corto ({label}): {dur/EDIT_RATE:.2f}s"
    tx = (x1 + x2) / 2.0 - 1920.0
    ty = 1080.0 - (y1 + y2) / 2.0
    sx = (x2 - x1) / 960.0
    sy = (y2 - y1) / 540.0
    r, g, b = rgb01
    assert max(r, g, b) <= 0.905, f"Color fuera de techo armonico ({label}): {rgb01}"

    return {
        "id": ids.next(),
        "_type": "Callout",
        "def": {
            "kind": "TypeWinSVG",
            "shape": "",
            "style": "",
            "DrawTime": 1.0,
            "borderColorBlue": round(b, 6),
            "borderColorGreen": round(g, 6),
            "borderColorRed": round(r, 6),
            "borderWidth": border_w,
            "corner-radius": 6.0,
            "enable-ligatures": 0.0,
            "flipOnXAxis": 0.0,
            "flipOnYAxis": 0.0,
            "height": 540.0,
            "width": 960.0,
            "filename": str(SVG_PATH),
            "name": "",
            "resize-behavior": "resizeCallout",
            "xmlContent": svg_xml,
        },
        "attributes": {"ident": label, "autoRotateText": True},
        "parameters": {
            "translation0": round(tx, 6),
            "translation1": round(ty, 6),
            "scale0": round(sx, 6),
            "scale1": round(sy, 6),
            "geometryCrop0": 0.0,
            "geometryCrop1": 0.0,
            "geometryCrop2": 0.0,
            "geometryCrop3": 0.0,
        },
        "leftEdgeMods": [
            {
                "group": "DrawPercentageFade",
                "duration": min(DRAW_FADE_TICKS, max(15 * TICKS_PER_FRAME, (dur // 3 // TICKS_PER_FRAME) * TICKS_PER_FRAME)),
                "parameters": [{"name": "DrawTime", "func": "FadeInFunc"}],
            }
        ],
        "effects": [],
        "start": st,
        "duration": dur,
        "mediaStart": 0,
        "mediaDuration": dur,
        "scalar": 1,
        "metadata": {
            "audiateLinkedSession": "",
            "clipSpeedAttribute": {"type": "bool", "value": False},
            "colorAttribute": {"type": "color", "value": [0, 0, 0, 0]},
            "default-anchor0": {"type": "double", "value": 0.0},
            "default-anchor1": {"type": "double", "value": 0.0},
            "default-anchor2": {"type": "double", "value": 0.0},
            "default-height": {"type": "double", "value": 540.0},
            "default-rotation0": {"type": "double", "value": 0.0},
            "default-rotation1": {"type": "double", "value": 0.0},
            "default-rotation2": {"type": "double", "value": 0.0},
            "default-scale0": {"type": "double", "value": 1.0},
            "default-scale1": {"type": "double", "value": 1.0},
            "default-scale2": {"type": "double", "value": 1.0},
            "default-shear0": {"type": "double", "value": 0.0},
            "default-shear1": {"type": "double", "value": 0.0},
            "default-shear2": {"type": "double", "value": 0.0},
            "default-stroke-color-blue": {"type": "double", "value": 0.0},
            "default-stroke-color-green": {"type": "double", "value": 0.0},
            "default-stroke-color-red": {"type": "double", "value": 1.0},
            "default-stroke-width": {"type": "double", "value": 5.0},
            "default-translation0": {"type": "double", "value": 0.0},
            "default-translation1": {"type": "double", "value": 0.0},
            "default-translation2": {"type": "double", "value": 0.0},
            "default-width": {"type": "double", "value": 960.0},
        },
        "animationTracks": {},
    }


def make_text_badge(ids: IdGen, text: str, start_s: float, end_s: float, rect_4k: list[int]) -> dict:
    x1, y1, x2, y2 = rect_4k
    st, en = s2t(start_s), s2t(end_s)
    dur = en - st
    tx = (x1 + x2) / 2.0 - 1920.0
    ty = 1080.0 - (y1 + y2) / 2.0
    bw = max(1180.0, float(x2 - x1))
    bh = max(190.0, float(y2 - y1))
    n_utf8 = len(text.encode("utf-8"))

    return {
        "id": ids.next(),
        "_type": "Callout",
        "def": {
            "kind": "remix",
            "shape": "text",
            "style": "basic",
            "corner-radius": 8.0,
            "enable-ligatures": 1.0,
            "height": bh,
            "line-spacing": 0.0,
            "text-stroke-alignment": 2.0,
            "text-stroke-color-alpha": 1.0,
            "text-stroke-color-blue": 0.12,
            "text-stroke-color-green": 0.09,
            "text-stroke-color-red": 0.06,
            "text-stroke-width": 6.0,
            "width": bw,
            "word-wrap": 1.0,
            "horizontal-alignment": "center",
            "resize-behavior": "resizeText",
            "text": text,
            "vertical-alignment": "center",
            "font": {
                "color-blue": 0.98,
                "color-green": 0.96,
                "color-red": 0.33,
                "size": 48.0,
                "tracking": 0.0,
                "name": "Montserrat",
                "weight": "Bold",
            },
            "textAttributes": {
                "type": "textAttributeList",
                "keyframes": [
                    {
                        "endTime": 0,
                        "time": 0,
                        "duration": 0,
                        "value": [
                            {"name": "fontSize", "rangeStart": 0, "rangeEnd": n_utf8, "value": 48.0, "valueType": "double"},
                            {"name": "fontName", "rangeStart": 0, "rangeEnd": n_utf8, "value": "Montserrat", "valueType": "string"},
                            {"name": "underline", "rangeStart": 0, "rangeEnd": n_utf8, "value": 0, "valueType": "int"},
                            {"name": "kerning", "rangeStart": 0, "rangeEnd": n_utf8, "value": 0.0, "valueType": "double"},
                            {"name": "strikethrough", "rangeStart": 0, "rangeEnd": n_utf8, "value": 0, "valueType": "int"},
                            {"name": "fgColor", "rangeStart": 0, "rangeEnd": n_utf8, "value": "(83,246,250,255)", "valueType": "color"},
                            {"name": "fontItalic", "rangeStart": 0, "rangeEnd": n_utf8, "value": 0, "valueType": "int"},
                            {"name": "fontWeight", "rangeStart": 0, "rangeEnd": n_utf8, "value": 700, "valueType": "int"},
                        ],
                    }
                ],
            },
        },
        "attributes": {"ident": text.replace("\r", " "), "autoRotateText": True},
        "parameters": {
            "translation0": round(tx, 6),
            "translation1": round(ty, 6),
            "geometryCrop0": 0.0,
            "geometryCrop1": 0.0,
            "geometryCrop2": 0.0,
            "geometryCrop3": 0.0,
        },
        "effects": [],
        "start": st,
        "duration": dur,
        "mediaStart": 0,
        "mediaDuration": dur,
        "scalar": 1,
        "metadata": {
            "audiateLinkedSession": "",
            "clipSpeedAttribute": {"type": "bool", "value": False},
            "colorAttribute": {"type": "color", "value": [0, 0, 0, 0]},
            "default-HAlign": "center",
            "default-LineSpace": {"type": "double", "value": 0.0},
            "default-VAlign": "center",
            "default-height": {"type": "double", "value": bh},
            "default-width": {"type": "double", "value": bw},
        },
        "animationTracks": {},
    }


def build_track2_slots(video_end_s: float) -> list[tuple[str, float, float]]:
    return [
        ("slide_01_portada_trilogia_comics.png",          0.00,   26.50),
        ("slide_02_orquestador_portada_nb.png",          26.50,   65.50),
        ("slide_03_arquitectura_dos_fases.png",          65.50,   94.80),
        ("slide_04_memoria_persistente_l0_l3.png",       94.80,  129.00),
        ("slide_05_redengine4_ecosistema_mod.png",      129.00,  161.20),
        ("slide_06_doble_pagina_icaro_real.png",        161.20,  175.80),
        ("slide_07_publicacion_nexus_api.png",          175.80,  192.00),
        ("slide_08_captura_maestra_4k_bandicam.png",    192.00,  221.00),
        ("slide_09_nivel_a_vs_nivel_b.png",             221.00,  246.50),
        ("slide_10_conversion_icaro_antes_despues.png", 246.50,  263.80),
        ("slide_11_alquimia_gpu_local.png",             263.80,  285.30),
        ("slide_12_punto_dulce_sdxl_controlnet.png",    285.30,  316.50),
        ("slide_13_conversion_velo_carmesi_real.png",   316.50,  330.00),
        ("slide_15_obstaculo_hud_juego.png",            330.00,  347.20),
        ("slide_14_extraccion_ffmpeg_sin_perdida.png",  347.20,  372.50),
        ("slide_16_proyeccion_afin_telea.png",          372.50,  418.00),
        ("slide_17_conversion_canal_muerto_hud.png",    418.00,  431.50),
        ("slide_18_doble_pagina_canal_muerto_simstim.png", 431.50, 444.50),
        ("slide_19_perfiles_curados_renderizado.png",   444.50,  464.50),
        ("slide_20_escala_25x_semitono_oreilly.png",    464.50,  491.50),
        ("slide_21_cache_incremental_vineta.png",       491.50,  510.50),
        ("slide_22_visualizador_code_spotlight.png",    510.50,  524.00),
        ("slide_23_mosaico_14_maquetaciones.png",       524.00,  563.50),
        ("slide_24_anatomia_3d_pagina_bilingue.png",    563.50,  593.50),
        ("slide_25_comparativa_bilingue_es_en.png",     593.50,  622.50),
        ("slide_26_auditoria_qa_real.png",              622.50,  655.50),
        ("slide_27_doble_pagina_velo_carmesi_splash.png", 655.50, 678.00),
        ("slide_28_telemetria_trilogia_resultados.png", 678.00,  728.50),
        ("slide_29_sistema_agnostico_universal.png",    728.50,  762.50),
        ("slide_30_cierre_coleccion_final.png",         762.50, video_end_s),
    ]


def build_callout_specs(
    slide_colors: dict[str, Any],
    img_cache: dict[str, np.ndarray],
    video_end_s: float,
) -> tuple[list[tuple[str, float, float, list[int], tuple[float, float, float], str]], list[tuple]]:
    def sc(slide: str, rect: list[int], rank: int = 0) -> tuple[float, float, float]:
        return pick_contrasting_slide_color(img_cache, slide_colors, slide, rect, rank)

    raw_t3 = [
        ("slide_01_portada_trilogia_comics.png", 10.20, 26.00, [140, 360, 3690, 2040], 0, "Trilogia Archivos de Night City (#01-#03)"),
        ("slide_02_orquestador_portada_nb.png", 44.00, 65.00, [1920, 110, 2680, 1160], 0, "Novelas graficas entintadas bilingues ES+EN"),
        ("slide_03_arquitectura_dos_fases.png", 75.20, 94.30, [310, 1280, 3520, 1740], 0, "Arquitectura Planificador + Ejecutor determinista"),
        ("slide_04_memoria_persistente_l0_l3.png", 100.50, 123.50, [1100, 290, 2380, 1950], 0, "Memoria persistente local L0-L3 + SQLite MCP"),
        ("slide_05_redengine4_ecosistema_mod.png", 133.00, 160.70, [210, 490, 3640, 1870], 0, "Ecosistema real REDengine 4: scripts, TweakXL, WolvenKit"),
        ("slide_06_doble_pagina_icaro_real.png", 161.60, 175.30, [1960, 290, 3140, 1990], 0, "Secuencia real Proyecto Icaro con voces y lip-sync"),
        ("slide_07_publicacion_nexus_api.png", 178.00, 191.50, [720, 1460, 3120, 1920], 0, "Permisos Abiertos y API de Nexus Mods"),
        ("slide_08_captura_maestra_4k_bandicam.png", 194.50, 215.00, [2540, 440, 3480, 1660], 0, "Captura Bandicam 4K UHD (3840x2160)"),
        ("slide_09_nivel_a_vs_nivel_b.png", 222.00, 246.00, [220, 520, 1840, 1940], 0, "Nivel A rechazado: aspecto de captura filtrada"),
        ("slide_10_conversion_icaro_antes_despues.png", 247.00, 263.30, [1370, 330, 3680, 1940], 0, "Conversion real Nivel B: Canny + SDXL ControlNet"),
        ("slide_11_alquimia_gpu_local.png", 264.40, 284.80, [180, 470, 1420, 1790], 0, "RTX 5070 Ti + PyTorch + Diffusers en local"),
        ("slide_12_punto_dulce_sdxl_controlnet.png", 301.00, 316.00, [340, 260, 2160, 1260], 0, "Calibracion: Fuerza 0.36-0.48 / ControlNet 0.70-0.78"),
        ("slide_13_conversion_velo_carmesi_real.png", 317.00, 329.50, [2480, 330, 3640, 1940], 0, "Preservacion facial fiel en Misty Olszewski"),
        ("slide_15_obstaculo_hud_juego.png", 331.00, 346.70, [420, 920, 2460, 1940], 0, "Contaminacion HUD: el detector Canny entinta avisos"),
        ("slide_14_extraccion_ffmpeg_sin_perdida.png", 348.00, 371.90, [2480, 560, 3340, 1660], 0, "FFmpeg PNG 4K nativo multi-video V1 y V2"),
        ("slide_16_proyeccion_afin_telea.png", 389.00, 417.50, [240, 560, 3420, 1740], 0, "Proyeccion afin 4K a vineta + Inpainting Telea"),
        ("slide_17_conversion_canal_muerto_hud.png", 418.60, 431.00, [210, 330, 1340, 1940], 0, "Borrado exacto de caja HUD flotante en Canal Muerto"),
        ("slide_18_doble_pagina_canal_muerto_simstim.png", 432.00, 444.00, [700, 290, 1880, 1990], 0, "Recorte de interfaz tactica SimStim 440x440"),
        ("slide_19_perfiles_curados_renderizado.png", 445.00, 464.00, [320, 480, 3520, 1820], 0, "Perfiles de renderizado por clima dramatico"),
        ("slide_20_escala_25x_semitono_oreilly.png", 465.00, 491.00, [340, 1935, 2280, 2105], 0, "Cita impresa: Sanseviero et al. y Andrew Zhu (O'Reilly)"),
        ("slide_21_cache_incremental_vineta.png", 492.00, 510.00, [2700, 560, 3580, 1620], 0, "Cache incremental por vineta: 90% reutilizado"),
        ("slide_22_visualizador_code_spotlight.png", 511.00, 523.50, [200, 1020, 2150, 1460], 0, "Code Spotlight: bucle de inferencia SDXL + LoRA"),
        ("slide_23_mosaico_14_maquetaciones.png", 524.50, 563.00, [360, 290, 3480, 2000], 0, "14 maquetaciones vectoriales no repetidas"),
        ("slide_24_anatomia_3d_pagina_bilingue.png", 573.00, 593.00, [560, 420, 3340, 1900], 0, "Desacoplamiento: arte JPEG + SVG + texto HTML/CSS"),
        ("slide_25_comparativa_bilingue_es_en.png", 594.00, 622.00, [660, 270, 3180, 2060], 0, "Mismo arte GPU compilado a ES y EN en segundos"),
        ("slide_26_auditoria_qa_real.png", 623.00, 655.00, [140, 450, 3700, 1790], 0, "Hojas de contacto QA: 8 laminas por tomo"),
        ("slide_27_doble_pagina_velo_carmesi_splash.png", 656.00, 677.50, [700, 290, 3140, 1990], 0, "Verificacion de rostros y splashes en Velo Carmesi"),
        ("slide_28_telemetria_trilogia_resultados.png", 678.60, 728.00, [110, 460, 1420, 1940], 0, "Trilogia verificada: 3 tomos, 114/228 pags, 429 vinetas"),
        ("slide_29_sistema_agnostico_universal.png", 729.20, 762.00, [220, 1180, 3620, 1840], 0, "Pipeline transferible a cualquier motor o manual"),
        ("slide_30_cierre_coleccion_final.png", 763.20, video_end_s - 0.60, [540, 1080, 3300, 1460], 0, "Del primer script al ultimo CBZ en tu estudio"),
    ]
    t3 = [(slide, s0, s1, rect, sc(slide, rect, rank), lbl) for (slide, s0, s1, rect, rank, lbl) in raw_t3]

    t4 = [
        ("badge", "slide_11_alquimia_gpu_local.png", 264.40, 284.80,
         "O. Sanseviero, P. Cuenca, A. Passos, J. Whitaker · A. Zhu\rTransformers & Diffusion Models · Stable Diffusion with Python",
         [140, 1910, 1940, 2110]),
        ("badge", "slide_16_proyeccion_afin_telea.png", 373.10, 388.60,
         "Joseph Howse & Joe Minichino (O'Reilly)\rLearning OpenCV 4 Computer Vision with Python 3",
         [2100, 1945, 3780, 2135]),
        ("badge", "slide_24_anatomia_3d_pagina_bilingue.png", 564.10, 572.60,
         "Valliappa Lakshmanan & Hannes Hapke (O'Reilly)\rGenerative AI Design Patterns",
         [120, 1940, 1820, 2135]),
        ("badge", "slide_27_doble_pagina_velo_carmesi_splash.png", 656.00, 677.50,
         "Chip Huyen · Michael Albada (O'Reilly)\rAI Engineering · Building Applications with AI Agents",
         [2420, 1935, 3760, 2135]),
    ]
    return t3, t4


def validate_all_tracks(tracks: list[dict], video_end_ticks: int) -> None:
    assert len(tracks) == 5, f"Se esperaban 5 pistas, hay {len(tracks)}"
    for ti, tr in enumerate(tracks):
        ms = sorted(tr["medias"], key=lambda m: m["start"])
        prev_end = 0
        for mi, m in enumerate(ms):
            st, du = m["start"], m["duration"]
            assert st % TICKS_PER_FRAME == 0, f"Track {ti}[{mi}] start no multiplo de frame: {st}"
            assert du % TICKS_PER_FRAME == 0 and du > 0, f"Track {ti}[{mi}] dur invalida: {du}"
            assert st >= prev_end, f"Track {ti}[{mi}] solape ({t2s(st):.2f}s < {t2s(prev_end):.2f}s)"
            if ti == 2 and mi > 0:
                assert st == prev_end, f"Track 2 hueco en clip {mi}: {st} != {prev_end}"
            prev_end = st + du
            assert prev_end <= video_end_ticks + TICKS_PER_FRAME, f"Track {ti} desborda fin de video"

    t2m = sorted(tracks[2]["medias"], key=lambda m: m["start"])
    assert t2m[0]["start"] == 0, f"Track 2 no arranca en 0: {t2m[0]['start']}"
    assert t2m[-1]["start"] + t2m[-1]["duration"] == video_end_ticks

    min_margin = s2t(0.28)
    for ti in (3, 4):
        for m in tracks[ti]["medias"]:
            st, en = m["start"], m["start"] + m["duration"]
            ok = any(p["start"] + min_margin <= st and en <= p["start"] + p["duration"] - min_margin for p in t2m)
            assert ok, f"Track {ti} '{m['attributes'].get('ident')}' [{t2s(st):.2f}..{t2s(en):.2f}] fuera/cerca borde de Track 2"


def generate_word_audit(tracks: list[dict]) -> None:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    words_data = json.loads(SCRIBE_WORDS_JSON.read_text(encoding="utf-8"))
    words = [w for w in words_data.get("words", []) if w.get("type") == "word"]
    lines = ["# Auditoria Semantica Scribe <-> Callouts (Curso Comics IA Nivel B ES)", ""]
    for ti in (3, 4):
        lines.append(f"## Track {ti} ({len(tracks[ti]['medias'])} elementos)")
        for m in tracks[ti]["medias"]:
            s0, s1 = t2s(m["start"]), t2s(m["start"] + m["duration"])
            spoken = [w["text"] for w in words if (w["start"] + INTRO_S) >= s0 - 0.15 and (w["end"] + INTRO_S) <= s1 + 0.15]
            lines.append(f"- [{s0:7.2f}..{s1:7.2f}] {m['attributes'].get('ident')} -> {' '.join(spoken[:28])}")
        lines.append("")
    OUT_WORD_AUDIT.write_text("\n".join(lines), encoding="utf-8")
    print(f"[AUDIT TXT] {OUT_WORD_AUDIT.name} escrito ({sum(len(tracks[ti]['medias']) for ti in (3, 4))} callouts)")


def cam_callout_to_rect(m: dict) -> list[int]:
    p, d = m["parameters"], m["def"]
    cx = p["translation0"] + 1920.0
    cy = 1080.0 - p["translation1"]
    bw = d["width"] * p.get("scale0", 1.0)
    bh = d["height"] * p.get("scale1", 1.0)
    return [int(round(cx - bw / 2)), int(round(cy - bh / 2)), int(round(cx + bw / 2)), int(round(cy + bh / 2))]


def render_proof_sheets(tracks: list[dict], src_by_id: dict[int, str]) -> None:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    t2m = tracks[2]["medias"]
    c3, c4 = tracks[3]["medias"], tracks[4]["medias"]
    font_b = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 22)
    font_s = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 14)

    def draw_callout_overlay(dr: ImageDraw.ImageDraw, c: dict, sx: float, sy: float, cw: int) -> None:
        r4k = cam_callout_to_rect(c)
        rx1, ry1, rx2, ry2 = [int(round(r4k[0] * sx)), int(round(r4k[1] * sy)), int(round(r4k[2] * sx)), int(round(r4k[3] * sy))]
        if c["def"].get("kind") == "TypeWinSVG":
            col = tuple(int(round(255 * c["def"][k])) for k in ("borderColorRed", "borderColorGreen", "borderColorBlue"))
            dr.rectangle([rx1, ry1, rx2, ry2], outline=col, width=4)
            dr.rectangle([rx1, max(0, ry1 - 20), min(cw, rx1 + 430), ry1], fill=(10, 14, 20))
            dr.text((rx1 + 4, max(0, ry1 - 18)), c["attributes"]["ident"][:46], fill=col, font=font_s)
        else:
            dr.rectangle([rx1, ry1, rx2, ry2], outline=(83, 246, 250), fill=(16, 24, 34), width=3)
            dr.text((rx1 + 10, ry1 + 10), c["def"]["text"].replace("\r", "\n"), fill=(83, 246, 250), font=font_s)

    def make_slide_tile(clip: dict) -> Image.Image:
        fname = src_by_id[clip["src"]]
        with Image.open(CAM_DIR / fname) as im:
            cw, ch = 1280, 720
            tile = im.convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        dr = ImageDraw.Draw(tile)
        sx, sy = cw / float(W), ch / float(H)
        st0, en0 = clip["start"], clip["start"] + clip["duration"]
        for c in c3 + c4:
            cst, cen = c["start"], c["start"] + c["duration"]
            if cen <= st0 or cst >= en0:
                continue
            draw_callout_overlay(dr, c, sx, sy, cw)
        dr.rectangle([0, 0, 620, 30], fill=(0, 0, 0))
        dr.text((8, 4), f"{fname[:36]} [{t2s(st0):.1f}-{t2s(en0):.1f}s]", fill=(80, 240, 190), font=font_b)
        return tile

    def save_tiles(tiles: list[Image.Image], out_path: pathlib.Path, cols: int = 2) -> None:
        cw, ch = 1280, 720
        rows = math.ceil(len(tiles) / cols)
        canvas = Image.new("RGB", (cw * cols, ch * rows), (12, 16, 22))
        for idx, tile in enumerate(tiles):
            canvas.paste(tile, ((idx % cols) * cw, (idx // cols) * ch))
        canvas.save(out_path, quality=88)
        print(f"[PROOF] {out_path.name}: {len(tiles)} paneles")

    save_tiles([make_slide_tile(cl) for cl in t2m[:15]], OUT_PROOF_SLIDES_1, cols=2)
    save_tiles([make_slide_tile(cl) for cl in t2m[15:]], OUT_PROOF_SLIDES_2, cols=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Construir proyecto Camtasia 10.0 003ComicsIANivelB.tscproj (ES).")
    parser.add_argument("--dry-run-proofs", action="store_true", help="Valida pistas y genera hojas de prueba sin escribir el .tscproj.")
    parser.add_argument("--force-reset-from-scratch", action="store_true", help="Requerido para escribir/reemplazar .tscproj desde cero.")
    args = parser.parse_args()

    if not args.dry_run_proofs:
        if OUT_TSCPROJ.exists() and not args.force_reset_from_scratch:
            raise SystemExit(
                f"BLOQUEO DE SEGURIDAD: {OUT_TSCPROJ} ya existe y puede contener ediciones manuales "
                "del usuario en Camtasia. Queda prohibido regenerarlo desde cero; aplica parches JSON quirurgicos."
            )
        if not args.force_reset_from_scratch:
            print("[ABORTADO] Ejecuta primero --dry-run-proofs y luego pasa --force-reset-from-scratch para escritura unica.")
            sys.exit(2)

    assert TEMPLATE_TSCPROJ.exists(), f"Falta plantilla Camtasia: {TEMPLATE_TSCPROJ}"
    assert SVG_PATH.exists(), f"Falta SVG Camtasia: {SVG_PATH}"
    tpl = json.loads(TEMPLATE_TSCPROJ.read_text(encoding="utf-8"))
    svg_xml = SVG_PATH.read_text(encoding="utf-8")
    slide_colors = json.loads(COLORS_JSON.read_text(encoding="utf-8"))
    img_cache: dict[str, np.ndarray] = {}

    vo_info = probe_media(CAM_DIR / AUDIO_VO)
    vo_dur_s = vo_info["duration"]
    vo_ticks = int(math.floor(vo_dur_s * FPS)) * TICKS_PER_FRAME
    intro_ticks = s2t(INTRO_S)
    video_end_ticks = int(round((INTRO_S + vo_dur_s + TAIL_S) * FPS)) * TICKS_PER_FRAME
    video_end_s = t2s(video_end_ticks)

    t2_plan = build_track2_slots(video_end_s)
    ids = IdGen(1)
    unique_media = [AUDIO_VO, AUDIO_BG]
    seen = set(unique_media)
    for fname, _, _ in t2_plan:
        if fname not in seen:
            unique_media.append(fname)
            seen.add(fname)

    source_bin, meta_map = build_source_bin(ids, unique_media)
    src_by_id = {m["id"]: name for name, m in meta_map.items()}

    # Track 0: Nuclear Baby.mp3 en bucles continuos sin huecos + fade-out final 1.40s
    t0_medias: list[dict] = []
    bg_meta = meta_map[AUDIO_BG]
    bg_src_id = bg_meta["id"]
    nb_full_t = int(math.floor((bg_meta["duration"] - 0.05) * FPS)) * TICKS_PER_FRAME
    cur_t = 0
    while cur_t < video_end_ticks:
        rem = video_end_ticks - cur_t
        seg_dur = min(nb_full_t, rem)
        is_last = (cur_t + seg_dur) >= video_end_ticks
        params: dict[str, Any] = {}
        if is_last:
            fade_t = min(FADE_OUT_TICKS, max(TICKS_PER_FRAME, seg_dur // 3))
            params = {
                "volume": {
                    "type": "double",
                    "keyframes": [
                        {"endTime": 0, "time": 0, "value": 1.0, "duration": 0},
                        {"endTime": seg_dur - fade_t, "time": seg_dur - fade_t, "value": 1.0, "duration": 0},
                        {"endTime": seg_dur, "time": seg_dur, "value": 0.0, "duration": 0},
                    ],
                }
            }
        t0_medias.append(
            {
                "id": ids.next(),
                "_type": "AMFile",
                "src": bg_src_id,
                "trackNumber": 0,
                "attributes": {"ident": "Nuclear Baby", "gain": 1.0, "mixToMono": False, "loudnessNormalization": True, "sourceFileOffset": 0},
                "channelNumber": "0,1",
                "parameters": params,
                "effects": [],
                "start": cur_t,
                "duration": seg_dur,
                "mediaStart": 0,
                "mediaDuration": seg_dur,
                "scalar": 1,
                "metadata": {"audiateLinkedSession": "", "clipSpeedAttribute": {"type": "bool", "value": False}, "colorAttribute": {"type": "color", "value": [0, 0, 0, 0]}},
                "animationTracks": {},
            }
        )
        cur_t += seg_dur

    # Track 1: Locucion Jesus Conde (WinCompression + Emphasize 0.98)
    vo_meta = meta_map[AUDIO_VO]
    vo_ch = "0" if vo_meta["channels"] == 1 else "0,1"
    t1_medias = [
        {
            "id": ids.next(),
            "_type": "AMFile",
            "src": vo_meta["id"],
            "trackNumber": 0,
            "attributes": {"ident": pathlib.Path(AUDIO_VO).stem, "gain": 1.0, "mixToMono": False, "loudnessNormalization": True, "sourceFileOffset": 0},
            "channelNumber": vo_ch,
            "parameters": {},
            "effects": [
                {
                    "effectName": "WinCompression",
                    "bypassed": False,
                    "category": "categoryAudioEffects",
                    "parameters": {"ratio": 10.0, "threshold": -20.0, "gain": 9.0, "attack": 0.0, "release": 3500.0, "preset": 1},
                    "metadata": {"presetName": "Compresión de audio"},
                },
                {
                    "effectName": "Emphasize",
                    "bypassed": False,
                    "category": "categoryAudioEffects",
                    "parameters": {"emphasizeAmount": 0.98, "emphasizeRampPosition": 0, "emphasizeRampInTime": 705600000, "emphasizeRampOutTime": 705600000},
                    "metadata": {"default-Emphasize_emphasizeAmount": {"type": "double", "value": 0.8}, "presetName": "Enfatizar"},
                },
            ],
            "start": intro_ticks,
            "duration": vo_ticks,
            "mediaStart": 0,
            "mediaDuration": vo_ticks,
            "scalar": 1,
            "metadata": {"audiateLinkedSession": "", "clipSpeedAttribute": {"type": "bool", "value": False}, "colorAttribute": {"type": "color", "value": [0, 0, 0, 0]}},
            "animationTracks": {},
        }
    ]

    # Track 2: 30 Segmentos Continuos 4K + 29 GradientWipe
    t2_medias: list[dict] = []
    t2_trans: list[dict] = []
    for fname, s0, s1 in t2_plan:
        st, en = s2t(s0), s2t(s1)
        dur = en - st
        m_info = meta_map[fname]
        t2_medias.append(
            {
                "id": ids.next(),
                "_type": "IMFile",
                "src": m_info["id"],
                "trackNumber": 0,
                "trimStartSum": 0,
                "attributes": {"ident": pathlib.Path(fname).stem},
                "parameters": {"geometryCrop0": 0.0, "geometryCrop1": 0.0, "geometryCrop2": 0.0, "geometryCrop3": 0.0},
                "effects": [],
                "start": st,
                "duration": dur,
                "mediaStart": 0,
                "mediaDuration": 1,
                "scalar": 1,
                "metadata": {"audiateLinkedSession": "", "clipSpeedAttribute": {"type": "bool", "value": False}, "colorAttribute": {"type": "color", "value": [0, 0, 0, 0]}},
                "animationTracks": {},
            }
        )

    for left_m, right_m in zip(t2_medias, t2_medias[1:]):
        t2_trans.append(make_gradient_wipe(left_id=left_m["id"], right_id=right_m["id"], dur=TRANS_WIPE_TICKS))

    # Track 3 & Track 4: Callouts Sincronizados + Colores Nativos Muestreados por PIL.Image
    t3_specs, t4_specs = build_callout_specs(slide_colors, img_cache, video_end_s)
    t3_medias = [make_rect_callout(ids, svg_xml, lbl, s0, s1, rect, col, border_w=12.5) for (_, s0, s1, rect, col, lbl) in t3_specs]

    t4_medias: list[dict] = []
    t4_trans: list[dict] = []
    for item in t4_specs:
        _, _, s0, s1, txt, rect = item
        badge = make_text_badge(ids, txt, s0, s1, rect)
        t4_medias.append(badge)
        t4_trans.append(make_gradient_wipe(right_id=badge["id"], dur=TRANS_WIPE_TICKS))
        t4_trans.append(make_gradient_wipe(left_id=badge["id"], dur=TRANS_WIPE_TICKS))

    tracks = [
        {"trackIndex": 0, "medias": t0_medias, "parameters": {}},
        {"trackIndex": 1, "medias": t1_medias, "parameters": {}},
        {"trackIndex": 2, "medias": t2_medias, "transitions": t2_trans, "parameters": {}},
        {"trackIndex": 3, "medias": t3_medias, "parameters": {}},
        {"trackIndex": 4, "medias": t4_medias, "transitions": t4_trans, "parameters": {}},
    ]

    validate_all_tracks(tracks, video_end_ticks)
    generate_word_audit(tracks)
    render_proof_sheets(tracks, src_by_id)

    if args.dry_run_proofs:
        print(
            f"[DRY-RUN OK] Validacion matematica y pruebas visuales OK "
            f"(dur={video_end_s:.2f}s, Track0={len(t0_medias)}, Track2={len(t2_medias)}, T3={len(t3_medias)}, T4={len(t4_medias)}). "
            f"NO se ha escrito {OUT_TSCPROJ.name}."
        )
        return

    project = copy.deepcopy(tpl)
    project["sourceBin"] = source_bin
    project["timeline"]["sceneTrack"]["scenes"][0]["csml"]["tracks"] = tracks
    project["timeline"]["trackAttributes"] = [
        {
            "ident": name,
            "audioMuted": False,
            "videoHidden": False,
            "magnetic": False,
            "matte": 0,
            "solo": False,
            "metadata": {"IsLocked": "False", "WinTrackHeight": "78"},
        }
        for name in [
            "Musica de Fondo",
            "Locucion Jesus Conde",
            "Visuales 4K",
            "Marcadores Primarios",
            "Citas O'Reilly y Fuentes",
        ]
    ]
    if "metadata" in project:
        project["metadata"]["Title"] = "003ComicsIANivelB"
        project["metadata"]["Language"] = "ESN"
        project["metadata"]["ProjectThumbnail"] = ""

    CAM_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TSCPROJ.write_text(json.dumps(project, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[BUILD OK] {OUT_TSCPROJ} escrito ({OUT_TSCPROJ.stat().st_size:,} bytes) | "
        f"dur={video_end_s:.2f}s | Track0={len(t0_medias)} | Track2={len(t2_medias)} ({len(t2_trans)} wipes) | "
        f"T3={len(t3_medias)} | T4={len(t4_medias)}"
    )


if __name__ == "__main__":
    main()
