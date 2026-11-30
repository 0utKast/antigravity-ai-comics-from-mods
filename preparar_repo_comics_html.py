"""Prepara el arbol web portable de los 6 comics HTML (ES+EN),
el codigo de referencia del pipeline y las miniaturas web para GitHub Pages.
"""

from __future__ import annotations

import pathlib
import re
import shutil
from PIL import Image

COURSE_DIR = pathlib.Path(__file__).resolve().parent
MODS_ROOT = pathlib.Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\mods")
RELEASE_BASE = "https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0"

TOMOS = [
    {
        "slug": "01_proyecto_icaro",
        "mod_dir": MODS_ROOT / "project_icarus" / "comic",
        "title_es": "Archivos de Night City #01 — Proyecto Ícaro",
        "title_en": "Night City Archives #01 — Project Icarus",
        "es_html": "Proyecto_Icaro_Comic_Completo_ES.html",
        "en_html": "Project_Icarus_Full_Comic_EN.html",
        "es_pdf": "Proyecto_Icaro_Comic_Completo_ES.pdf",
        "en_pdf": "Project_Icarus_Full_Comic_EN.pdf",
        "es_cbz": "Proyecto_Icaro_Comic_Completo_ES.cbz",
        "en_cbz": "Project_Icarus_Full_Comic_EN.cbz",
    },
    {
        "slug": "02_canal_muerto",
        "mod_dir": MODS_ROOT / "dead_channel" / "comic",
        "title_es": "Archivos de Night City #02 — Canal Muerto",
        "title_en": "Night City Archives #02 — Dead Channel",
        "es_html": "Canal_Muerto_Comic_Completo_ES.html",
        "en_html": "Dead_Channel_Full_Comic_EN.html",
        "es_pdf": "Canal_Muerto_Comic_Completo_ES.pdf",
        "en_pdf": "Dead_Channel_Full_Comic_EN.pdf",
        "es_cbz": "Canal_Muerto_Comic_Completo_ES.cbz",
        "en_cbz": "Dead_Channel_Full_Comic_EN.cbz",
    },
    {
        "slug": "03_velo_carmesi",
        "mod_dir": MODS_ROOT / "crimson_veil" / "comic",
        "title_es": "Archivos de Night City #03 — Velo Carmesí",
        "title_en": "Night City Archives #03 — Crimson Veil",
        "es_html": "Velo_Carmesi_Comic_Completo_ES.html",
        "en_html": "Crimson_Veil_Full_Comic_EN.html",
        "es_pdf": "Velo_Carmesi_Comic_Completo_ES.pdf",
        "en_pdf": "Crimson_Veil_Full_Comic_EN.pdf",
        "es_cbz": "Velo_Carmesi_Comic_Completo_ES.cbz",
        "en_cbz": "Crimson_Veil_Full_Comic_EN.cbz",
    },
]

PREVIEWS_MAP = [
    ("01_coleccion_trilogia_portadas_4k.png", "01_coleccion_trilogia_portadas.jpg"),
    ("02_conversion_antes_despues_icaro_4k.png", "02_conversion_icaro.jpg"),
    ("03_conversion_antes_despues_canal_muerto_4k.png", "03_conversion_canal_muerto.jpg"),
    ("04_conversion_antes_despues_velo_carmesi_4k.png", "04_conversion_velo_carmesi.jpg"),
    ("08_comparativa_bilingue_es_en_4k.png", "08_comparativa_es_en.jpg"),
    ("09_mosaico_14_maquetaciones_4k.png", "09_mosaico_14_maquetaciones.jpg"),
    ("10_auditoria_qa_hoja_contacto_4k.png", "10_auditoria_qa.jpg"),
]

WEB_FONTS_LINK = (
    "<link rel='preconnect' href='https://fonts.googleapis.com'>"
    "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
    "<link href='https://fonts.googleapis.com/css2?family=Bangers&family=Barlow+Condensed:wght@500;600;700&family=Bebas+Neue&family=JetBrains+Mono:wght@600;700&display=swap' rel='stylesheet'>"
)

