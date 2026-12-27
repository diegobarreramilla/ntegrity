---
name: especificar
description: Convierte una idea aprobada en una especificación corta con criterios que se pueden comprobar. Úsala antes de una función grande o ambigua, no para cambios pequeños.
---

# Especificar

1. Lee el código y los documentos que afectan a la función.
2. Pregunta solo las decisiones que son del usuario y cambian el resultado, cada una con tu recomendación. Lo demás, decídelo y anótalo como supuesto.
3. Escribe la especificación donde el proyecto guarde las suyas. Si no hay lugar, usa `docs/specs/<nombre>.md`:
   - **Objetivo:** qué podrá hacer el usuario y por qué importa.
   - **Recorrido:** pasos de principio a fin, con estados vacío, de carga y de error.
   - **Criterios de aceptación:** cada uno con la prueba o acción que lo comprueba.
   - **Fuera de alcance.**
   - **Riesgos:** datos, seguridad, migraciones y compatibilidad.
   - **Cortes:** entregas pequeñas que funcionan de principio a fin, primero la más incierta.
4. Revisa que cada criterio pueda fallar. "Rápido" o "intuitivo" no sirven sin una medida.

Muestra el resumen y espera la aprobación antes de programar.
