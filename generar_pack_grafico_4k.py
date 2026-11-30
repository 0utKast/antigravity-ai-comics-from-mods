"""Generates 10 native 4K (3840x2160) graphic plates from real comic outputs & raw frames.

Produces visual before/after conversion strips (4K Raw -> OpenCV Canny + Telea
Mask -> Level B Inked Art), trilogy covers, double-page comic spreads, bilingual
ES/EN proofs, and a 2x5 contact sheet vista_rapida_assets_comics_4k.jpg for QA.
"""

from __future__ import annotations

import os
from pathlib import Path

import cv2
import fitz  # PyMuPDF
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MODS_ROOT = Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\mods")
COURSE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = COURSE_DIR / "assets_comics_4k"
QA_CONTACT = COURSE_DIR / "vista_rapida_assets_comics_4k.jpg"

W, H = 3840, 2160
BG = (11, 15, 25)
CARD = (20, 27, 42)
BORDER = (51, 65, 85)
ACCENT = (56, 189, 248)
AMBER = (250, 204, 21)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONT_KICKER = load_font(34, bold=True)
FONT_TITLE = load_font(62, bold=True)
FONT_SUB = load_font(32, bold=False)
FONT_LABEL = load_font(34, bold=True)
FONT_SMALL = load_font(26, bold=False)


def render_pdf_page(pdf_path: Path, page_1based: int, target_h: int) -> Image.Image:
    doc = fitz.open(str(pdf_path))
    page = doc[page_1based - 1]
    scale = target_h / float(page.rect.height)
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    doc.close()
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def new_4k_canvas(kicker: str, title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    # Top accent bar + header
    draw.rectangle([0, 0, W, 10], fill=ACCENT)
    draw.text((110, 62), kicker.upper(), font=FONT_KICKER, fill=ACCENT)
    draw.text((110, 112), title, font=FONT_TITLE, fill=TEXT)
    draw.text((110, 192), subtitle, font=FONT_SUB, fill=MUTED)
    draw.line([(110, 250), (W - 110, 250)], fill=BORDER, width=3)
    return img, draw


def paste_framed(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    tile: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    caption: str,
    border_col: tuple[int, int, int] = BORDER,
) -> None:
    draw.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 64], radius=16, fill=CARD, outline=border_col, width=3)
    resized = tile.resize((w, h), Image.Resampling.LANCZOS)
    canvas.paste(resized, (x, y))
    draw.text((x + 18, y + h + 14), caption, font=FONT_LABEL, fill=TEXT)


