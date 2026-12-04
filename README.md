# myproject

Una frase: qué hace y para quién.

## Cómo usar esta plantilla (borra esta sección después)

1. En GitHub, en la plantilla: **Use this template → Create a new repository**, público o
   privado. Sin marcar *Include all branches*: el proyecto nuevo empieza sin historial y en
   la versión 0.0.0.
2. Ajustes del repositorio nuevo: la lista corta al principio de
   [`docs/GITHUB_SETTINGS.md`](docs/GITHUB_SETTINGS.md).
3. Abre una sesión de Claude Code (Opus 5.5) en el repositorio nuevo con este prompt:
   `Ejecuta la sesión 00: make prompt S=00`. Te entrevista, renombra el proyecto, elige
   los lenguajes óptimos (en su última versión, consultada en vivo), escribe el plan y los
   prompts de las sesiones siguientes. Después, los lenguajes se actualizan solos cada mes. Cada sesión deja preparada la siguiente.
4. Licencia: privada, todos los derechos reservados (`license` en `pyproject.toml` y la
   línea de copyright). Si un proyecto necesita otra, díselo a la sesión 00.

## Ajustes de GitHub

GitHub no copia los ajustes de la plantilla al repositorio nuevo. Repásalos con
[`docs/GITHUB_SETTINGS.md`](docs/GITHUB_SETTINGS.md): cada opción de *Settings*, activa o no,
y por qué.

## Qué trae

| Pieza | Para qué |
|---|---|
| `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`) | Manual del agente: qué leer, reglas, protocolo de PR → revisión → merge |
| `docs/sessions/` | Un archivo por sesión, desde la 00 (planificación); `make prompt S=00` imprime el prompt |
| `make context S=01` | Le da a cada sesión solo los trozos del plan que su prompt pide: menos lectura, menos tokens |
| `docs/sessions/review.md` | Antes de fusionar, un agente nuevo, sin el contexto del autor, revisa el PR y decide si se fusiona |
| `docs/TEMPLATE_GUIDELINES.md` | Directrices opcionales: la sesión 00 las cuestiona, adopta las que sirven, adapta la plantilla y borra el archivo |
| `docs/decisions/` | Una decisión por archivo, con índice |
| `docs/ROADMAP.md`, `docs/MASTER_PLAN.md`, `docs/knowledge/` | Plan, estado y lo observado de servicios externos |
| `docs/GITHUB_SETTINGS.md` | Todos los ajustes de GitHub, opción por opción |
| `.claude/settings.json` | Al abrir una sesión de Claude Code en la nube, prepara el entorno sola (`make setup`), y bloquea que el agente lea o escriba `.env` (sí puede editar `.env.example`) |
| `config/defaults/` + `config/owner.yaml` | Nada hardcodeado: valores por defecto y tus cambios |
| `make/<lenguaje>.mk` | Las comprobaciones de cada lenguaje; `make check` falla si hay código de un lenguaje que nadie comprueba |
| `.github/workflows/ci.yml` | `make check` en cada PR (en segundos si solo cambian docs) |
| `.github/workflows/release.yml` | Publica la release cuando cambia la versión (la 0.0.0 no) |
| `.github/dependabot.yml` | Una tanda al mes, agrupada; CI mergea sola lo que no es major |
| `make toolchains` | La última versión estable (y la LTS) de cada lenguaje, consultada en vivo: Python, Node, TypeScript, Go, Rust, Java, Kotlin, .NET, Ruby, PHP, Elixir, Deno, Bun… |
| `.github/workflows/toolchains.yml` | Cada mes sube sola los lenguajes del proyecto a su última versión, lo prueba y lo fusiona si todo pasa |

## Comandos

```
make setup     # entorno + hooks
make check     # todo lo que corre CI, en todo el repo y en cada lenguaje
make toolchains            # ¿algún lenguaje del proyecto se ha quedado atrás?
make toolchains L="node go" # última versión de esos lenguajes antes de usarlos
uv run myproject --help
```

Copyright (c) 2027 Almoon-D. All rights reserved.