LOCAL_FONT_ALIASES = """
@font-face { font-family: 'Bangers'; src: local('Bangers'), local('Bangers Regular'); }
@font-face { font-family: 'BebasNeue'; src: local('Bebas Neue'), local('Bebas Neue Regular'); }
@font-face { font-family: 'Bahnschrift'; src: local('Bahnschrift'), local('Barlow Condensed'), local('Segoe UI'); }
@font-face { font-family: 'AgencyBold'; src: local('Agency FB Bold'), local('Bebas Neue'); }
@font-face { font-family: 'ConsolasBold'; src: local('Consolas Bold'), local('JetBrains Mono Bold'); }
""".strip()

READER_SCREEN_CSS = """
@media screen {
  html { scroll-behavior: smooth; }
  body {
    padding: 68px 10px 56px;
    background: radial-gradient(circle at top center, #141c2b 0%, #090b10 62%);
    font-family: 'Bahnschrift', 'Barlow Condensed', 'Segoe UI', sans-serif;
  }
  .comic-page {
    margin: 26px auto;
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.78);
    border: 1px solid rgba(56, 189, 248, 0.16);
    transform-origin: top center;
  }
  .web-reader-bar {
    position: fixed;
    top: 0; left: 0; right: 0;
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    padding: 9px 16px;
    background: rgba(9, 13, 21, 0.94);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(56, 189, 248, 0.28);
    font-family: 'Segoe UI', system-ui, sans-serif;
    font-size: 13px;
    color: #e2e8f0;
  }
  .wrb-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .wrb-title { font-weight: 700; color: #f8fafc; letter-spacing: 0.2px; }
  .wrb-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 11px;
    border-radius: 7px;
    border: 1px solid #2b3b57;
    background: #131c2c;
    color: #e2e8f0;
    text-decoration: none;
    font-weight: 600;
    font-size: 12px;
    cursor: pointer;
  }
  .wrb-btn:hover { border-color: #38bdf8; color: #38bdf8; }
  .wrb-btn.primary { background: rgba(56, 189, 248, 0.16); border-color: rgba(56, 189, 248, 0.45); color: #7dd3fc; }
  .wrb-btn.amber { background: rgba(250, 204, 21, 0.12); border-color: rgba(250, 204, 21, 0.4); color: #fde047; }
  .wrb-counter {
    padding: 4px 10px;
    border-radius: 999px;
    background: #0f172a;
    border: 1px solid #334155;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #38bdf8;
    min-width: 98px;
    text-align: center;
  }
}
@media print {
  .web-reader-bar { display: none !important; }
}
""".strip()


def build_reader_bar(title: str, lang: str, sibling_html: str, pdf_file: str, cbz_file: str) -> str:
    back_label = "← Portal del Curso" if lang == "es" else "← Course Portal"
    prev_label = "▲ Ant." if lang == "es" else "▲ Prev"
    next_label = "▼ Sig." if lang == "es" else "▼ Next"
    switch_label = "Read in English (EN)" if lang == "es" else "Leer en Español (ES)"
    pdf_url = f"{RELEASE_BASE}/{pdf_file}"
    cbz_url = f"{RELEASE_BASE}/{cbz_file}"
    return (
        f"<nav class='web-reader-bar' aria-label='Comic web reader navigation'>"
        f"<div class='wrb-group'>"
        f"<a class='wrb-btn' href='../../index.html'>{back_label}</a>"
        f"<span class='wrb-title'>{title}</span>"
        f"</div>"
        f"<div class='wrb-group'>"
        f"<button type='button' class='wrb-btn' id='wrbPrev'>{prev_label}</button>"
        f"<span class='wrb-counter' id='wrbCounter'>1 / 38</span>"
        f"<button type='button' class='wrb-btn' id='wrbNext'>{next_label}</button>"
        f"</div>"
        f"<div class='wrb-group'>"
        f"<a class='wrb-btn primary' href='{sibling_html}'>{switch_label}</a>"
        f"<a class='wrb-btn amber' href='{pdf_url}' target='_blank' rel='noopener'>PDF</a>"
        f"<a class='wrb-btn amber' href='{cbz_url}' target='_blank' rel='noopener'>CBZ</a>"
        f"</div>"
        f"</nav>"
    )