def build_canny_preview(raw_png: Path, crop_norm: list[float] | None, erase_box: list[float] | None, target_w: int, target_h: int) -> tuple[Image.Image, Image.Image]:
    bgr = cv2.imread(str(raw_png), cv2.IMREAD_COLOR)
    assert bgr is not None, f"Missing raw frame {raw_png}"
    ih, iw = bgr.shape[:2]
    raw_vis = bgr.copy()
    if crop_norm:
        rx0, ry0 = int(crop_norm[0] * iw), int(crop_norm[1] * ih)
        rx1, ry1 = int(crop_norm[2] * iw), int(crop_norm[3] * ih)
        cv2.rectangle(raw_vis, (rx0, ry0), (rx1, ry1), (248, 189, 56), 10)
    if erase_box:
        ex0, ey0 = int(erase_box[0] * iw), int(erase_box[1] * ih)
        ex1, ey1 = int(erase_box[2] * iw), int(erase_box[3] * ih)
        cv2.rectangle(raw_vis, (ex0, ey0), (ex1, ey1), (68, 68, 239), 12)
    raw_pil = Image.fromarray(cv2.cvtColor(raw_vis, cv2.COLOR_BGR2RGB)).resize((target_w, target_h), Image.Resampling.LANCZOS)

    roi = bgr
    if crop_norm:
        roi = bgr[int(crop_norm[1] * ih) : int(crop_norm[3] * ih), int(crop_norm[0] * iw) : int(crop_norm[2] * iw)]
    roi_fit = cv2.resize(roi, (target_w, target_h), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(roi_fit, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 75, 190)
    canny_rgb = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    canny_rgb[:, :, 0] = 16
    canny_rgb[:, :, 1] = np.clip(edges * 0.92, 22, 240).astype(np.uint8)
    canny_rgb[:, :, 2] = edges
    canny_pil = Image.fromarray(canny_rgb)
    return raw_pil, canny_pil


def build_trilogy_covers() -> None:
    img, draw = new_4k_canvas(
        "COLECCIÓN ARCHIVOS DE NIGHT CITY · 2077",
        "Trilogía de Novelas Gráficas Bilingües (ES + EN · 114 Páginas Únicas · 429 Viñetas)",
        "Portadas oficiales compiladas directamente desde mods reales de Cyberpunk 2077 en edición Nivel B",
    )
    items = [
        (MODS_ROOT / "project_icarus/comic/output/Proyecto_Icaro_Comic_Completo_ES.pdf", "NÚMERO #01 • PROYECTO ÍCARO (v1.0.0)"),
        (MODS_ROOT / "dead_channel/comic/output/Canal_Muerto_Comic_Completo_ES.pdf", "NÚMERO #02 • CANAL MUERTO (v2.1.2)"),
        (MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf", "NÚMERO #03 • VELO CARMESÍ (v0.9.1)"),
    ]
    cw, ch = 1090, 1635
    gap = 120
    start_x = (W - (3 * cw + 2 * gap)) // 2
    y = 310
    for i, (pdf, label) in enumerate(items):
        page_im = render_pdf_page(pdf, 1, ch).resize((cw, ch), Image.Resampling.LANCZOS)
        paste_framed(img, draw, page_im, start_x + i * (cw + gap), y, cw, ch, label, border_col=ACCENT)
    img.save(ASSETS_DIR / "01_coleccion_trilogia_portadas_4k.png", optimize=False)


def build_conversion_strip(
    out_name: str,
    kicker: str,
    title: str,
    subtitle: str,
    raw_png: Path,
    panel_jpg: Path,
    crop_norm: list[float],
    erase_box: list[float] | None,
    stage3_label: str,
) -> None:
    img, draw = new_4k_canvas(kicker, title, subtitle)
    cw, ch = 1100, 1520
    gap = 115
    start_x = (W - (3 * cw + 2 * gap)) // 2
    y = 340

    raw_stage, canny_stage = build_canny_preview(raw_png, crop_norm, erase_box, cw, ch)
    # Fit raw 16:9 letterboxed inside card so full frame is visible cleanly
    raw_full = Image.new("RGB", (cw, ch), (12, 16, 24))
    raw_orig = cv2.imread(str(raw_png), cv2.IMREAD_COLOR)
    iw, ih = raw_orig.shape[1], raw_orig.shape[0]
    vis = raw_orig.copy()
    cv2.rectangle(vis, (int(crop_norm[0]*iw), int(crop_norm[1]*ih)), (int(crop_norm[2]*iw), int(crop_norm[3]*ih)), (248, 189, 56), 14)
    if erase_box:
        cv2.rectangle(vis, (int(erase_box[0]*iw), int(erase_box[1]*ih)), (int(erase_box[2]*iw), int(erase_box[3]*ih)), (68, 68, 239), 14)
    vis_pil = Image.fromarray(cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)).resize((cw, int(cw * 9 / 16)), Image.Resampling.LANCZOS)
    raw_full.paste(vis_pil, (0, (ch - vis_pil.height) // 2))

    final_pil = Image.open(panel_jpg).convert("RGB")
    fw, fh = final_pil.size
    scale = min(cw / fw, ch / fh)
    nw, nh = int(fw * scale), int(fh * scale)
    panel_card = Image.new("RGB", (cw, ch), (12, 16, 24))
    panel_card.paste(final_pil.resize((nw, nh), Image.Resampling.LANCZOS), ((cw - nw) // 2, (ch - nh) // 2))

    paste_framed(img, draw, raw_full, start_x, y, cw, ch, "1. Fotograma 4K Juego + Encuadre/HUD", border_col=AMBER)
    paste_framed(img, draw, canny_stage, start_x + cw + gap, y, cw, ch, "2. Mapa Canny + Inpainting Telea", border_col=ACCENT)
    paste_framed(img, draw, panel_card, start_x + 2 * (cw + gap), y, cw, ch, stage3_label, border_col=(74, 222, 128))

    # Arrows between boxes
    for ax in [start_x + cw + 22, start_x + 2 * cw + gap + 22]:
        cy = y + ch // 2
        draw.line([(ax, cy), (ax + gap - 44, cy)], fill=ACCENT, width=8)
        draw.polygon([(ax + gap - 36, cy), (ax + gap - 64, cy - 22), (ax + gap - 64, cy + 22)], fill=ACCENT)

    img.save(ASSETS_DIR / out_name, optimize=False)


def build_double_spread(out_name: str, kicker: str, title: str, subtitle: str, pdf_path: Path, p_left: int, p_right: int, lbl_l: str, lbl_r: str) -> None:
    img, draw = new_4k_canvas(kicker, title, subtitle)
    ch = 1660
    cw = int(ch * 2 / 3)
    gap = 120
    start_x = (W - (2 * cw + gap)) // 2
    y = 300
    im_l = render_pdf_page(pdf_path, p_left, ch).resize((cw, ch), Image.Resampling.LANCZOS)
    im_r = render_pdf_page(pdf_path, p_right, ch).resize((cw, ch), Image.Resampling.LANCZOS)
    paste_framed(img, draw, im_l, start_x, y, cw, ch, lbl_l, border_col=ACCENT)
    paste_framed(img, draw, im_r, start_x + cw + gap, y, cw, ch, lbl_r, border_col=ACCENT)
    img.save(ASSETS_DIR / out_name, optimize=False)


def build_layouts_mosaic() -> None:
    img, draw = new_4k_canvas(
        "VARIEDAD COMPOSITIVA SIN REPETICIONES",
        "Mosaico de Maquetaciones Únicas (14 Plantillas Vectoriales No Repetidas)",
        "Alternancia automática de portadas, splash, 3 paneles panorámicos, 4 diagonales de acción y cuadrículas de 6 viñetas",
    )
    pages = [
        (MODS_ROOT / "project_icarus/comic/output/Proyecto_Icaro_Comic_Completo_ES.pdf", 2, "P02 • Dossier de Reparto"),
        (MODS_ROOT / "project_icarus/comic/output/Proyecto_Icaro_Comic_Completo_ES.pdf", 26, "P26 • 3 Viñetas Panorámicas"),
        (MODS_ROOT / "dead_channel/comic/output/Canal_Muerto_Comic_Completo_ES.pdf", 18, "P18 • Asimétrica Heroica Izq."),
        (MODS_ROOT / "dead_channel/comic/output/Canal_Muerto_Comic_Completo_ES.pdf", 26, "P26 • Acción Diagonal 4"),
        (MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf", 32, "P32 • Splash Completo"),
        (MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf", 10, "P10 • Ritmo Rápido 6 Viñetas"),
        (MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf", 24, "P24 • Diálogo 5 Inferior Ancha"),
        (MODS_ROOT / "dead_channel/comic/output/Canal_Muerto_Comic_Completo_ES.pdf", 38, "P38 • Contraportada Editorial"),
    ]
    cw, ch = 530, 795
    gx, gy = 140, 80
    start_x = (W - (4 * cw + 3 * gx)) // 2
    start_y = 290
    for idx, (pdf, pnum, lbl) in enumerate(pages):
        r, c = divmod(idx, 4)
        im = render_pdf_page(pdf, pnum, ch).resize((cw, ch), Image.Resampling.LANCZOS)
        paste_framed(img, draw, im, start_x + c * (cw + gx), start_y + r * (ch + gy), cw, ch, lbl, border_col=BORDER)
    img.save(ASSETS_DIR / "09_mosaico_14_maquetaciones_4k.png", optimize=False)


def build_qa_audit_plate() -> None:
    img, draw = new_4k_canvas(
        "CONTROL DE CALIDAD VISUAL Y AUDITORÍA EN HOJAS DE CONTACTO",
        "Inspección Sistemática Página a Página Antes de Empaquetar PDF y CBZ",
        "Detección y parcheado selectivo únicamente de las viñetas afectadas sin recalcular las restantes",
    )
    qa1 = Image.open(MODS_ROOT / "crimson_veil/comic/output/qa_es_01.jpg").convert("RGB")
    qa2 = Image.open(MODS_ROOT / "dead_channel/comic/output/qa_es_03.jpg").convert("RGB")
    cw, ch = 1680, 1080
    gap = 120
    start_x = (W - (2 * cw + gap)) // 2
    y = 480
    paste_framed(img, draw, qa1.resize((cw, ch), Image.Resampling.LANCZOS), start_x, y, cw, ch, "QA Hoja 01 • Velo Carmesí (Págs. 01–10)", border_col=ACCENT)
    paste_framed(img, draw, qa2.resize((cw, ch), Image.Resampling.LANCZOS), start_x + cw + gap, y, cw, ch, "QA Hoja 03 • Canal Muerto (Págs. 21–30)", border_col=(74, 222, 128))
    img.save(ASSETS_DIR / "10_auditoria_qa_hoja_contacto_4k.png", optimize=False)


def build_qa_grid(paths: list[Path]) -> None:
    cols, cw, ch = 2, 1280, 720
    rows = (len(paths) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * cw, rows * ch), BG)
    draw = ImageDraw.Draw(canvas)
    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        canvas.paste(im, (c * cw, r * ch))
        draw.rectangle([c * cw + 12, r * ch + 12, c * cw + 520, r * ch + 48], fill=(11, 15, 25))
        draw.text((c * cw + 20, r * ch + 16), p.name, font=FONT_SMALL, fill=AMBER)
    canvas.save(QA_CONTACT, quality=88)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_trilogy_covers()

    build_conversion_strip(
        "02_conversion_antes_despues_icaro_4k.png",
        "PIPELINE NIVEL B • CASO #01 PROYECTO ÍCARO",
        "De Fotograma 4K de Vuelo a Portada Entintada SDXL + ControlNet Canny",
        "Extracción sin pérdidas, mapa estructural Canny (75/190) y LoRA Graphic Novel a escala 2.5x",
        MODS_ROOT / "project_icarus/comic/raw_frames/cov_sky_flight.png",
        MODS_ROOT / "project_icarus/comic/panels/p01_cover_p0.jpg",
        [0.16, 0.06, 0.82, 0.86],
        None,
        "3. Arte Nivel B • Portada #01",
    )
    build_conversion_strip(
        "03_conversion_antes_despues_canal_muerto_4k.png",
        "PIPELINE NIVEL B • CASO #02 CANAL MUERTO",
        "Limpieza Automática de HUD y Proyección de Coordenadas 4K -> Viñeta",
        "Inpainting OpenCV Telea previo a Canny para eliminar banners flotantes del juego sin marcas",
        MODS_ROOT / "dead_channel/comic/raw_frames/a4_ice_gate1.png",
        MODS_ROOT / "dead_channel/comic/panels/p29_a4_black_ice_p0.jpg",
        [0.18, 0.12, 0.76, 0.76],
        [0.31, 0.16, 0.70, 0.28],
        "3. Arte Nivel B • Hielo Negro",
    )
    build_conversion_strip(
        "04_conversion_antes_despues_velo_carmesi_4k.png",
        "PIPELINE NIVEL B • CASO #03 VELO CARMESÍ",
        "Retrato Noir Bajo Lluvia en Watson y Encuadre Editorial de Estudio NOX-9B",
        "Mismo flujo determinista sobre grabaciones multifuente V1 y V2 con preservación facial",
        MODS_ROOT / "crimson_veil/comic/raw_frames/cov_alley_shrine.png",
        MODS_ROOT / "crimson_veil/comic/panels/p01_cover_p0.jpg",
        [0.20, 0.02, 0.72, 0.72],
        None,
        "3. Arte Nivel B • Portada #03",
    )

    build_double_spread(
        "05_doble_pagina_icaro_4k.png",
        "MAQUETACIÓN Y ROTULACIÓN VECTORIAL • NÚMERO #01",
        "Proyecto Ícaro: Dossier de Personajes y Secuencia de Vuelo Antigravedad",
        "Distintivos de color por hablante, colas SVG geométricas y onomatopeyas en rotulación vectorial",
        MODS_ROOT / "project_icarus/comic/output/Proyecto_Icaro_Comic_Completo_ES.pdf",
        2, 26, "Pág. 02 • Dramatis Personae", "Pág. 26 • Vuelo hacia el Marquess",
    )
    build_double_spread(
        "06_doble_pagina_canal_muerto_4k.png",
        "MAQUETACIÓN Y COMPOSICIÓN DRAMÁTICA • NÚMERO #02",
        "Canal Muerto: Enlace SimStim 440×440 y Muros de Hielo Negro (-480 m)",
        "Recorte quirúrgico de interfaz táctica y paletas dedicadas por acto narrativo",
        MODS_ROOT / "dead_channel/comic/output/Canal_Muerto_Comic_Completo_ES.pdf",
        18, 29, "Pág. 18 • Consola y Monitor SimStim", "Pág. 29 • Barreras de Hielo Negro",
    )
    build_double_spread(
        "07_doble_pagina_velo_carmesi_4k.png",
        "ESPECIAL SPLASH Y EPÍLOGO • NÚMERO #03",
        "Velo Carmesí: Confrontación en Estudio NOX-9B y Epílogo de Esoterica",
        "Páginas completas a sangre con anclaje facial protegido y rotulación bilingüe sin tapar ojos",
        MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf",
        32, 37, "Pág. 32 • La Cantora en Estudio NOX-9B", "Pág. 37 • Epílogo Alba Carmesí",
    )

    # Bilingual side-by-side comparison plate 08
    img, draw = new_4k_canvas(
        "DOBLE EXPORTACIÓN SIMULTÁNEA (PDF + CBZ EN ESPAÑOL E INGLÉS)",
        "Compilación Bilingüe Única Sobre el Mismo Arte Entintado 2.5x",
        "Un único renderizado GPU alimenta ambos idiomas sin duplicar costes de inferencia",
    )
    ch = 1660
    cw = int(ch * 2 / 3)
    gap = 120
    start_x = (W - (2 * cw + gap)) // 2
    y = 300
    es_im = render_pdf_page(MODS_ROOT / "crimson_veil/comic/output/Velo_Carmesi_Comic_Completo_ES.pdf", 4, ch).resize((cw, ch), Image.Resampling.LANCZOS)
    en_im = render_pdf_page(MODS_ROOT / "crimson_veil/comic/output/Crimson_Veil_Full_Comic_EN.pdf", 4, ch).resize((cw, ch), Image.Resampling.LANCZOS)
    paste_framed(img, draw, es_im, start_x, y, cw, ch, "Edición Español • Pág. 04 (PDF / CBZ)", border_col=ACCENT)
    paste_framed(img, draw, en_im, start_x + cw + gap, y, cw, ch, "English Edition • Page 04 (PDF / CBZ)", border_col=AMBER)
    img.save(ASSETS_DIR / "08_comparativa_bilingue_es_en_4k.png", optimize=False)

    build_layouts_mosaic()
    build_qa_audit_plate()

    produced = sorted(ASSETS_DIR.glob("*.png"))
    build_qa_grid(produced)
    print(f"[4K PACK OK] Generated {len(produced)} plates in {ASSETS_DIR} + QA sheet {QA_CONTACT.name}")


if __name__ == "__main__":
    main()
