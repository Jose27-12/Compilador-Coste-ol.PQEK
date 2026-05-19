"""
lexer.py
════════
Analizador Léxico (Lexer / Scanner) del compilador COSTEÑOL.

Responsabilidad:
  Recibe una cadena de texto (una línea de código COSTEÑOL)
  y la descompone en una lista de Tokens de izquierda a derecha.

"""

import re
from typing import List

from src.costoken import Token
from src.token_types import TokenType
from src.error_handler import ErrorHandler


# ── Palabras reservadas ────────────────────────────────────────────────────────
PALABRAS_RESERVADAS: dict[str, TokenType] = {
    # Tipos de dato
    "Entero":      TokenType.TIPO_ENTERO,
    "Real":        TokenType.TIPO_REAL,
    "Texto":       TokenType.TIPO_TEXTO,
    "Logico":      TokenType.TIPO_LOGICO,
    # Literales lógicos
    "Verdadero":   TokenType.LITERAL_LOGICO,
    "Falso":       TokenType.LITERAL_LOGICO,
    # Palabras clave de control de flujo
    "Si":          TokenType.KW_SI,
    "Sino":        TokenType.KW_SINO,
    "Mientras":    TokenType.KW_MIENTRAS,
    "Para":        TokenType.KW_PARA,
}

# ── Comandos de dos palabras (Captura.X y Mensaje.X) ──────────────────────────
COMANDOS_CAPTURA: dict[str, TokenType] = {
    "Captura.Texto":   TokenType.CAPTURA_TEXTO,
    "Captura.Entero":  TokenType.CAPTURA_ENTERO,
    "Captura.Real":    TokenType.CAPTURA_REAL,
    "Captura.Logico":  TokenType.CAPTURA_LOGICO,
}

COMANDOS_MENSAJE: dict[str, TokenType] = {
    "Mensaje.Texto":   TokenType.MENSAJE_TEXTO,
}


