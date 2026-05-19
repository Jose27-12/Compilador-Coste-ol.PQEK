"""
semantic_analyzer.py
════════════════════
Analizador Semántico del compilador COSTEÑOL.

Estado: 🔲 PENDIENTE (entrega final Mayo 22 / 29)

Responsabilidades futuras:
  1. Verificar que las variables se declaren antes de usarse.
  2. Verificar compatibilidad de tipos en asignaciones y expresiones.
  3. Detectar variables declaradas pero nunca usadas (advertencia).
  4. Verificar que Captura.X coincida con el tipo declarado.

Ejemplo de errores semánticos:
  num1 Entero;
  num1 = "Hola";   → ERROR: no se puede asignar Texto a Entero
  suma = x + y;    → ERROR: 'x' no ha sido declarado
"""


class TablaSimbolos:
    """
    Tabla de símbolos: registra variables declaradas y su tipo.
    TODO: implementar en la entrega final.
    """
    pass


class AnalizadorSemantico:
    """
    TODO: implementar en la entrega final (Mayo 22).
    """
    pass
