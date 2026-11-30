#set page(
  paper: "a4",
  margin: (top: 1.35cm, bottom: 1.35cm, left: 1.5cm, right: 1.5cm),
  header: context {
    if counter(page).get().first() > 1 {
      text(8pt, fill: rgb("#64748b"))[
        *De Mod de Videojuego a Novela Gráfica 4K con IA Local* | _Antigravity Orchestrator + Gemini 4 Neon High_
        #h(1fr)
        DesarrolloCursos · O'Reilly MCP
      ]
    }
  },
  footer: context {
    text(8pt, fill: rgb("#94a3b8"))[
      #line(length: 100%, stroke: 0.5pt + rgb("#cbd5e1"))
      #v(2pt)
      Colección «Archivos de Night City · 2077» (\#01 Proyecto Ícaro · \#02 Canal Muerto · \#03 Velo Carmesí)
      #h(1fr)
      Página #counter(page).display("1 de 1", both: true)
    ]
  }
)

#set text(
  font: ("Segoe UI", "Arial"),
  size: 9.2pt,
  fill: rgb("#1e293b"),
  lang: "es"
)

#set par(
  justify: true,
  leading: 0.54em
)

#show heading: set block(sticky: true)
#show table: set par(justify: false)
#show table.cell.where(y: 0): set text(fill: white, weight: "bold")

#block(
  fill: rgb("#0f172a"),
  stroke: (left: 5pt + rgb("#38bdf8")),
  inset: (x: 15pt, y: 12pt),
  radius: (right: 5pt),
  width: 100%,
)[
  #text(8pt, weight: "bold", fill: rgb("#38bdf8"), tracking: 0.9pt)[
    DESARROLLOCURSOS · MANUAL DE INGENIERÍA AUDIOVISUAL Y CÓMIC IA 4K
  ]
  #v(2pt)
  #text(16pt, weight: "bold", fill: white)[
    De Mod de Videojuego a Novela Gráfica 4K con IA Local
  ]
  #v(2pt)
  #text(9.5pt, fill: rgb("#cbd5e1"))[
    Cómo transformar un mod completo creado con Antigravity Orchestrator (Gemini 4 Neon High) y grabado en 4K UHD en una colección bilingüe de novelas gráficas entintadas (PDF y CBZ) sin perder fidelidad ni identidad visual.
  ]
]

#v(8pt)

#block(
  fill: rgb("#eff6ff"),
  stroke: (left: 3pt + rgb("#0284c7")),
  inset: 10pt,
  radius: 4pt,
  width: 100%,
)[
  *Idea central:* La arquitectura separa la *capa artística entintada* (calculada una única vez en GPU local sobre fotogramas 4K limpios) de la *capa narrativa vectorial* (`HTML/CSS + SVG + Chromium + PyMuPDF`). Un único contrato JSON genera de forma reproducible ediciones en español e inglés (`PDF` y `CBZ`) con *14 maquetaciones no repetidas* y *0 retrabajo de inferencia*.
]

== 1. El Origen: Orquestación Completa del Mod (Antes de la Primera Viñeta)

Todo el flujo comienza dentro del motor del juego. Utilizando *Antigravity Orchestrator* impulsado por *Gemini 4 Neon High* en arquitectura de dos fases (modelo planificador para arquitectura e invariantes + modelo ejecutor rápido para implementación y pruebas deterministas) junto con memoria persistente en cuatro capas (`L0–L3` Local-First en Markdown y `SQLite FTS5`), diseñamos, programamos, sonorizamos y publicamos mods completos para *Cyberpunk 2077 (`REDengine 4`, Juego Base 2.x)*.

Como señalan *Michael Albada* (_Building Applications with AI Agents_, O'Reilly) y *Maarten Grootendorst y Jay Alammar* (_An Illustrated Guide to AI Agents_, O'Reilly), los agentes alcanzan fiabilidad de producción cuando operan sobre contratos verificables y herramientas explícitas:

- *Código y mundo abierto:* lógica de misiones y combate en `redscript`, paneles de control en `Cyber Engine Tweaks`, definiciones de ítems/actores en `TweakXL` y `ArchiveXL`, UI nativa con `Codeware` y empaquetado binario `.archive` vía `WolvenKit CLI`.
- *Voces originales y lip-sync:* diseño vocal en `ElevenLabs` (voces originales bilingües ES/EN sin clonar actores del juego base), audio integrado por `Audioware` y animación facial `JALI` a 30 fps.
- *Publicación y captura maestra 4K:* empaquetado autónomo bajo _Open Modding Policy_, validación BBCode y subida automatizada por API REST v3 / GraphQL v2 de Nexus Mods, seguido de una grabación íntegra de la partida en *4K UHD (`3840×2160`)* con `Bandicam`.

== 2. Nivel A frente a Nivel B: La Decisión Técnica que Cambió la Colección

Al intentar convertir el vídeo 4K en páginas de cómic evaluamos dos caminos sobre hardware local (*NVIDIA GeForce RTX 5070 Ti*, `PyTorch 2.11.0+cu128`, `Diffusers 0.43.0`, `OpenCV 5.1.0`):

#table(
  columns: (24%, 38%, 38%),
  inset: 7pt,
  fill: (_, row) => if row == 0 { rgb("#0f172a") } else if calc.odd(row) { rgb("#f8fafc") } else { white },
  stroke: 0.5pt + rgb("#cbd5e1"),
  [*Criterio*], [*Prueba Piloto Nivel A (OpenCV)*], [*Producción Nivel B (SDXL + ControlNet + LoRA)*],
  [Motor base], [Filtro bilateral + cuantización de color + Canny], [SDXL 1.0 + `sdxl-vae-fp16-fix` + ControlNet Canny + LoRA `Graphic Novel`],
  [Resultado visual], [Sigue pareciendo una captura de juego con filtro], [Entintado negro sólido, sombreado gráfico y cohesión editorial],
  [Fidelidad facial], [Literal pero fotográfica], [Preservada con `anchor` superior (`0.28–0.34`) y `strength` controlado (`0.36–0.48`)],
  [Velocidad y escala], [~0,2 s/panel en CPU], [~4,0–5,5 s/panel en GPU generando a escala CSS `2.5x` (`JPEG Q=93`)],
)

