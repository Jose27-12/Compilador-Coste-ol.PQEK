"""
parser.py
═════════
Analizador Sintáctico (Parser) del compilador COSTEÑOL.
Usa descenso recursivo para construir el AST a partir de los tokens del Lexer.

Gramática implementada:
  programa        → sentencia* EOF
  sentencia       → declaracion | captura | asignacion | mensaje
                  | si | mientras | para | comentario
  declaracion     → IDENTIFICADOR TIPO_DATO ;
  captura         → IDENTIFICADOR = CAPTURA_X ;
  asignacion      → IDENTIFICADOR = expresion ;
  mensaje         → MENSAJE_TEXTO ;
  si              → Si ( condicion ) bloque ( Sino bloque )?
  mientras        → Mientras ( condicion ) bloque
  para            → Para ( asig_simple ; condicion ; asig_simple ) bloque
  bloque          → { sentencia* }
  condicion       → expresion OP_CMP expresion
  expresion       → termino ( (+|-) termino )*
  termino         → factor  ( (*|/|%) factor )*
  factor          → LITERAL | IDENTIFICADOR | ( expresion ) | - factor
"""

from typing import List, Optional

from src.costoken import Token
from src.token_types import TokenType
from src.error_handler import ErrorHandler
from src.ast_nodes import (
    NodoAST, NodoPrograma, NodoDeclaracion, NodoAsignacion,
    NodoCaptura, NodoMensaje, NodoBloque, NodoSi, NodoMientras,
    NodoPara, NodoBinario, NodoUnario, NodoLiteral, NodoIdentificador,
)

# Tipos de dato válidos
TIPOS_DATO = {TokenType.TIPO_ENTERO, TokenType.TIPO_REAL,
              TokenType.TIPO_TEXTO,  TokenType.TIPO_LOGICO}

# Comandos de captura
CAPTURAS = {TokenType.CAPTURA_TEXTO, TokenType.CAPTURA_ENTERO,
            TokenType.CAPTURA_REAL,  TokenType.CAPTURA_LOGICO}

# Operadores de comparación
OPS_CMP = {TokenType.OP_IGUAL, TokenType.OP_DIFERENTE,
           TokenType.OP_MAYOR, TokenType.OP_MENOR,
           TokenType.OP_MAYOR_IGUAL, TokenType.OP_MENOR_IGUAL}

# Operadores aritméticos de suma/resta
OPS_SUMA = {TokenType.OP_SUMA, TokenType.OP_RESTA}

# Operadores aritméticos de mult/div/mod
OPS_MULT = {TokenType.OP_MULT, TokenType.OP_DIV, TokenType.OP_MOD}


