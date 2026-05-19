"""
ast_nodes.py
════════════
Nodos del Árbol de Sintaxis Abstracta (AST) del compilador COSTEÑOL.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from src.costoken import Token


class NodoAST:
    """Clase base de todos los nodos del AST."""
    pass


@dataclass
class NodoPrograma(NodoAST):
    sentencias: List[NodoAST] = field(default_factory=list)
    def __repr__(self): return f"Programa({len(self.sentencias)} sentencias)"


@dataclass
class NodoDeclaracion(NodoAST):
    """num1 Entero;"""
    nombre: Token
    tipo: Token
    def __repr__(self): return f"Declaracion({self.nombre.valor} : {self.tipo.valor})"


@dataclass
class NodoAsignacion(NodoAST):
    """suma = num1 + (num2 * num3);"""
    nombre: Token
    expresion: NodoAST
    def __repr__(self): return f"Asignacion({self.nombre.valor} = {self.expresion})"


@dataclass
class NodoCaptura(NodoAST):
    """nombre= Captura.Texto();"""
    nombre: Token
    comando: Token
    def __repr__(self): return f"Captura({self.nombre.valor} = {self.comando.valor})"


@dataclass
class NodoMensaje(NodoAST):
    """Mensaje.Texto("Hola mundo");"""
    token: Token
    def __repr__(self): return f"Mensaje({self.token.valor})"


@dataclass
class NodoBloque(NodoAST):
    """Bloque { sentencias }"""
    sentencias: List[NodoAST] = field(default_factory=list)
    def __repr__(self): return f"Bloque({len(self.sentencias)} sentencias)"


@dataclass
class NodoSi(NodoAST):
    """Si (condicion) { ... } Sino { ... }"""
    condicion: NodoAST
    bloque_si: NodoBloque
    bloque_sino: Optional[NodoBloque] = None
    def __repr__(self):
        sino = " Sino(...)" if self.bloque_sino else ""
        return f"Si({self.condicion}){sino}"


@dataclass
class NodoMientras(NodoAST):
    """Mientras (condicion) { ... }"""
    condicion: NodoAST
    bloque: NodoBloque
    def __repr__(self): return f"Mientras({self.condicion})"


@dataclass
class NodoPara(NodoAST):
    """Para (i=0; i<10; i=i+1) { ... }"""
    inicio: NodoAST
    condicion: NodoAST
    incremento: NodoAST
    bloque: NodoBloque
    def __repr__(self): return f"Para({self.inicio} ; {self.condicion} ; {self.incremento})"


@dataclass
class NodoBinario(NodoAST):
    """izquierda OP derecha"""
    izquierda: NodoAST
    operador: Token
    derecha: NodoAST
    def __repr__(self): return f"({self.izquierda} {self.operador.valor} {self.derecha})"


@dataclass
class NodoUnario(NodoAST):
    """-x  o  No condicion"""
    operador: Token
    operando: NodoAST
    def __repr__(self): return f"({self.operador.valor}{self.operando})"


@dataclass
class NodoLiteral(NodoAST):
    """42, 3.14, "hola", Verdadero"""
    token: Token
    def __repr__(self): return f"Literal({self.token.valor})"


@dataclass
class NodoIdentificador(NodoAST):
    """nombre, num1, suma"""
    token: Token
    def __repr__(self): return f"Id({self.token.valor})"