READER_SCRIPT = """
<script>
(function () {
  var pages = Array.prototype.slice.call(document.querySelectorAll('.comic-page'));
  var counter = document.getElementById('wrbCounter');
  var prevBtn = document.getElementById('wrbPrev');
  var nextBtn = document.getElementById('wrbNext');
  var current = 0;

  function updateCounter(idx) {
    current = Math.max(0, Math.min(pages.length - 1, idx));
    if (counter) counter.textContent = (current + 1) + ' / ' + pages.length;
  }

  function goTo(idx) {
    var target = Math.max(0, Math.min(pages.length - 1, idx));
    if (!pages[target]) return;
    pages[target].scrollIntoView({ behavior: 'smooth', block: 'start' });
    updateCounter(target);
  }

  if (prevBtn) prevBtn.addEventListener('click', function () { goTo(current - 1); });
  if (nextBtn) nextBtn.addEventListener('click', function () { goTo(current + 1); });

  window.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); goTo(current + 1); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); goTo(current - 1); }
  });

  if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var idx = pages.indexOf(entry.target);
          if (idx !== -1) updateCounter(idx);
        }
      });
    }, { threshold: 0.45 });
    pages.forEach(function (p) { obs.observe(p); });
  }

  function fitMobile() {
    var vw = window.innerWidth;
    if (vw < 828) {
      var scale = (vw - 16) / 794;
      pages.forEach(function (p) { p.style.zoom = scale.toFixed(4); });
    } else {
      pages.forEach(function (p) { p.style.zoom = '1'; });
    }
  }
  window.addEventListener('resize', fitMobile);
  fitMobile();
})();
</script>
""".strip()


def transform_comic_html(raw_html: str, lang: str, title: str, sibling_html: str, pdf_file: str, cbz_file: str, panels_dir: pathlib.Path) -> str:
    # 1. Reemplazar los 5 @font-face con rutas locales C:/Windows/Fonts/...
    out = re.sub(
        r"@font-face\s*\{[^}]*file:///C:/Windows/Fonts/[^}]*\}\s*",
        "",
        raw_html,
        flags=re.IGNORECASE,
    )

    # 2. Reemplazar rutas absolutas file:///.../panels/ por panels/
    out = re.sub(
        r"file:///C:/Users/educa/Documents/Mods_cyberpunk2077/mods/[^/]+/comic/panels/",
        "panels/",
        out,
        flags=re.IGNORECASE,
    )

    # 3. Asegurar viewport, titulo y fuentes web en <head>
    head_inject = (
        f"<html lang='{lang}'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width, initial-scale=1.0'>"
        f"<title>{title}</title>{WEB_FONTS_LINK}<style>\n{LOCAL_FONT_ALIASES}\n{READER_SCREEN_CSS}\n"
    )
    out = out.replace("<html><head><meta charset='utf-8'><style>", head_inject, 1)

    # 4. Inyectar barra de lectura web tras <body> y script antes de </body>
    bar = build_reader_bar(title, lang, sibling_html, pdf_file, cbz_file)
    out = out.replace("<body>", f"<body>\n{bar}\n", 1)
    out = out.replace("</body></html>", f"\n{READER_SCRIPT}\n</body></html>", 1)

    # 5. Validaciones duras
    for forbidden in ("file://", "C:/Users", "C:\\Users", "C:/Windows", "C:\\Windows"):
        assert forbidden.lower() not in out.lower(), f"Referencia local residual '{forbidden}' en {title}"

    srcs = re.findall(r'src=["\'](panels/[^"\']+)["\']', out)
    assert len(srcs) >= 100, f"Se esperaban >= 100 paneles en {title}, encontrados {len(srcs)}"
    for rel in srcs:
        fname = rel.split("/", 1)[1]
        assert (panels_dir / fname).is_file(), f"Falta imagen {fname} en {panels_dir}"

    return out


