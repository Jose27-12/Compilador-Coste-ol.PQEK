"""
test_parser.py
══════════════
Pruebas unitarias del Parser COSTEÑOL.

Ejecutar:
    python tests/test_parser.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.lexer  import Lexer
from src.parser import Parser
from src.error_handler import ErrorHandler
from src.token_types   import TokenType
from src.ast_nodes import (
    NodoDeclaracion, NodoAsignacion, NodoCaptura, NodoMensaje,
    NodoBinario, NodoLiteral, NodoIdentificador, NodoSi,
    NodoMientras, NodoPara, NodoUnario,
)


def parse(fuente: str):
    eh = ErrorHandler()
    tokens = Lexer(fuente, eh).tokenizar()
    ast = Parser(tokens, eh).analizar()
    return ast, eh


def primera(fuente):
    ast, eh = parse(fuente)
    return ast.sentencias[0] if ast.sentencias else None, eh


# ── Declaraciones ──────────────────────────────────────────────────────────────

def test_decl_entero():
    nodo, eh = primera("num1 Entero;")
    assert isinstance(nodo, NodoDeclaracion)
    assert nodo.nombre.valor == "num1"
    assert nodo.tipo.tipo == TokenType.TIPO_ENTERO
    assert not eh.hay_errores()

def test_decl_texto():
    nodo, eh = primera("nombre Texto;")
    assert isinstance(nodo, NodoDeclaracion)
    assert nodo.tipo.tipo == TokenType.TIPO_TEXTO

def test_decl_real():
    nodo, eh = primera("n1 Real;")
    assert isinstance(nodo, NodoDeclaracion)
    assert nodo.tipo.tipo == TokenType.TIPO_REAL

def test_decl_logico():
    nodo, eh = primera("asis Logico;")
    assert isinstance(nodo, NodoDeclaracion)
    assert nodo.tipo.tipo == TokenType.TIPO_LOGICO

# ── Error: tipo en minúscula ───────────────────────────────────────────────────

def test_decl_tipo_minuscula_genera_error():
    """'entero' en minúscula NO es tipo → debe generar error sintáctico."""
    nodo, eh = primera("num1 entero;")
    assert eh.hay_errores(), "Debería haber error: 'entero' no es tipo válido"

# ── Error: sin punto y coma ────────────────────────────────────────────────────

def test_decl_sin_punto_coma():
    nodo, eh = primera("num1 Entero")
    assert eh.hay_errores(), "Debería haber error: falta ';'"

# ── Capturas ───────────────────────────────────────────────────────────────────

def test_captura_texto():
    nodo, eh = primera("nombre= Captura.Texto();")
    assert isinstance(nodo, NodoCaptura)
    assert nodo.nombre.valor == "nombre"
    assert nodo.comando.tipo == TokenType.CAPTURA_TEXTO
    assert not eh.hay_errores()

def test_captura_entero():
    nodo, eh = primera("n1= Captura.Entero();")
    assert isinstance(nodo, NodoCaptura)
    assert nodo.comando.tipo == TokenType.CAPTURA_ENTERO

def test_captura_real():
    nodo, eh = primera("x= Captura.Real();")
    assert isinstance(nodo, NodoCaptura)
    assert nodo.comando.tipo == TokenType.CAPTURA_REAL

def test_captura_logico():
    nodo, eh = primera("b= Captura.Logico();")
    assert isinstance(nodo, NodoCaptura)
    assert nodo.comando.tipo == TokenType.CAPTURA_LOGICO

# ── Asignaciones ───────────────────────────────────────────────────────────────

def test_asig_simple():
    nodo, eh = primera("A=b;")
    assert isinstance(nodo, NodoAsignacion)
    assert nodo.nombre.valor == "A"
    assert isinstance(nodo.expresion, NodoIdentificador)
    assert not eh.hay_errores()

def test_asig_literal_texto():
    nodo, eh = primera('nombre="Alejandra";')
    assert isinstance(nodo, NodoAsignacion)
    assert isinstance(nodo.expresion, NodoLiteral)

def test_asig_literal_real():
    nodo, eh = primera("pi=3.1416;")
    assert isinstance(nodo, NodoAsignacion)
    expr = nodo.expresion
    assert isinstance(expr, NodoLiteral)
    assert expr.token.tipo == TokenType.LITERAL_REAL

def test_asig_expresion_binaria():
    nodo, eh = primera("suma=num1+num2;")
    assert isinstance(nodo, NodoAsignacion)
    assert isinstance(nodo.expresion, NodoBinario)
    assert not eh.hay_errores()

def test_asig_expresion_con_parentesis():
    nodo, eh = primera("suma=num1+(num2*num3);")
    assert isinstance(nodo, NodoAsignacion)
    expr = nodo.expresion
    assert isinstance(expr, NodoBinario)
    assert isinstance(expr.derecha, NodoBinario)  # (num2*num3)
    assert not eh.hay_errores()

# ── Mensaje ────────────────────────────────────────────────────────────────────

def test_mensaje():
    nodo, eh = primera('Mensaje.Texto("Hola mundo");')
    assert isinstance(nodo, NodoMensaje)
    assert not eh.hay_errores()

# ── Si / Sino ──────────────────────────────────────────────────────────────────

def test_si_simple():
    fuente = 'Si (x>0) { Mensaje.Texto("ok"); }'
    nodo, eh = primera(fuente)
    assert isinstance(nodo, NodoSi)
    assert nodo.bloque_sino is None
    assert not eh.hay_errores()

def test_si_sino():
    fuente = 'Si (x>0) { Mensaje.Texto("pos"); } Sino { Mensaje.Texto("neg"); }'
    nodo, eh = primera(fuente)
    assert isinstance(nodo, NodoSi)
    assert nodo.bloque_sino is not None
    assert not eh.hay_errores()

# ── Mientras ───────────────────────────────────────────────────────────────────

def test_mientras():
    fuente = 'Mientras (i<10) { i=i+1; }'
    nodo, eh = primera(fuente)
    assert isinstance(nodo, NodoMientras)
    assert not eh.hay_errores()

# ── Para ───────────────────────────────────────────────────────────────────────

def test_para():
    fuente = 'Para (i=0; i<10; i=i+1) { Mensaje.Texto("x"); }'
    nodo, eh = primera(fuente)
    assert isinstance(nodo, NodoPara)
    assert not eh.hay_errores()

# ── Programa completo ──────────────────────────────────────────────────────────

def test_programa_multiple_sentencias():
    fuente = "num1 Entero;\nnum1= Captura.Entero();\nMensaje.Texto(\"ok\");"
    eh = ErrorHandler()
    todos = []
    from src.costoken import Token
    for i, linea in enumerate(fuente.splitlines(), 1):
        toks = Lexer(linea, eh, i).tokenizar()
        todos.extend(t for t in toks if t.tipo != TokenType.EOF)
    todos.append(Token(TokenType.EOF, '', 0, 0))
    ast = Parser(todos, eh).analizar()
    assert len(ast.sentencias) == 3
    assert not eh.hay_errores()


# ── Corrida manual ─────────────────────────────────────────────────────────────

if __name__ == '__main__':
    pruebas = [
        test_decl_entero, test_decl_texto, test_decl_real, test_decl_logico,
        test_decl_tipo_minuscula_genera_error, test_decl_sin_punto_coma,
        test_captura_texto, test_captura_entero, test_captura_real, test_captura_logico,
        test_asig_simple, test_asig_literal_texto, test_asig_literal_real,
        test_asig_expresion_binaria, test_asig_expresion_con_parentesis,
        test_mensaje,
        test_si_simple, test_si_sino,
        test_mientras,
        test_para,
        test_programa_multiple_sentencias,
    ]

    ok = fail = 0
    for p in pruebas:
        try:
            p()
            print(f"  ✅ {p.__name__}")
            ok += 1
        except AssertionError as e:
            print(f"  ❌ {p.__name__}: {e}")
            fail += 1
        except Exception as e:
            print(f"  💥 {p.__name__}: {type(e).__name__}: {e}")
            fail += 1

    print(f"\n  Resultado: {ok}/{ok+fail} pruebas pasaron.")
