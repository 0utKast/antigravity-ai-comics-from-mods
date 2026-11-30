# De Mod de Videojuego a Cómic 4K con IA Local (Antigravity + Gemini 4 Neon High + SDXL ControlNet LoRA)

[![Portal Lector HTML](https://img.shields.io/badge/Portal_Web-Leer_6_Cómics_HTML-38bdf8?style=for-the-badge)](https://0utkast.github.io/antigravity-ai-comics-from-mods/)
[![Release v1.0.0](https://img.shields.io/badge/Release_v1.0.0-6_PDF_+_6_CBZ-eab308?style=for-the-badge)](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/tag/v1.0.0)
[![License](https://img.shields.io/badge/License-MIT_%2F_CC_BY_4.0-22c55e?style=for-the-badge)](LICENSE)

Repositorio oficial del curso práctico en **4K UHD (60 fps)** sobre cómo construir desde cero un pipeline completo que nace en la creación de mods reales para **Cyberpunk 2077 (REDengine 4)** bajo **Antigravity Orchestrator (Gemini 4 Neon High + Memoria Persistente L0–L3)** y desemboca en una trilogía de **novelas gráficas bilingües (ES + EN)** renderizadas localmente en GPU sin filtros baratos ni dependencias en la nube.

![Trilogía Archivos de Night City 2077](docs/previews/01_coleccion_trilogia_portadas.jpg)

---

## Lectura Rápida Online en HTML (y Descargas PDF / CBZ)

Los **6 cómics completos** (`114` páginas únicas, `228` páginas bilingües ES+EN, `429` viñetas entintadas) están preparados como **lectores HTML portables** listos para abrirse instantáneamente desde **GitHub Pages** con navegación por teclado (`←` / `→`), contador dinámico `X / 38` y cambio de idioma en un clic. Los álbumes pesados **PDF** y **CBZ** están adjuntos en la [Release `v1.0.0`](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/tag/v1.0.0).

| Tomo | Mod Original (Open Permissions) | Leer HTML Rápido | Descargar PDF (v1.0.0) | Descargar CBZ (v1.0.0) |
| :--- | :--- | :--- | :--- | :--- |
| **#01 — Proyecto Ícaro / Project Icarus** (`v1.0.0` · 38 págs. · 140 viñetas) | [`cyberpunk2077-project-icarus`](https://github.com/0utKast/cyberpunk2077-project-icarus) | [Leer ES](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/01_proyecto_icaro/Proyecto_Icaro_Comic_Completo_ES.html) · [Read EN](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/01_proyecto_icaro/Project_Icarus_Full_Comic_EN.html) | [PDF ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Proyecto_Icaro_Comic_Completo_ES.pdf) · [PDF EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Project_Icarus_Full_Comic_EN.pdf) | [CBZ ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Proyecto_Icaro_Comic_Completo_ES.cbz) · [CBZ EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Project_Icarus_Full_Comic_EN.cbz) |
| **#02 — Canal Muerto / Dead Channel** (`v2.1.2` · 38 págs. · 144 viñetas) | [`cyberpunk2077-dead-channel`](https://github.com/0utKast/cyberpunk2077-dead-channel) | [Leer ES](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/02_canal_muerto/Canal_Muerto_Comic_Completo_ES.html) · [Read EN](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/02_canal_muerto/Dead_Channel_Full_Comic_EN.html) | [PDF ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Canal_Muerto_Comic_Completo_ES.pdf) · [PDF EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Dead_Channel_Full_Comic_EN.pdf) | [CBZ ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Canal_Muerto_Comic_Completo_ES.cbz) · [CBZ EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Dead_Channel_Full_Comic_EN.cbz) |
| **#03 — Velo Carmesí / Crimson Veil** (`v0.9.1` · 38 págs. · 145 viñetas) | [`cyberpunk2077-crimson-veil`](https://github.com/0utKast/cyberpunk2077-crimson-veil) | [Leer ES](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/03_velo_carmesi/Velo_Carmesi_Comic_Completo_ES.html) · [Read EN](https://0utkast.github.io/antigravity-ai-comics-from-mods/comics/03_velo_carmesi/Crimson_Veil_Full_Comic_EN.html) | [PDF ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Velo_Carmesi_Comic_Completo_ES.pdf) · [PDF EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Crimson_Veil_Full_Comic_EN.pdf) | [CBZ ES](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Velo_Carmesi_Comic_Completo_ES.cbz) · [CBZ EN](https://github.com/0utKast/antigravity-ai-comics-from-mods/releases/download/v1.0.0/Crimson_Veil_Full_Comic_EN.cbz) |

> **Consejo para lectura instantánea en local:** Tras clonar este repositorio, abre cualquiera de los archivos en `comics/<tomo>/*.html` directamente en Chrome, Edge o Firefox: todas las rutas de viñetas (`panels/*.jpg`) son 100 % relativas.

---

## Arquitectura del Pipeline en 5 Fases

```text
Antigravity Orchestrator (Gemini 4 Neon High · Planificador + Ejecutor + Memoria L0-L3)
  ├── 1. Modding REDengine 4: WolvenKit CLI, TweakXL, ArchiveXL, redscript, CET, Audioware + JALI 30 FPS + ElevenLabs ES/EN
  ├── 2. Captura Maestra 4K UHD (Bandicam 3840x2160) + Extracción PNG sin pérdidas (FFmpeg)
  ├── 3. Proyección Afín 4K -> Viñeta + Limpieza Anti-HUD (OpenCV Telea) + Bordes Canny
  ├── 4. Renderizado Nivel B Local (RTX 5070 Ti): SDXL 1.0 + ControlNet Canny + Graphic Novel LoRA (Fuerza 0.36–0.48 / Control 0.70–0.78)
  └── 5. Compilación Vectorial Bilingüe: 14 maquetaciones HTML/SVG + Chromium PDF + PyMuPDF CBZ + QA Hojas de Contacto
```

![Conversión real Proyecto Ícaro](docs/previews/02_conversion_icaro.jpg)
![Conversión real Canal Muerto](docs/previews/03_conversion_canal_muerto.jpg)
![Conversión real Velo Carmesí](docs/previews/04_conversion_velo_carmesi.jpg)

---

## Contenido del Repositorio

- [`index.html`](index.html) — Portal web interactivo publicado en GitHub Pages.
- [`visualizador_pipeline_comic_nivel_b.html`](visualizador_pipeline_comic_nivel_b.html) — Visualizador interactivo *Code Spotlight* de 6 etapas ([abrir online](https://0utkast.github.io/antigravity-ai-comics-from-mods/visualizador_pipeline_comic_nivel_b.html)).
- [`tutorial_comics_ia_desde_mods_4k.pdf`](tutorial_comics_ia_desde_mods_4k.pdf) y [`tutorial_comics_ia_desde_mods_4k.md`](tutorial_comics_ia_desde_mods_4k.md) — Guía técnica completa del curso con bibliografía de O'Reilly Learning.
- [`comics/`](comics/) — Los **6 cómics portables en HTML** (`ES` y `EN`), sus `429` paneles JPEG curados y `24` hojas de auditoría QA (`qa_*.jpg`).
- [`pipeline_referencia/`](pipeline_referencia/) — Código fuente real del motor editorial y de estilización de los 3 tomos (`comic_engine.py`, `stylize_level_b.py`, `extract_full_frames.py`, `generate_storyboard.py`, `comic_storyboard.json`).
- [`laboratorio_pipeline_comic_nivel_b.py`](laboratorio_pipeline_comic_nivel_b.py) y [`telemetria_real_coleccion_comics.json`](telemetria_real_coleccion_comics.json) — Laboratorio ejecutable de métricas y validación del pipeline.
- [`preparar_repo_comics_html.py`](preparar_repo_comics_html.py) y [`build_camtasia_comics_ia_es.py`](build_camtasia_comics_ia_es.py) — Automatización del lector web y montaje del curso en Camtasia 4K @ 60 fps.
- [`YOUTUBE_TITULO_Y_DESCRIPCION.md`](YOUTUBE_TITULO_Y_DESCRIPCION.md) — Título, descripción e índice de capítulos para YouTube Studio.

---

## Ejecutar el Laboratorio de Telemetría en Local

No requiere dependencias externas (solo Python 3.10+):

```bash
git clone https://github.com/0utKast/antigravity-ai-comics-from-mods.git
cd antigravity-ai-comics-from-mods
python laboratorio_pipeline_comic_nivel_b.py
```

Salida verificada:
```text
[LAB OK] issues=3 | pages=114 (228 ES+EN) | panels=429 | canny_density=0.85%
```

---

## Ecosistema y Créditos Abiertos

- **Autor:** Jesús Conde ([`0utKast` en GitHub](https://github.com/0utKast) · [`jesusconde` en Nexus Mods](https://www.nexusmods.com/profile/jesusconde/mods))
- **Plugin hermano de Memoria Persistente L0–L3:** [`0utKast/antigravity-persistent-memory`](https://github.com/0utKast/antigravity-persistent-memory)
- **Política Open Modding:** Código bajo licencia **MIT**; novelas gráficas y documentación bajo **CC BY 4.0** (libre lectura, modificación, traducción y redistribución con atribución).
