"""
test_lexer.py
═════════════
Pruebas unitarias del Lexer COSTEÑOL.

Ejecutar:
    python -m pytest tests/test_lexer.py -v
  o bien:
    python tests/test_lexer.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.lexer import Lexer
from src.token_types import TokenType
from src.error_handler import ErrorHandler


def make_tokens(fuente: str):
    eh = ErrorHandler()
    return Lexer(fuente, eh).tokenizar(), eh


# ── Declaraciones ──────────────────────────────────────────────────────────────

def test_declaracion_entero():
    tokens, eh = make_tokens("num1 Entero;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.IDENTIFICADOR in tipos
    assert TokenType.TIPO_ENTERO   in tipos
    assert TokenType.PUNTO_COMA    in tipos
    assert not eh.hay_errores(), eh.obtener_errores()

def test_declaracion_texto():
    tokens, eh = make_tokens("nombre Texto;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.TIPO_TEXTO in tipos
    assert not eh.hay_errores()

def test_declaracion_real():
    tokens, eh = make_tokens("n1 Real;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.TIPO_REAL in tipos

def test_declaracion_logico():
    tokens, eh = make_tokens("asis Logico;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.TIPO_LOGICO in tipos

# ── Captura ────────────────────────────────────────────────────────────────────

def test_captura_texto():
    tokens, eh = make_tokens("nombre= Captura.Texto();")
    tipos = [t.tipo for t in tokens]
    assert TokenType.CAPTURA_TEXTO in tipos
    assert not eh.hay_errores()

def test_captura_entero():
    tokens, eh = make_tokens("n1= Captura.Entero();")
    tipos = [t.tipo for t in tokens]
    assert TokenType.CAPTURA_ENTERO in tipos

def test_captura_real():
    tokens, eh = make_tokens("num1= Captura.Real();")
    tipos = [t.tipo for t in tokens]
    assert TokenType.CAPTURA_REAL in tipos

def test_captura_logico():
    tokens, eh = make_tokens("asis=Captura.Logico();")
    tipos = [t.tipo for t in tokens]
    assert TokenType.CAPTURA_LOGICO in tipos

# ── Asignación ─────────────────────────────────────────────────────────────────

def test_asignacion_simple():
    tokens, eh = make_tokens("A=b;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.ASIGNACION    in tipos
    assert TokenType.IDENTIFICADOR in tipos

def test_asignacion_literal_texto():
    tokens, eh = make_tokens('nombre="Alejandra";')
    tipos = [t.tipo for t in tokens]
    assert TokenType.LITERAL_TEXTO in tipos

def test_asignacion_real():
    tokens, eh = make_tokens("pi=3.1416;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.LITERAL_REAL in tipos

def test_asignacion_expresion():
    tokens, eh = make_tokens("suma=num1+(num2*num3);")
    tipos = [t.tipo for t in tokens]
    assert TokenType.OP_SUMA in tipos
    assert TokenType.OP_MULT in tipos
    assert TokenType.PAREN_ABRE in tipos

# ── Mensaje ────────────────────────────────────────────────────────────────────

def test_mensaje_texto():
    tokens, eh = make_tokens('Mensaje.Texto("Esto es una prueba");')
    tipos = [t.tipo for t in tokens]
    assert TokenType.MENSAJE_TEXTO in tipos

def test_mensaje_texto_vacio():
    tokens, eh = make_tokens('Mensaje.Texto("");')
    tipos = [t.tipo for t in tokens]
    assert TokenType.MENSAJE_TEXTO in tipos

# ── Literales ──────────────────────────────────────────────────────────────────

def test_literal_verdadero():
    tokens, eh = make_tokens("asis=Verdadero;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.LITERAL_LOGICO in tipos

def test_literal_falso():
    tokens, eh = make_tokens("asis=Falso;")
    tipos = [t.tipo for t in tokens]
    assert TokenType.LITERAL_LOGICO in tipos

# ── Comentarios ────────────────────────────────────────────────────────────────

def test_comentario():
    tokens, eh = make_tokens("// esto es un comentario")
    tipos = [t.tipo for t in tokens]
    assert TokenType.COMENTARIO in tipos
    assert not eh.hay_errores()

# ── Errores ────────────────────────────────────────────────────────────────────

def test_caracter_invalido():
    tokens, eh = make_tokens("num1 @ Entero;")
    assert eh.hay_errores()
    assert any(t.tipo == TokenType.ERROR for t in tokens)


# ── Corrida manual ─────────────────────────────────────────────────────────────

if __name__ == '__main__':
    pruebas = [
        test_declaracion_entero,
        test_declaracion_texto,
        test_declaracion_real,
        test_declaracion_logico,
        test_captura_texto,
        test_captura_entero,
        test_captura_real,
        test_captura_logico,
        test_asignacion_simple,
        test_asignacion_literal_texto,
        test_asignacion_real,
        test_asignacion_expresion,
        test_mensaje_texto,
        test_mensaje_texto_vacio,
        test_literal_verdadero,
        test_literal_falso,
        test_comentario,
        test_caracter_invalido,
    ]

    ok = 0
    fail = 0
    for prueba in pruebas:
        try:
            prueba()
            print(f"  ✅ {prueba.__name__}")
            ok += 1
        except AssertionError as e:
            print(f"  ❌ {prueba.__name__}: {e}")
            fail += 1
        except Exception as e:
            print(f"  💥 {prueba.__name__}: {type(e).__name__}: {e}")
            fail += 1

    print(f"\n  Resultado: {ok}/{ok+fail} pruebas pasaron.")