class Parser:
    """
    Recibe la lista de tokens del Lexer y construye el AST.
    Los errores se acumulan en el ErrorHandler sin detener el análisis
    (modo pánico: avanza hasta encontrar ';' o '}' para resincronizar).
    """

    def __init__(self, tokens: List[Token], error_handler: ErrorHandler):
        # Filtrar comentarios: el parser no los necesita
        self.tokens = [t for t in tokens if t.tipo != TokenType.COMENTARIO]
        self.error_handler = error_handler
        self.pos = 0

    # ══════════════════════════════════════════════════════════════════════════
    # API pública
    # ══════════════════════════════════════════════════════════════════════════

    def analizar(self) -> NodoPrograma:
        """Punto de entrada. Retorna el AST completo."""
        programa = NodoPrograma()
        while not self._es(TokenType.EOF):
            nodo = self._sentencia()
            if nodo:
                programa.sentencias.append(nodo)
        return programa

    # ══════════════════════════════════════════════════════════════════════════
    # Sentencias
    # ══════════════════════════════════════════════════════════════════════════

    def _sentencia(self) -> Optional[NodoAST]:
        """Detecta qué tipo de sentencia viene y la delega."""
        tok = self._actual()

        # Comentario suelto (ya filtrado, pero por si acaso)
        if tok.tipo == TokenType.COMENTARIO:
            self._avanzar()
            return None

        # Mensaje.Texto(...)
        if tok.tipo == TokenType.MENSAJE_TEXTO:
            return self._sentencia_mensaje()

        # Si (...)
        if tok.tipo == TokenType.KW_SI:
            return self._sentencia_si()

        # Mientras (...)
        if tok.tipo == TokenType.KW_MIENTRAS:
            return self._sentencia_mientras()

        # Para (...)
        if tok.tipo == TokenType.KW_PARA:
            return self._sentencia_para()

        # Bloque suelto { ... }
        if tok.tipo == TokenType.LLAVE_ABRE:
            return self._bloque()

        # IDENTIFICADOR → puede ser declaración, captura o asignación
        if tok.tipo == TokenType.IDENTIFICADOR:
            return self._sentencia_identificador()

        # Token inesperado
        self._error(f"Sentencia inesperada: '{tok.valor}'")
        self._sincronizar()
        return None

    def _sentencia_identificador(self) -> Optional[NodoAST]:
        """
        Decide entre declaración, captura o asignación mirando el token siguiente.
          IDENT TIPO_DATO ;        → declaración
          IDENT = CAPTURA_X ;     → captura
          IDENT = expresion ;     → asignación
        """
        nombre = self._avanzar()   # consume IDENTIFICADOR
        sig = self._actual()

        # ── Declaración: nombre Entero;
        if sig.tipo in TIPOS_DATO:
            tipo = self._avanzar()
            # Validar case-sensitive: el lexer ya distingue, pero podemos
            # emitir un aviso claro si falta ;
            self._consumir(TokenType.PUNTO_COMA,
                           f"Se esperaba ';' al final de la declaración de '{nombre.valor}'")
            return NodoDeclaracion(nombre, tipo)

        # ── Asignación / Captura: nombre = ...
        if sig.tipo == TokenType.ASIGNACION:
            self._avanzar()  # consume =
            der = self._actual()

            # Captura: nombre = Captura.Texto();
            if der.tipo in CAPTURAS:
                cmd = self._avanzar()
                self._consumir(TokenType.PUNTO_COMA,
                               f"Se esperaba ';' después de '{cmd.valor}'")
                return NodoCaptura(nombre, cmd)

            # Asignación con expresión
            expr = self._expresion()
            self._consumir(TokenType.PUNTO_COMA,
                           f"Se esperaba ';' al final de la asignación de '{nombre.valor}'")
            return NodoAsignacion(nombre, expr)

        self._error(
            f"Después de '{nombre.valor}' se esperaba un tipo de dato o '=', "
            f"pero se encontró '{sig.valor}'"
        )
        self._sincronizar()
        return None

    def _sentencia_mensaje(self) -> NodoMensaje:
        """Mensaje.Texto("...") ;"""
        tok = self._avanzar()   # consume MENSAJE_TEXTO
        self._consumir(TokenType.PUNTO_COMA,
                       "Se esperaba ';' después de Mensaje.Texto(...)")
        return NodoMensaje(tok)

    def _sentencia_si(self) -> Optional[NodoSi]:
        """Si ( condicion ) bloque ( Sino bloque )?"""
        self._avanzar()  # consume 'Si'
        self._consumir(TokenType.PAREN_ABRE, "Se esperaba '(' después de 'Si'")
        condicion = self._condicion()
        self._consumir(TokenType.PAREN_CIERRA, "Se esperaba ')' después de la condición del 'Si'")
        bloque_si = self._bloque()

        bloque_sino = None
        if self._es(TokenType.KW_SINO):
            self._avanzar()  # consume 'Sino'
            bloque_sino = self._bloque()

        return NodoSi(condicion, bloque_si, bloque_sino)

    def _sentencia_mientras(self) -> Optional[NodoMientras]:
        """Mientras ( condicion ) bloque"""
        self._avanzar()  # consume 'Mientras'
        self._consumir(TokenType.PAREN_ABRE, "Se esperaba '(' después de 'Mientras'")
        condicion = self._condicion()
        self._consumir(TokenType.PAREN_CIERRA, "Se esperaba ')' después de la condición")
        bloque = self._bloque()
        return NodoMientras(condicion, bloque)

    def _sentencia_para(self) -> Optional[NodoPara]:
        """Para ( IDENT=expr ; condicion ; IDENT=expr ) bloque"""
        self._avanzar()  # consume 'Para'
        self._consumir(TokenType.PAREN_ABRE, "Se esperaba '(' después de 'Para'")

        # Inicio: i=0
        if not self._es(TokenType.IDENTIFICADOR):
            self._error("Se esperaba una asignación inicial en 'Para'")
            self._sincronizar()
            return None
        inicio = self._asignacion_simple()
        self._consumir(TokenType.PUNTO_COMA, "Se esperaba ';' después del inicio del 'Para'")

        # Condición: i<10
        condicion = self._condicion()
        self._consumir(TokenType.PUNTO_COMA, "Se esperaba ';' después de la condición del 'Para'")

        # Incremento: i=i+1
        if not self._es(TokenType.IDENTIFICADOR):
            self._error("Se esperaba una asignación de incremento en 'Para'")
            self._sincronizar()
            return None
        incremento = self._asignacion_simple()

        self._consumir(TokenType.PAREN_CIERRA, "Se esperaba ')' para cerrar el 'Para'")
        bloque = self._bloque()
        return NodoPara(inicio, condicion, incremento, bloque)

    def _asignacion_simple(self) -> NodoAsignacion:
        """IDENT = expresion  (sin consumir ';')"""
        nombre = self._avanzar()
        self._consumir(TokenType.ASIGNACION, f"Se esperaba '=' después de '{nombre.valor}'")
        expr = self._expresion()
        return NodoAsignacion(nombre, expr)

    def _bloque(self) -> NodoBloque:
        """{ sentencia* }"""
        self._consumir(TokenType.LLAVE_ABRE, "Se esperaba '{' para abrir el bloque")
        bloque = NodoBloque()
        while not self._es(TokenType.LLAVE_CIERRA) and not self._es(TokenType.EOF):
            nodo = self._sentencia()
            if nodo:
                bloque.sentencias.append(nodo)
        self._consumir(TokenType.LLAVE_CIERRA, "Se esperaba '}' para cerrar el bloque")
        return bloque

    # ══════════════════════════════════════════════════════════════════════════
    # Expresiones (precedencia: comparación > suma > multiplicación > factor)
    # ══════════════════════════════════════════════════════════════════════════

    def _condicion(self) -> NodoAST:
        """expresion OP_CMP expresion"""
        izq = self._expresion()
        if self._actual().tipo in OPS_CMP:
            op = self._avanzar()
            der = self._expresion()
            return NodoBinario(izq, op, der)
        # Si no hay operador de comparación, se acepta la expresión sola
        # (útil para condiciones booleanas directas: Si (asis) { ... })
        return izq

    def _expresion(self) -> NodoAST:
        """termino ( (+|-) termino )*"""
        nodo = self._termino()
        while self._actual().tipo in OPS_SUMA:
            op = self._avanzar()
            der = self._termino()
            nodo = NodoBinario(nodo, op, der)
        return nodo

    def _termino(self) -> NodoAST:
        """factor ( (*|/|%) factor )*"""
        nodo = self._factor()
        while self._actual().tipo in OPS_MULT:
            op = self._avanzar()
            der = self._factor()
            nodo = NodoBinario(nodo, op, der)
        return nodo

    def _factor(self) -> NodoAST:
        """LITERAL | IDENTIFICADOR | ( expresion ) | - factor"""
        tok = self._actual()

        # Negación unaria
        if tok.tipo == TokenType.OP_RESTA:
            op = self._avanzar()
            return NodoUnario(op, self._factor())

        # Literal numérico, texto, lógico
        if tok.tipo in (TokenType.LITERAL_ENTERO, TokenType.LITERAL_REAL,
                        TokenType.LITERAL_TEXTO,  TokenType.LITERAL_LOGICO):
            return NodoLiteral(self._avanzar())

        # Identificador (variable)
        if tok.tipo == TokenType.IDENTIFICADOR:
            return NodoIdentificador(self._avanzar())

        # Expresión agrupada
        if tok.tipo == TokenType.PAREN_ABRE:
            self._avanzar()  # (
            expr = self._expresion()
            self._consumir(TokenType.PAREN_CIERRA, "Se esperaba ')' para cerrar la expresión")
            return expr

        # Error: token no válido en expresión
        self._error(f"Se esperaba un valor o expresión, pero se encontró '{tok.valor}'")
        self._avanzar()   # consumir para no quedar en bucle
        return NodoLiteral(tok)   # nodo ficticio para continuar

    # ══════════════════════════════════════════════════════════════════════════
    # Helpers
    # ══════════════════════════════════════════════════════════════════════════

    def _actual(self) -> Token:
        return self.tokens[self.pos]

    def _avanzar(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.tipo != TokenType.EOF:
            self.pos += 1
        return tok

    def _es(self, tipo: TokenType) -> bool:
        return self._actual().tipo == tipo

    def _consumir(self, tipo: TokenType, mensaje: str) -> Optional[Token]:
        """Consume el token esperado o registra un error."""
        if self._actual().tipo == tipo:
            return self._avanzar()
        tok = self._actual()
        self._error(mensaje + f" (se encontró '{tok.valor}')")
        return None

    def _error(self, mensaje: str) -> None:
        tok = self._actual()
        self.error_handler.agregar_error_sintactico(tok.linea, tok.columna, mensaje)

    def _sincronizar(self) -> None:
        """
        Modo pánico: avanza hasta encontrar ';' o '}' para intentar
        continuar el análisis después de un error.
        """
        while not self._es(TokenType.EOF):
            if self._actual().tipo in (TokenType.PUNTO_COMA, TokenType.LLAVE_CIERRA):
                self._avanzar()
                return
            self._avanzar()
