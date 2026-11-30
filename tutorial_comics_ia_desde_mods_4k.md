# De Mod de Videojuego a Novela Gráfica 4K con IA Local (Antigravity Orchestrator + Gemini 4 Neon High)

- **Repositorio del curso:** [DesarrolloCursos](file:///C:/proyectos_python/DesarrolloCursos)
- **Laboratorio verificable:** [laboratorio_pipeline_comic_nivel_b.py](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/laboratorio_pipeline_comic_nivel_b.py) · [telemetria_real_coleccion_comics.json](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/telemetria_real_coleccion_comics.json)
- **Visualizador interactivo:** [visualizador_pipeline_comic_nivel_b.html](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/visualizador_pipeline_comic_nivel_b.html)
- **Láminas 4K de cómic y conversión:** [assets_comics_4k](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/assets_comics_4k) · [vista_rapida_assets_comics_4k.jpg](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/vista_rapida_assets_comics_4k.jpg)

---

## 1. El Problema Real: De Empaquetar Un Mod a Inmortalizar Su Historia Sin «Fotocopiar Capturas»

Cuando diriges un proyecto completo de modding para **Cyberpunk 2077 (`REDengine 4`)** asistido por el orquestador **Antigravity Orchestrator** sobre **Gemini 4 Neon High**, atraviesas dos fases muy distintas. En la primera construyes la obra jugable: arquitectura en `redscript` y `Cyber Engine Tweaks`, definiciones `TweakXL` / `ArchiveXL`, voces bilingües generadas con diseño vocal y sincronización labial `JALI` a 30 fotogramas por segundo sobre `Audioware`, compilación en `.archive` con `WolvenKit`, auditoría abierta (*Open Modding Policy*), grabación maestra en **4K UHD (`3840×2160`)** y publicación automatizada mediante la API v3 de Nexus Mods.

Sin embargo, cuando quieres transformar esas partidas reales grabadas en 4K en una **colección seriada de novelas gráficas (`Números #01, #02 y #03`)** en español e inglés, aparecen cuatro muros técnicos inmediatos:

1. **Los filtros clásicos parecen capturas sucias (Nivel A vs. Nivel B):** Un filtro bilateral de OpenCV sumado a bordes Canny conserva iluminación fotorrealista de pantalla y ruido de compresión; no produce entintado editorial consistente ni sombreado de cómic americano/europeo.
2. **Alucinación y deriva facial en difusión pura:** Si pasas un fotograma por `Stable Diffusion XL` sin anclaje estructural, el modelo inventa ropa, destruye arquitectura y borra la identidad de personajes recurrentes como Misty Olszewski, Lucía Reyes o el Dr. Valdés.
3. **Contaminación de interfaz (`HUD`) y rotulación rígida:** Las grabaciones de juego real contienen minimapas, barras de vida, prompts interactivos (`[F]`) y banners flotantes (`[CEF-GRID]`, `[UV EMITTER]`) que los detectores de bordes calcan como líneas negras si no se limpian geométricamente antes de entintar.
4. **Monotonía compositiva y retraducción costosa:** Repetir la misma rejilla de 4 viñetas cansa la lectura, y renderizar imágenes distintas para español e inglés duplicaría el tiempo en GPU sin necesidad.

> [!IMPORTANT]
> **Principio rector:** Separar por completo la **capa artística entintada (renderizada una sola vez en GPU a escala `2.5x`)** de la **capa narrativa vectorial (`HTML/CSS + SVG + Chromium + PyMuPDF`)**, gobernadas por un contrato JSON único por colección.

---

## 2. Arquitectura Completa de Extremo a Extremo (Del Orquestador a los CBZ y PDF)

En nuestro estudio aplicamos una cadena en siete eslabones verificables donde **Antigravity Orchestrator** coordina planificación y ejecución determinista apoyado en memoria persistente local (*Local-First*, Capas `L0–L3` mediante MCP):

```mermaid
flowchart LR
    ORQ["Antigravity Orchestrator (Gemini 4 Neon High + Memoria L0-L3)"] --> MOD["Mod Cyberpunk 2077 (REDengine 4 + WolvenKit + Audioware)"]
    MOD --> CAP["Captura Maestra 4K UHD (Bandicam 3840x2160) + Publicacion Nexus API v3"]
    CAP --> EXT["Extractor 4K Sin Perdidas (ffmpeg PNG 1:1 por timestamp)"]
    EXT --> PRE["Limpieza Pre-IA (Recorte Aspecto + Proyeccion HUD + Telea + Canny)"]
    PRE --> GPU["Entintado Nivel B Local (RTX 5070 Ti: SDXL + ControlNet + LoRA 2.5x)"]
    GPU --> VEC["Motor Editorial Vectorial (Chromium + PyMuPDF -> 14 Maquetaciones ES/EN)"]
    VEC --> QA["Auditoria QA en Hojas de Contacto -> PDF + CBZ Oficiales"]
```

### Eslabón 1: Orquestación en Dos Fases y Memoria Persistente (`L0–L3`)
Tal como documentan Michael Albada (*Building Applications with AI Agents*) y Maarten Grootendorst y Jay Alammar (*An Illustrated Guide to AI Agents*), separar un **modelo planificador** (diseño estructural, restricciones invariantes, guionización y criterios de re-planificación) de un **modelo ejecutor rápido** (edición quirúrgica, ejecución de compiladores y validación) evita improvisaciones destructivas. Cada lección probada en vivo —por ejemplo la carrera de carga de `150 ms` en `Audioware` o las tolerancias de coordenadas en juegos guardados— queda persistida en diarios Markdown e índice SQLite `FTS5` para reutilizarse al crear los cómics y el propio curso.

### Eslabón 2: Nacimiento del Mod, Empaquetado Limpio y Grabación 4K
Antes de existir una sola viñeta, existe el mod probado dentro del motor real (`Base Game 2.x`):
- Construcción modular de activos y grafos con `WolvenKit CLI`, lógica en `redscript`, ventanas en `Cyber Engine Tweaks` e interfaces `Codeware`.
- Actuación vocal en español e inglés (`ElevenLabs`) + curvas faciales `JALI` a 30 fps reproducidas por `Audioware`.
- Empaquetado autónomo respetando los frameworks base sin redistribuir DLLs ajenos, publicación vía API REST v3 y GraphQL v2 de Nexus Mods con BBCode validado, y grabación completa de la partida en **4K UHD (`3840×2160`)**.

### Eslabón 3: Nivel A frente a Nivel B — Por Qué Gana el Entintado Híbrido Controlado
Como explican Omar Sanseviero, Pedro Cuenca, Apolinário Passos y Jonathan Whitaker (*Hands-On Generative AI with Transformers and Diffusion Models*) y Andrew Zhu (*Using Stable Diffusion with Python*), la clave de la transferencia estilística fiel reside en combinar **Image-to-Image con fuerza moderada (`strength = 0.36–0.48`)** y un acondicionamiento estructural explícito mediante **ControlNet Canny (`conditioning_scale = 0.70–0.78`)**.

| Dimensión Técnica | Prueba Piloto Nivel A (OpenCV Puro) | Producción Oficial Nivel B (GPU Local RTX 5070 Ti) |
| :--- | :--- | :--- |
| **Motor de transformación** | Filtro bilateral + cuantización + Canny | `SDXL 1.0` + `sdxl-vae-fp16-fix` + `ControlNet Canny` + `Graphic_Novel_Illustration` LoRA |
| **Fidelidad estética** | Aspecto de captura filtrada | Tinta negra marcada, sombreado gráfico y coherencia con novela gráfica impresa |
| **Preservación de rostros** | Alta, pero sin estilo editorial | Protegida mediante anclaje vertical `anchor=[0.5, 0.28..0.34]` y `strength` por preset (`dialogue_clean`) |
| **Coste de cómputo** | ~0,2 s por viñeta en CPU | ~4,0–5,5 s por viñeta a escala `2.5x` en RTX 5070 Ti (`PyTorch 2.11+cu128`) |

### Eslabón 4: Limpieza Quirúrgica de HUD y Proyección de Coordenadas 4K → Viñeta
Uno de los hallazgos empíricos más importantes del proyecto ocurrió al aplicar `cv2.inpaint` (*algoritmo Telea*, descrito en *Learning OpenCV 4 Computer Vision with Python 3* de Joseph Howse y Joe Minichino) para borrar banners flotantes de la interfaz del juego:
1. Cada fotograma de `3840×2160` se recorta primero según `crop=[x0, y0, x1, y1]` y después se ajusta a la relación de aspecto del hueco final en la página mediante un anclaje `(ax, ay)`.
2. Si pasaras cajas de borrado medidas sobre el fotograma 4K directamente al inpainting posterior al recorte, el borrado caería desplazado fuera del cartel de juego.
3. La función proyectora calcula la ventana efectiva `(vx0, vy0, vw, vh)` del recorte en píxeles y transforma cada caja del HUD `raw_erase_boxes` en coordenadas relativas `[0..1]` exactas de la viñeta antes de calcular los bordes Canny. De este modo, **Canny nunca traza bordes alrededor de un prompt `[F]` ni de un cartel de misión**.

### Eslabón 5: 14 Maquetaciones No Repetidas, Rotulación Vectorial y Doble Salida (`ES` + `EN`)
El motor editorial define **14 plantillas distintas (`LAYOUTS`)**: portada a sangre (`cover_full_bleed`), dossier de reparto (`dossier_cast`), apertura de acto de 3 paneles (`chapter_opener_3`), *splash* completo (`splash_full`), panorámica widescreen (`cinema_widescreen_3`), asimétricas izquierda/derecha de 4 paneles, acción en diagonal de 4 paneles (`action_diagonal_4`), tres variantes de 5 paneles con ancha superior/central/inferior, rejilla rápida de 6 viñetas (`rapid_6_grid`) y contraportada (`back_cover`).

Una regla estricta del validador prohíbe repetir la misma maquetación en dos páginas seguidas (salvo *splashes* excepcionales), manteniendo el ritmo visual dinámico en **38 páginas**. Los bocadillos y cartelas se dibujan por encima en HTML/CSS + colas SVG vectoriales con insignia de color propia para cada personaje (`V`, `Misty`, `Lucía`, `Valdés`, `Solís`, `Cero`, `Escarcha`, `Hex`, `Mnemos`, `Salgado`), compilándose en segundos mediante Chromium headless + PyMuPDF hacia **`PDF` de alta resolución y `CBZ` multipágina sin coste adicional de GPU**.

### Eslabón 6: Auditoría QA con Hojas de Contacto y Empaquetado Reproducible
Antes de empaquetar cada entrega, el compilador genera automáticamente 4 hojas de contacto por idioma (`qa_es_01..04.jpg` y `qa_en_01..04.jpg`). Revisando visualmente esas hojas localizamos de un vistazo globos que rozan unos ojos o restos minúsculos de HUD; basta borrar únicamente los `.jpg` afectados en la carpeta de viñetas para que la GPU recalcule solo esos paneles en segundos, dejando intacto el resto del álbum.

---

## 3. Telemetría Empírica Real de la Colección «ARCHIVOS DE NIGHT CITY · 2077»

Las cifras siguientes provienen directamente de la auditoría en vivo ejecutada por [laboratorio_pipeline_comic_nivel_b.py](file:///C:/proyectos_python/DesarrolloCursos/curso_comics_ia_desde_mods_4k/laboratorio_pipeline_comic_nivel_b.py):

| Número | Mod Base (Versión) | Páginas / Maquetaciones | Viñetas Entintadas | PDF Español / Inglés | CBZ Español / Inglés |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **#01** | **Proyecto Ícaro / Project Icarus** (`v1.0.0`) | `38` págs. (`14/14` únicas) | `140` viñetas | `40,45 MB` / `40,37 MB` | `119,08 MB` / `119,49 MB` |
| **#02** | **Canal Muerto / Dead Channel** (`v2.1.2`) | `38` págs. (`14/14` únicas) | `144` viñetas | `38,15 MB` / `38,07 MB` | `112,72 MB` / `113,07 MB` |
| **#03** | **Velo Carmesí / Crimson Veil** (`v0.9.1`) | `38` págs. (`14/14` únicas) | `145` viñetas | `39,95 MB` / `39,89 MB` | `119,38 MB` / `119,37 MB` |
| **Total** | **Trilogía Bilingüe Completa** | **`114` págs. únicas (`228` ES+EN)** | **`429` viñetas 2.5x** | **`~236,86 MB` en 6 PDFs** | **`~703,11 MB` en 6 CBZs** |

---

## 4. Cápsula de Transferencia Universal

Este mismo patrón arquitectónico —*Orquestador Plan/Ejecución + Extracción 4K sin pérdidas + Limpieza pre-Canny con proyección afín + Difusión anclada por estructura + Maquetación vectorial desacoplada por idioma + Hojas QA selectivas*— es agnóstico del videojuego o dominio visual: sirve idénticamente para convertir partidas de *Fallout*, *Skyrim* o *Unreal Engine 5*, simulaciones robóticas, demos de producto SaaS o documentación técnica paso a paso en álbumes gráficos, manuales visuales ilustrados y material editorial bilingüe reproducible desde un único guion JSON.

---

## 5. Bibliografía Oficial de Referencia (O'Reilly Learning MCP)

1. **Omar Sanseviero, Pedro Cuenca, Apolinário Passos y Jonathan Whitaker** — *Hands-On Generative AI with Transformers and Diffusion Models* (`urn:orm:book:9781098149239` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781098149239/?orm_source=mcp))
2. **Valliappa Lakshmanan y Hannes Hapke** — *Generative AI Design Patterns* (`urn:orm:book:9798341622654` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9798341622654/?orm_source=mcp))
3. **Andrew Zhu (Shudong Zhu)** — *Using Stable Diffusion with Python* (`urn:orm:book:9781835086377` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781835086377/?orm_source=mcp))
4. **Chip Huyen** — *AI Engineering* (`urn:orm:book:9781098166298` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781098166298/?orm_source=mcp))
5. **Michael Albada** — *Building Applications with AI Agents* (`urn:orm:book:9781098176495` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781098176495/?orm_source=mcp))
6. **Maarten Grootendorst y Jay Alammar** — *An Illustrated Guide to AI Agents* (`urn:orm:book:9798341662681` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9798341662681/?orm_source=mcp))
7. **Nicole Koenigstein** — *AI Agents: The Definitive Guide* (`urn:orm:book:0642572247775` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/0642572247775/?orm_source=mcp))
8. **Joseph Howse y Joe Minichino** — *Learning OpenCV 4 Computer Vision with Python 3 - Third Edition* (`urn:orm:book:9781789531619` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781789531619/?orm_source=mcp))
9. **Sandipan Dey** — *Hands-On Image Processing and Computer Vision with Python - Second Edition* (`urn:orm:book:9781837636235` · [Ver en O'Reilly](https://learning.oreilly.com/library/view/-/9781837636235/?orm_source=mcp))
