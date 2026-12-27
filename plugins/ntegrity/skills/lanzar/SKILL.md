---
name: lanzar
description: Revisa si un producto está listo para publicarse y prepara su lanzamiento.
disable-model-invocation: true
---

# Lanzar

Comprueba cada punto que aplique y guarda la evidencia:

1. **Funciona:** suite completa en verde e instalación o despliegue probado desde cero.
2. **Seguridad:** `/security-review`, dependencias con vulnerabilidades conocidas, secretos en el historial y permisos mínimos.
3. **Datos:** migraciones probadas, copia de seguridad restaurada de verdad y privacidad explicada.
4. **Recuperación:** cómo volver a la versión anterior, probado.
5. **Señales:** errores y uso medidos sin datos personales innecesarios. Una sola métrica de éxito, definida antes de lanzar.
6. **Primer uso:** una persona nueva entiende qué hace y obtiene un resultado sin ayuda.

Entrega dos listas: lo que bloquea el lanzamiento y lo que puede esperar. No publiques, despliegues ni anuncies nada sin la aprobación del usuario.
