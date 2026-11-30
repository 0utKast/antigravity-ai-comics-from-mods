"""Builds the curated 30-slide 4K sequence in selected_slides_4k/ and curated_slide_colors.json.

Combines the best clean slides from the 4 NotebookLM PDFs (zero watermarks confirmed),
the 10 real 4K Comic & Before/After Conversion Plates (assets_comics_4k/), and a native
4K Chrome screenshot (scrollY=0) of visualizador_pipeline_comic_nivel_b.html.
Also samples authentic native accent colors per slide following DC-EP-008.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

COURSE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = COURSE_DIR / "assets_comics_4k"
OUT_SLIDES = COURSE_DIR / "selected_slides_4k"
OUT_COLORS = COURSE_DIR / "curated_slide_colors.json"
HTML_VIS = COURSE_DIR / "visualizador_pipeline_comic_nivel_b.html"

W, H = 3840, 2160

# (slide_filename, kind, src_name, page_1based_or_none)
SLIDE_PLAN = [
    ("slide_01_portada_trilogia_comics.png", "asset", "01_coleccion_trilogia_portadas_4k.png", None),
    ("slide_02_orquestador_portada_nb.png", "pdf", "Cyberpunk_Graphic_Novel_Pipeline.pdf", 1),
    ("slide_03_arquitectura_dos_fases.png", "pdf", "De_Píxeles_a_Tinta.pdf", 4),
    ("slide_04_memoria_persistente_l0_l3.png", "pdf", "Cyberpunk_Graphic_Novel_Pipeline.pdf", 4),
    ("slide_05_redengine4_ecosistema_mod.png", "pdf", "De_Píxeles_a_Tinta.pdf", 5),
    ("slide_06_doble_pagina_icaro_real.png", "asset", "05_doble_pagina_icaro_4k.png", None),
    ("slide_07_publicacion_nexus_api.png", "pdf", "De_Píxeles_a_Tinta.pdf", 20),
    ("slide_08_captura_maestra_4k_bandicam.png", "pdf", "De_Píxeles_a_Tinta.pdf", 7),
    ("slide_09_nivel_a_vs_nivel_b.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta.pdf", 9),
    ("slide_10_conversion_icaro_antes_despues.png", "asset", "02_conversion_antes_despues_icaro_4k.png", None),
    ("slide_11_alquimia_gpu_local.png", "pdf", "De_Píxeles_a_Tinta.pdf", 11),
    ("slide_12_punto_dulce_sdxl_controlnet.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta.pdf", 12),
    ("slide_13_conversion_velo_carmesi_real.png", "asset", "04_conversion_antes_despues_velo_carmesi_4k.png", None),
    ("slide_14_extraccion_ffmpeg_sin_perdida.png", "pdf", "De_Píxeles_a_Tinta.pdf", 8),
    ("slide_15_obstaculo_hud_juego.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta_Digital.pdf", 7),
    ("slide_16_proyeccion_afin_telea.png", "pdf", "Cyberpunk_Graphic_Novel_Pipeline.pdf", 8),
    ("slide_17_conversion_canal_muerto_hud.png", "asset", "03_conversion_antes_despues_canal_muerto_4k.png", None),
    ("slide_18_doble_pagina_canal_muerto_simstim.png", "asset", "06_doble_pagina_canal_muerto_4k.png", None),
    ("slide_19_perfiles_curados_renderizado.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta.pdf", 13),
    ("slide_20_escala_25x_semitono_oreilly.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta_Digital.pdf", 12),
    ("slide_21_cache_incremental_vineta.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta.pdf", 14),
    ("slide_22_visualizador_code_spotlight.png", "html", "visualizador_pipeline_comic_nivel_b.html", 3),
    ("slide_23_mosaico_14_maquetaciones.png", "asset", "09_mosaico_14_maquetaciones_4k.png", None),
    ("slide_24_anatomia_3d_pagina_bilingue.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta_Digital.pdf", 15),
    ("slide_25_comparativa_bilingue_es_en.png", "asset", "08_comparativa_bilingue_es_en_4k.png", None),
    ("slide_26_auditoria_qa_real.png", "asset", "10_auditoria_qa_hoja_contacto_4k.png", None),
    ("slide_27_doble_pagina_velo_carmesi_splash.png", "asset", "07_doble_pagina_velo_carmesi_4k.png", None),
    ("slide_28_telemetria_trilogia_resultados.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta_Digital.pdf", 2),
    ("slide_29_sistema_agnostico_universal.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta_Digital.pdf", 18),
    ("slide_30_cierre_coleccion_final.png", "pdf", "Del_Motor_Gráfico_a_la_Tinta.pdf", 18),
]


async def capture_html_4k(out_path: Path, step_clicks: int = 3) -> None:
    async with async_playwright() as pw:
        br = await pw.chromium.launch(channel="chrome")
        pg = await br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await pg.goto(HTML_VIS.as_uri())
        await pg.wait_for_timeout(350)
        for _ in range(step_clicks):
            await pg.click("#btnStep")
        await pg.wait_for_timeout(350)
        sy = await pg.evaluate("window.scrollY")
        assert sy == 0, f"Expected window.scrollY == 0, got {sy}"
        await pg.screenshot(path=str(out_path))
        await br.close()


def render_pdf_4k(pdf_path: Path, page_1based: int, out_path: Path) -> None:
    doc = fitz.open(str(pdf_path))
    page = doc[page_1based - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(W / float(page.rect.width), H / float(page.rect.height)), alpha=False)
    doc.close()
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if im.size != (W, H):
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    im.save(out_path, optimize=False)


def sample_native_accent_colors(img_path: Path) -> dict:
    """Sample distinct native accent colors far from median background luminance (DC-EP-008)."""
    with Image.open(img_path) as im:
        small = im.convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
    arr = np.asarray(small, dtype=np.float32)
    flat = arr.reshape(-1, 3)
    bg_rgb = np.median(flat, axis=0)
    bg_luma = float(0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2])

    cmax = flat.max(axis=1)
    cmin = flat.min(axis=1)
    sat = (cmax - cmin) / np.maximum(cmax, 1.0)
    dist_bg = np.linalg.norm(flat - bg_rgb, axis=1)

    if bg_luma > 160:
        mask = (sat >= 0.18) & (dist_bg >= 52.0) & (cmax <= 212.0)
    else:
        mask = (sat >= 0.22) & (dist_bg >= 52.0) & (cmax >= 115.0) & (cmax <= 228.0)

    cands = flat[mask]
    if len(cands) < 20:
        return {
            "bg_luma": round(bg_luma, 1),
            "colors": [{"rgb01": [0.219608, 0.725490, 0.854902], "hex": "#38b9da"}],
        }

    # Quantize into 16x16x16 bins and keep well-separated top colors
    bins: dict[tuple[int, int, int], list[np.ndarray]] = {}
    for px in cands[::2]:
        key = (int(px[0] // 24), int(px[1] // 24), int(px[2] // 24))
        bins.setdefault(key, []).append(px)

    ranked = sorted(bins.values(), key=len, reverse=True)
    chosen = []
    for cluster in ranked:
        med = np.median(np.vstack(cluster), axis=0)
        if all(np.linalg.norm(med - prev) >= 58.0 for prev in chosen):
            chosen.append(med)
        if len(chosen) >= 5:
            break

    colors_out = []
    for c in chosen:
        r, g, b = [int(round(v)) for v in c]
        colors_out.append({
            "rgb01": [round(r / 255.0, 6), round(g / 255.0, 6), round(b / 255.0, 6)],
            "hex": f"#{r:02x}{g:02x}{b:02x}",
        })
    return {"bg_luma": round(bg_luma, 1), "colors": colors_out}


def main() -> None:
    OUT_SLIDES.mkdir(parents=True, exist_ok=True)
    pdf_cache: dict[str, Path] = {p.name: p for p in COURSE_DIR.glob("*.pdf")}
    colors_map: dict[str, dict] = {}

    for fname, kind, src_name, arg in SLIDE_PLAN:
        dst = OUT_SLIDES / fname
        if kind == "asset":
            src = ASSETS_DIR / src_name
            with Image.open(src) as im:
                assert im.size == (W, H), f"Asset mismatch {src.name}: {im.size}"
                im.save(dst, optimize=False)
        elif kind == "pdf":
            render_pdf_4k(pdf_cache[src_name], int(arg), dst)
        elif kind == "html":
            asyncio.run(capture_html_4k(dst, step_clicks=int(arg)))
        else:
            raise ValueError(f"Unknown kind {kind}")

        with Image.open(dst) as im:
            assert im.size == (W, H), f"Output slide {fname} wrong size: {im.size}"
        colors_map[fname] = sample_native_accent_colors(dst)

    OUT_COLORS.write_text(json.dumps(colors_map, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[SLIDES 4K OK] {len(SLIDE_PLAN)} slides at 3840x2160 -> {OUT_SLIDES} | colors -> {OUT_COLORS.name}")


if __name__ == "__main__":
    main()
