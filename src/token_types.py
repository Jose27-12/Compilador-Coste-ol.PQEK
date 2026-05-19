"""
token_types.py
══════════════
Define todos los tipos de tokens válidos en COSTEÑOL.

Categorías:
  - Tipos de datos
  - Palabras reservadas
  - Comandos (Captura, Mensaje)
  - Operadores y símbolos
  - Literales
  - Identificadores
  - Especiales (EOF, ERROR)
"""

from enum import Enum, auto


class TokenType(Enum):
    # ── Tipos de dato ──────────────────────────────────────────
    TIPO_ENTERO   = auto()   # Entero
    TIPO_REAL     = auto()   # Real
    TIPO_TEXTO    = auto()   # Texto
    TIPO_LOGICO   = auto()   # Logico

    # ── Palabras reservadas (control de flujo) ────────────────
    KW_SI       = auto()   # Si
    KW_SINO     = auto()   # Sino
    KW_MIENTRAS = auto()   # Mientras
    KW_PARA     = auto()   # Para
    KW_RETORNAR = auto()   # Retornar  (futuro)

    # ── Comandos de entrada / salida ───────────────────────────
    CAPTURA_TEXTO    = auto()   # Captura.Texto()
    CAPTURA_ENTERO   = auto()   # Captura.Entero()
    CAPTURA_REAL     = auto()   # Captura.Real()
    CAPTURA_LOGICO   = auto()   # Captura.Logico()

    MENSAJE_TEXTO    = auto()   # Mensaje.Texto("...")

    # ── Identificadores y literales ────────────────────────────
    IDENTIFICADOR    = auto()   # nombre, num1, suma …
    LITERAL_ENTERO   = auto()   # 42, -3
    LITERAL_REAL     = auto()   # 3.14, -0.5
    LITERAL_TEXTO    = auto()   # "Hola mundo"
    LITERAL_LOGICO   = auto()   # Verdadero / Falso

    # ── Operadores aritméticos ─────────────────────────────────
    OP_SUMA    = auto()   # +
    OP_RESTA   = auto()   # -
    OP_MULT    = auto()   # *
    OP_DIV     = auto()   # /
    OP_MOD     = auto()   # %

    # ── Operadores de comparación ──────────────────────────────
    OP_IGUAL       = auto()   # ==
    OP_DIFERENTE   = auto()   # !=
    OP_MAYOR       = auto()   # >
    OP_MENOR       = auto()   # <
    OP_MAYOR_IGUAL = auto()   # >=
    OP_MENOR_IGUAL = auto()   # <=

    # ── Operadores lógicos ─────────────────────────────────────
    OP_Y   = auto()   # &&  o  Y
    OP_O   = auto()   # ||  o  O
    OP_NO  = auto()   # !   o  No

    # ── Asignación ─────────────────────────────────────────────
    ASIGNACION = auto()   # =

    # ── Delimitadores / puntuación ─────────────────────────────
    PUNTO_COMA      = auto()   # ;
    COMA            = auto()   # ,
    PAREN_ABRE      = auto()   # (
    PAREN_CIERRA    = auto()   # )
    CORCHETE_ABRE   = auto()   # [
    CORCHETE_CIERRA = auto()   # ]
    LLAVE_ABRE      = auto()   # {
    LLAVE_CIERRA    = auto()   # }
    PUNTO           = auto()   # .

    # ── Especiales ─────────────────────────────────────────────
    EOF     = auto()   # Fin de línea / archivo
    ERROR   = auto()   # Carácter no reconocido
    COMENTARIO = auto()  # // comentario (ignorado por el parser)
