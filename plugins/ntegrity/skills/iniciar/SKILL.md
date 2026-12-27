---
name: iniciar
description: Prepara un proyecto nuevo, o uno existente, con comandos comunes, control de secretos y CI, sea cual sea su lenguaje o plataforma. Úsala al empezar un producto o al ordenar un repositorio sin base de calidad.
---

# Iniciar

La base es la misma en todos los proyectos. El stack se elige para cada producto.

1. **Entiende el producto.** Usa la especificación si existe. Si no, pregunta solo lo que cambia el stack: dónde se usa (web, móvil, escritorio, terminal, API, datos o IA), si funciona sin conexión, qué datos guarda y dónde se desplegará.
2. **Elige el stack.** Recomienda uno, con una alternativa y la razón de cada uno. Pesa, en este orden: lo que exige el producto, lo que el usuario ya domina, la madurez y el costo de operarlo. Comprueba en la documentación oficial las versiones vigentes. No repitas el stack de otro proyecto por costumbre. Espera la aprobación.
3. **Crea el proyecto** con el generador oficial del stack. En un repositorio existente, omite este paso.
4. **Añade la base:** `bash "${CLAUDE_SKILL_DIR}/init.sh" <carpeta>`. No sobrescribe archivos: integra a mano los que marque como existentes.
5. **Complétala.** En `mise.toml`, fija las versiones y define `setup`, `dev`, `lint`, `types` y `test` con las herramientas del stack. Las tareas sin definir fallan a propósito. Quita `types` si el lenguaje no lo necesita. Rellena `AGENTS.md` solo con lo que no se deduce del código.
6. **Demuestra que funciona.** Escribe una prueba del primer recorrido real, ejecuta `mise run check`, rompe algo a propósito para ver que falla y arréglalo. Arranca la aplicación con `mise run dev`.

`mise` no confía en archivos nuevos: pide al usuario que revise `mise.toml` y ejecute `mise trust`. No crees el repositorio remoto ni publiques sin que lo pida.