Como explican *Omar Sanseviero, Pedro Cuenca, Apolinário Passos y Jonathan Whitaker* (_Hands-On Generative AI with Transformers and Diffusion Models_, O'Reilly) y *Andrew Zhu* (_Using Stable Diffusion with Python_), combinar difusión img2img de intensidad acotada con condicionamiento espacial por bordes *Canny* permite transformar textura e iluminación hacia ilustración editorial manteniendo intacta la geometría y el encuadre de la escena.

== 3. Ingeniería Pre-IA: Extracción 4K, Proyección Afín HUD y Telea

Las grabaciones de juego vivo incluyen minimapas, barras de vida, prompts `[F]` y banners flotantes (`[CEF-GRID]`, `[UV EMITTER]`, `[NOX-9B FORMULA]`). Si entran tal cual al detector Canny, el modelo entinta las letras de interfaz como manchas negras.

La solución sigue tres pasos deterministas inspirados en *Joseph Howse y Joe Minichino* (_Learning OpenCV 4 Computer Vision with Python 3_):

1. *Extracción sin pérdidas (`ffmpeg`):* cada marca de tiempo del guion (de una o varias grabaciones, como `V1` Prólogo y `V2` Actos I–II en *Velo Carmesí*) se extrae a `PNG` `3840×2160` en `raw_frames/`.
2. *Recorte de aspecto con preservación facial:* se aplica el recorte normalizado y se ajusta la ventana efectiva `(vx0, vy0, vw, vh)` según la relación de aspecto exacta de la viñeta destino usando el punto de anclaje `(ax, ay)`.
3. *Proyección matemática de cajas HUD e Inpainting Telea:* toda caja medida sobre el fotograma 4K (`raw_erase_boxes`) se transforma a coordenadas normalizadas `[0..1]` relativas a la viñeta recortada antes de aplicar `cv2.inpaint(..., radius=7, INPAINT_TELEA)` y calcular `cv2.Canny(GaussianBlur(gray, 3x3), 75, 190)`.

== 4. Motor Vectorial, 14 Maquetaciones Únicas y Auditoría QA en Hojas de Contacto

El compilador separa por completo el renderizado artístico de la rotulación bilingüe:

- *14 maquetaciones sin repeticiones consecutivas:* alternancia validada automáticamente (`errors=0`) de portada a sangre, dossier de reparto, aperturas de acto, *splash* completo, 3 panorámicas, asimétricas heroicas, 4 diagonales de acción, 3 configuraciones de 5 paneles, cuadrícula rápida de 6 viñetas y contraportada.
- *Rotulación vectorial ES/EN sobre el mismo arte:* globos HTML/CSS con colas SVG dinámicas, cartelas de narración, onomatopeyas inclinadas e insignias de color por hablante. Chromium headless imprime el `PDF` vectorial y `PyMuPDF` empaqueta el `CBZ` multipágina a `150 DPI`.
- *QA incremental sin reprocesar todo el álbum:* al revisar las hojas de contacto (`qa_es_01..04.jpg` y `qa_en_01..04.jpg`), si detectas un resto de HUD o un bocadillo mal situado, eliminas únicamente esos archivos `.jpg` concretos en `panels/`; la GPU recalcula solo esas viñetas y conserva en caché las más de 120 restantes.

== 5. Telemetría Verificada de la Colección «ARCHIVOS DE NIGHT CITY · 2077»

#table(
  columns: (12%, 28%, 18%, 14%, 14%, 14%),
  inset: 7pt,
  fill: (_, row) => if row == 0 { rgb("#0f172a") } else if calc.odd(row) { rgb("#f8fafc") } else { white },
  stroke: 0.5pt + rgb("#cbd5e1"),
  [*Número*], [*Obra / Mod (Versión)*], [*Págs. / Plantillas*], [*Viñetas*], [*PDF ES / EN*], [*CBZ ES / EN*],
  [\#01], [Proyecto Ícaro (`v1.0.0`)], [38 (`14/14` únicas)], [140], [40,45 / 40,37 MB], [119,08 / 119,49 MB],
  [\#02], [Canal Muerto (`v2.1.2`)], [38 (`14/14` únicas)], [144], [38,15 / 38,07 MB], [112,72 / 113,07 MB],
  [\#03], [Velo Carmesí (`v0.9.1`)], [38 (`14/14` únicas)], [145], [39,95 / 39,89 MB], [119,38 / 119,37 MB],
  [*Total*], [*Trilogía Completa*], [*114 únicas (228)*], [*429*], [*~236,86 MB*], [*~703,11 MB*],
)

== 6. Bibliografía Oficial de Referencia (O'Reilly Learning MCP)

#text(8.5pt)[
1. O. Sanseviero, P. Cuenca, A. Passos, J. Whitaker — _Hands-On Generative AI with Transformers and Diffusion Models_ (`urn:orm:book:9781098149239`).\
2. V. Lakshmanan, H. Hapke — _Generative AI Design Patterns_ (`urn:orm:book:9798341622654`).\
3. A. Zhu — _Using Stable Diffusion with Python_ (`urn:orm:book:9781835086377`).\
4. C. Huyen — _AI Engineering_ (`urn:orm:book:9781098166298`).\
5. M. Albada — _Building Applications with AI Agents_ (`urn:orm:book:9781098176495`).\
6. M. Grootendorst, J. Alammar — _An Illustrated Guide to AI Agents_ (`urn:orm:book:9798341662681`).\
7. N. Koenigstein — _AI Agents: The Definitive Guide_ (`urn:orm:book:0642572247775`).\
8. J. Howse, J. Minichino — _Learning OpenCV 4 Computer Vision with Python 3_ (`urn:orm:book:9781789531619`).\
9. S. Dey — _Hands-On Image Processing and Computer Vision with Python_ (`urn:orm:book:9781837636235`).
]