def copy_pipeline_reference() -> int:
    ref_root = COURSE_DIR / "pipeline_referencia"
    files = [
        "comic_engine.py",
        "stylize_level_b.py",
        "extract_full_frames.py",
        "generate_storyboard.py",
        "comic_storyboard.json",
    ]
    copied = 0
    for tomo in TOMOS:
        dst_dir = ref_root / tomo["slug"]
        dst_dir.mkdir(parents=True, exist_ok=True)
        for name in files:
            src = tomo["mod_dir"] / name
            if src.is_file():
                shutil.copy2(src, dst_dir / name)
                copied += 1
    return copied


def copy_comics_tree() -> dict[str, int]:
    comics_root = COURSE_DIR / "comics"
    stats = {"panels": 0, "qa": 0, "html": 0}
    for tomo in TOMOS:
        dst = comics_root / tomo["slug"]
        dst_panels = dst / "panels"
        dst_qa = dst / "qa"
        dst_panels.mkdir(parents=True, exist_ok=True)
        dst_qa.mkdir(parents=True, exist_ok=True)

        src_panels = tomo["mod_dir"] / "panels"
        for jpg in sorted(src_panels.glob("*.jpg")):
            shutil.copy2(jpg, dst_panels / jpg.name)
            stats["panels"] += 1

        src_out = tomo["mod_dir"] / "output"
        for qajpg in sorted(src_out.glob("qa_*.jpg")):
            shutil.copy2(qajpg, dst_qa / qajpg.name)
            stats["qa"] += 1

        # ES HTML
        es_src = src_out / tomo["es_html"]
        es_out = transform_comic_html(
            es_src.read_text(encoding="utf-8"),
            lang="es",
            title=tomo["title_es"],
            sibling_html=tomo["en_html"],
            pdf_file=tomo["es_pdf"],
            cbz_file=tomo["es_cbz"],
            panels_dir=dst_panels,
        )
        (dst / tomo["es_html"]).write_text(es_out, encoding="utf-8")
        stats["html"] += 1

        # EN HTML
        en_src = src_out / tomo["en_html"]
        en_out = transform_comic_html(
            en_src.read_text(encoding="utf-8"),
            lang="en",
            title=tomo["title_en"],
            sibling_html=tomo["es_html"],
            pdf_file=tomo["en_pdf"],
            cbz_file=tomo["en_cbz"],
            panels_dir=dst_panels,
        )
        (dst / tomo["en_html"]).write_text(en_out, encoding="utf-8")
        stats["html"] += 1

    return stats


def build_web_previews() -> int:
    src_dir = COURSE_DIR / "assets_comics_4k"
    out_dir = COURSE_DIR / "docs" / "previews"
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for src_name, dst_name in PREVIEWS_MAP:
        src = src_dir / src_name
        assert src.is_file(), f"Falta placa base: {src}"
        with Image.open(src) as im:
            w, h = im.size
            nw = 1600
            nh = int(round(h * (nw / float(w))))
            im.convert("RGB").resize((nw, nh), Image.Resampling.LANCZOS).save(
                out_dir / dst_name, format="JPEG", quality=86, optimize=True
            )
            count += 1
    return count


def main() -> None:
    ref_count = copy_pipeline_reference()
    comic_stats = copy_comics_tree()
    prev_count = build_web_previews()
    print(
        f"[REPO COMICS OK] pipeline_ref={ref_count} files | "
        f"panels={comic_stats['panels']} | qa={comic_stats['qa']} | "
        f"html={comic_stats['html']} | previews={prev_count}"
    )


if __name__ == "__main__":
    main()