class Lexer:
    """
    Convierte una cadena de texto en una lista de Token.

    Uso:
        lexer = Lexer("num1 Entero;", error_handler)
        tokens = lexer.tokenizar()
    """

    def __init__(self, fuente: str, error_handler: ErrorHandler, num_linea: int = 1):
        self.fuente: str = fuente
        self.pos: int = 0
        self.linea: int = num_linea
        self.error_handler = error_handler
        self.tokens: List[Token] = []

    # ── API pública ────────────────────────────────────────────────────────────

    def tokenizar(self) -> List[Token]:
        """Punto de entrada principal. Retorna la lista completa de tokens."""
        while not self._fin():
            self._saltar_espacios()
            if self._fin():
                break

            # Comentario de una línea //
            if self._actual() == '/' and self._siguiente() == '/':
                self._leer_comentario()
                break  # El resto de la línea es comentario

            # Cadena de texto entre comillas
            if self._actual() == '"':
                self._leer_cadena()

            # Número (entero o real)
            elif self._actual().isdigit() or (
                self._actual() == '-' and self._siguiente().isdigit() and
                (not self.tokens or self.tokens[-1].tipo in (
                    TokenType.ASIGNACION, TokenType.PAREN_ABRE,
                    TokenType.OP_SUMA, TokenType.OP_RESTA))
            ):
                self._leer_numero()

            # Identificador o palabra reservada
            elif self._actual().isalpha() or self._actual() == '_':
                self._leer_identificador()

            # Operadores y símbolos
            else:
                self._leer_simbolo()

        self.tokens.append(Token(TokenType.EOF, '', self.linea, self.pos))
        return self.tokens

    # ── Lectores privados ──────────────────────────────────────────────────────

    def _leer_comentario(self) -> None:
        """Consume // hasta el final de la línea."""
        inicio = self.pos
        texto = self.fuente[self.pos:]
        self.pos = len(self.fuente)
        self._agregar(TokenType.COMENTARIO, texto, inicio)

    def _leer_cadena(self) -> None:
        """Lee una cadena delimitada por comillas dobles."""
        inicio = self.pos
        self.pos += 1  # saltar "
        while not self._fin() and self._actual() != '"':
            if self._actual() == '\\':  # escape
                self.pos += 1
            self.pos += 1

        if self._fin():
            self.error_handler.agregar_error(
                self.linea, inicio,
                "Cadena de texto no cerrada (falta '\"' al final)"
            )
            return

        self.pos += 1  # saltar " final
        valor = self.fuente[inicio:self.pos]
        self._agregar(TokenType.LITERAL_TEXTO, valor, inicio)

    def _leer_numero(self) -> None:
        """Lee un literal numérico (entero o real)."""
        inicio = self.pos

        # Signo negativo opcional
        if self._actual() == '-':
            self.pos += 1

        while not self._fin() and self._actual().isdigit():
            self.pos += 1

        # Parte decimal → Real
        if not self._fin() and self._actual() in ('.', ',') and \
                self.pos + 1 < len(self.fuente) and self.fuente[self.pos + 1].isdigit():
            self.pos += 1  # saltar . o ,
            while not self._fin() and self._actual().isdigit():
                self.pos += 1
            valor = self.fuente[inicio:self.pos].replace(',', '.')
            self._agregar(TokenType.LITERAL_REAL, valor, inicio)
        else:
            valor = self.fuente[inicio:self.pos]
            self._agregar(TokenType.LITERAL_ENTERO, valor, inicio)

    def _leer_identificador(self) -> None:
        """
        Lee un identificador o palabra reservada.
        Maneja también comandos compuestos: Captura.Texto, Mensaje.Texto, etc.
        """
        inicio = self.pos
        while not self._fin() and (self._actual().isalnum() or self._actual() == '_'):
            self.pos += 1

        palabra = self.fuente[inicio:self.pos]

        # ¿Es inicio de un comando compuesto? (Captura.X o Mensaje.X)
        if self._actual() == '.' and not self._fin():
            pos_punto = self.pos
            self.pos += 1  # saltar el punto
            inicio2 = self.pos
            while not self._fin() and (self._actual().isalnum() or self._actual() == '_'):
                self.pos += 1
            segunda = self.fuente[inicio2:self.pos]
            comando_completo = f"{palabra}.{segunda}"

            if comando_completo in COMANDOS_CAPTURA:
                # Consumir los paréntesis ()
                self._saltar_espacios()
                self._consumir_parentesis_vacios(comando_completo, inicio)
                return

            elif comando_completo in COMANDOS_MENSAJE:
                # Consumir el argumento de Mensaje.Texto("...")
                self._saltar_espacios()
                self._consumir_argumento_mensaje(inicio)
                return

            else:
                # No es un comando conocido → retroceder al punto
                # y emitir como identificador simple
                self.pos = pos_punto
                palabra = self.fuente[inicio:self.pos]

        # Palabra reservada
        if palabra in PALABRAS_RESERVADAS:
            self._agregar(PALABRAS_RESERVADAS[palabra], palabra, inicio)
        else:
            self._agregar(TokenType.IDENTIFICADOR, palabra, inicio)

    def _consumir_parentesis_vacios(self, comando: str, inicio: int) -> None:
        """Consume '()' después de un comando de Captura y emite el token."""
        if self._actual() == '(':
            self.pos += 1  # (
            self._saltar_espacios()
            if self._actual() == ')':
                self.pos += 1  # )
                tipo = COMANDOS_CAPTURA[comando]
                self._agregar(tipo, comando + "()", inicio)
            else:
                self.error_handler.agregar_error(
                    self.linea, self.pos,
                    f"Se esperaba ')' después de '{comando}('"
                )
        else:
            # Emitir igual aunque falten los paréntesis
            tipo = COMANDOS_CAPTURA[comando]
            self._agregar(tipo, comando, inicio)
            self.error_handler.agregar_error(
                self.linea, self.pos,
                f"Se esperaba '()' después de '{comando}'"
            )

    def _consumir_argumento_mensaje(self, inicio: int) -> None:
        """
        Consume Mensaje.Texto("argumento") y emite un token MENSAJE_TEXTO
        cuyo valor incluye la cadena entre comillas.
        """
        if self._actual() != '(':
            self.error_handler.agregar_error(
                self.linea, self.pos,
                "Se esperaba '(' después de 'Mensaje.Texto'"
            )
            return

        self.pos += 1  # (
        self._saltar_espacios()

        if self._actual() != '"':
            self.error_handler.agregar_error(
                self.linea, self.pos,
                "Mensaje.Texto() espera una cadena entre comillas"
            )
            return

        # Leer la cadena
        inicio_cadena = self.pos
        self.pos += 1
        while not self._fin() and self._actual() != '"':
            self.pos += 1
        if not self._fin():
            self.pos += 1  # " final

        cadena = self.fuente[inicio_cadena:self.pos]
        self._saltar_espacios()

        if self._actual() == ')':
            self.pos += 1

        valor_completo = f"Mensaje.Texto({cadena})"
        self._agregar(TokenType.MENSAJE_TEXTO, valor_completo, inicio)

    def _leer_simbolo(self) -> None:
        """Lee operadores de uno o dos caracteres y puntuación."""
        c = self._actual()
        inicio = self.pos

        # Operadores de dos caracteres
        doble = self.fuente[self.pos:self.pos + 2]
        if doble == '==':
            self.pos += 2; self._agregar(TokenType.OP_IGUAL,       '==', inicio); return
        if doble == '!=':
            self.pos += 2; self._agregar(TokenType.OP_DIFERENTE,   '!=', inicio); return
        if doble == '>=':
            self.pos += 2; self._agregar(TokenType.OP_MAYOR_IGUAL, '>=', inicio); return
        if doble == '<=':
            self.pos += 2; self._agregar(TokenType.OP_MENOR_IGUAL, '<=', inicio); return
        if doble == '&&':
            self.pos += 2; self._agregar(TokenType.OP_Y,           '&&', inicio); return
        if doble == '||':
            self.pos += 2; self._agregar(TokenType.OP_O,           '||', inicio); return

        # Operadores de un carácter
        tabla = {
            '=': TokenType.ASIGNACION,
            '+': TokenType.OP_SUMA,
            '-': TokenType.OP_RESTA,
            '*': TokenType.OP_MULT,
            '/': TokenType.OP_DIV,
            '%': TokenType.OP_MOD,
            '>': TokenType.OP_MAYOR,
            '<': TokenType.OP_MENOR,
            '!': TokenType.OP_NO,
            ';': TokenType.PUNTO_COMA,
            ',': TokenType.COMA,
            '(': TokenType.PAREN_ABRE,
            ')': TokenType.PAREN_CIERRA,
            '[': TokenType.CORCHETE_ABRE,
            ']': TokenType.CORCHETE_CIERRA,
            '{': TokenType.LLAVE_ABRE,
            '}': TokenType.LLAVE_CIERRA,
            '.': TokenType.PUNTO,
        }

        if c in tabla:
            self.pos += 1
            self._agregar(tabla[c], c, inicio)
        else:
            self.error_handler.agregar_error(
                self.linea, self.pos,
                f"Carácter no reconocido: {repr(c)}"
            )
            self.pos += 1  # consumir para no entrar en bucle infinito
            self._agregar(TokenType.ERROR, c, inicio)

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _agregar(self, tipo: TokenType, valor: str, columna: int) -> None:
        self.tokens.append(Token(tipo, valor, self.linea, columna))

    def _actual(self) -> str:
        return self.fuente[self.pos] if self.pos < len(self.fuente) else ''

    def _siguiente(self) -> str:
        return self.fuente[self.pos + 1] if self.pos + 1 < len(self.fuente) else ''

    def _fin(self) -> bool:
        return self.pos >= len(self.fuente)

    def _saltar_espacios(self) -> None:
        while not self._fin() and self._actual() in (' ', '\t', '\r'):
            self.pos += 1
