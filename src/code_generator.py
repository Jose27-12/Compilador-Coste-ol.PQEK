"""
code_generator.py
═════════════════
Generador de código intermedio / código objeto.

Estado:  PENDIENTE 

Responsabilidades futuras:
  - Recorrer el AST generado por el Parser.
  - Producir código intermedio (cuádruplas o código de tres direcciones).
  - Opcionalmente traducir a Python ejecutable como salida final.

Ejemplo de cuádruplas para:   suma = num1 + (num2 * num3)

  (*, num2, num3, t1)
  (+, num1, t1,   t2)
  (=, t2,   -,    suma)
"""


class GeneradorCodigo:
    """
    TODO: implementar en la entrega final.
    """
    pass
