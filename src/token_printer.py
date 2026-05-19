"""
token_printer.py
════════════════
Utilidad para imprimir tablas de tokens con formato bonito.
Se usa desde main.py y puede importarse en otros módulos.
"""

from typing import List
from src.costoken import Token
from src.token_types import TokenType


# Colores ANSI (funcionan en terminales modernas)
VERDE   = "\033[92m"
ROJO    = "\033[91m"
AMARILLO= "\033[93m"
CYAN    = "\033[96m"
GRIS    = "\033[90m"
RESET   = "\033[0m"
NEGRITA = "\033[1m"


def imprimir_tabla(tokens: List[Token], fuente: str = "") -> None:
    """
    Imprime una tabla con todos los tokens de una línea.

    Ejemplo de salida:
    ┌─────────────────────────┬──────────────────────┬────────┐
    │ VALOR                   │ TIPO                 │ POS    │
    ├─────────────────────────┼──────────────────────┼────────┤
    │ num1                    │ IDENTIFICADOR        │ 1:0    │
    │ Entero                  │ TIPO_ENTERO          │ 1:5    │
    │ ;                       │ PUNTO_COMA           │ 1:11   │
    └─────────────────────────┴──────────────────────┴────────┘
    """
    if not tokens:
        print("  (sin tokens)")
        return

    # Filtrar EOF para no mostrarlo en la tabla (es interno)
    visibles = [t for t in tokens if t.tipo != TokenType.EOF]
    if not visibles:
        print("  (sin tokens visibles)")
        return

    # Calcular anchos de columna
    w_valor = max(len("VALOR"), max(len(repr(t.valor)) for t in visibles))
    w_tipo  = max(len("TIPO"),  max(len(t.tipo.name)   for t in visibles))
    w_valor = min(w_valor, 35)  # límite para pantallas pequeñas
    w_tipo  = min(w_tipo,  25)

    sep_top  = f"  ┌{'─'*(w_valor+2)}┬{'─'*(w_tipo+2)}┬{'─'*8}┐"
    sep_head = f"  ├{'─'*(w_valor+2)}┼{'─'*(w_tipo+2)}┼{'─'*8}┤"
    sep_bot  = f"  └{'─'*(w_valor+2)}┴{'─'*(w_tipo+2)}┴{'─'*8}┘"

    print(sep_top)
    print(f"  │ {NEGRITA}{'VALOR':<{w_valor}}{RESET} │ "
          f"{NEGRITA}{'TIPO':<{w_tipo}}{RESET} │ {'POS':<6} │")
    print(sep_head)

    for t in visibles:
        color = _color_por_tipo(t.tipo)
        val   = repr(t.valor)[:w_valor]
        tipo  = t.tipo.name[:w_tipo]
        pos   = f"{t.linea}:{t.columna}"
        print(f"  │ {color}{val:<{w_valor}}{RESET} │ "
              f"{color}{tipo:<{w_tipo}}{RESET} │ {pos:<6} │")

    print(sep_bot)
    print(f"  Total: {len(visibles)} token(s)\n")


def _color_por_tipo(tipo: TokenType) -> str:
    """Asigna un color ANSI según la categoría del token."""
    if tipo in (TokenType.TIPO_ENTERO, TokenType.TIPO_REAL,
                TokenType.TIPO_TEXTO, TokenType.TIPO_LOGICO):
        return CYAN

    if tipo in (TokenType.CAPTURA_TEXTO, TokenType.CAPTURA_ENTERO,
                TokenType.CAPTURA_REAL, TokenType.CAPTURA_LOGICO,
                TokenType.MENSAJE_TEXTO):
        return VERDE

    if tipo in (TokenType.LITERAL_ENTERO, TokenType.LITERAL_REAL,
                TokenType.LITERAL_TEXTO, TokenType.LITERAL_LOGICO):
        return AMARILLO

    if tipo == TokenType.ERROR:
        return ROJO

    if tipo == TokenType.COMENTARIO:
        return GRIS

    return RESET
