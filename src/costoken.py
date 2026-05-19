"""
token.py
════════
Clase Token: unidad mínima de información que produce el Lexer.

Cada token guarda:
  - tipo   : TokenType  → categoría semántica
  - valor  : str        → texto original del código fuente
  - linea  : int        → número de línea (para mensajes de error)
  - columna: int        → posición dentro de la línea
"""

from dataclasses import dataclass
from src.token_types import TokenType


@dataclass
class Token:
    tipo: TokenType
    valor: str
    linea: int = 0
    columna: int = 0

    def __str__(self) -> str:
        return (
            f"Token({self.tipo.name}, "
            f"val={repr(self.valor)}, "
            f"pos={self.linea}:{self.columna})"
        )

    def __repr__(self) -> str:
        return self.__str__()

    def es_tipo_dato(self) -> bool:
        """Retorna True si el token declara un tipo de variable."""
        return self.tipo in (
            TokenType.TIPO_ENTERO,
            TokenType.TIPO_REAL,
            TokenType.TIPO_TEXTO,
            TokenType.TIPO_LOGICO,
        )

    def es_literal(self) -> bool:
        """Retorna True si el token es un valor literal."""
        return self.tipo in (
            TokenType.LITERAL_ENTERO,
            TokenType.LITERAL_REAL,
            TokenType.LITERAL_TEXTO,
            TokenType.LITERAL_LOGICO,
        )

    def es_operador(self) -> bool:
        """Retorna True si el token es un operador aritmético o lógico."""
        return self.tipo in (
            TokenType.OP_SUMA,
            TokenType.OP_RESTA,
            TokenType.OP_MULT,
            TokenType.OP_DIV,
            TokenType.OP_MOD,
            TokenType.OP_IGUAL,
            TokenType.OP_DIFERENTE,
            TokenType.OP_MAYOR,
            TokenType.OP_MENOR,
            TokenType.OP_MAYOR_IGUAL,
            TokenType.OP_MENOR_IGUAL,
            TokenType.OP_Y,
            TokenType.OP_O,
            TokenType.OP_NO,
        )
