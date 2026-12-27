---
name: construir
description: Implementa una especificación aprobada por cortes verificados y con revisión independiente. Úsala cuando ya existan criterios de aceptación.
---

# Construir

Por cada corte de la especificación:

1. Escribe primero la prueba del criterio y comprueba que falla por la razón esperada.
2. Implementa lo mínimo para que pase, con los patrones del proyecto.
3. Ejecuta las pruebas del área, los tipos y el lint. Si hay interfaz, recórrela en la aplicación real, incluidos los errores.
4. Actualiza la especificación si una decisión cambió.

Al terminar todos los cortes:

1. Ejecuta la suite completa.
2. Pasa `/code-review` sobre el cambio y corrige los problemas reales.
3. Entrega cada criterio con su evidencia. Marca como "sin comprobar" lo que no pudiste probar.

Si un corte falla dos veces por la misma causa, detente y replantea el diseño en lugar de añadir parches.
