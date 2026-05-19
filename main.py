"""
╔══════════════════════════════════════════════════════════════╗
║          COMPILADOR COSTEÑOL - Punto de Entrada             ║
║                          ║
╚══════════════════════════════════════════════════════════════╝

Uso:
    python main.py                    → modo interactivo
    python main.py archivo.cos        → compilar archivo
    python main.py --demo             → ejemplos rápidos
    python main.py --ast archivo.cos  → mostrar tokens + AST
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.lexer        import Lexer
from src.parser       import Parser
from src.token_types  import TokenType
from src.error_handler import ErrorHandler
from src.token_printer import imprimir_tabla
from src.ast_printer   import AstPrinter


BANNER = """
╔══════════════════════════════════════════════════════════════╗
║          COMPILADOR COSTEÑOL  - Modo Interactivo       ║
║  Comandos: 'ast'=ver árbol  'demo'=ejemplos  'salir'=salir  ║
╚══════════════════════════════════════════════════════════════╝
"""


# ── Pipeline principal ─────────────────────────────────────────────────────────

def _lexer_tokens(fuente: str, num_linea: int = 1):
    eh = ErrorHandler()
    tokens = Lexer(fuente, eh, num_linea).tokenizar()
    return tokens, eh


def _parse_tokens(tokens, eh):
    parser = Parser(tokens, eh)
    ast = parser.analizar()
    return ast


def compilar_linea(linea: str, num_linea: int = 1, mostrar_ast: bool = True) -> None:
    print(f"\n{'─'*60}")
    print(f"  Línea {num_linea}: {linea.strip()}")
    print(f"{'─'*60}")

    tokens, eh = _lexer_tokens(linea, num_linea)

    # ── Tabla de tokens ────────────────────────────────────────
    imprimir_tabla(tokens, linea)

    if eh.hay_errores():
        eh.mostrar_errores()
        return

    # ── AST ────────────────────────────────────────────────────
    if mostrar_ast:
        ast = _parse_tokens(tokens, eh)
        if eh.hay_errores():
            eh.mostrar_errores()
        else:
            AstPrinter().imprimir_programa(ast)


def compilar_archivo(ruta: str, mostrar_ast: bool = True) -> None:
    if not os.path.exists(ruta):
        print(f"[ERROR] Archivo no encontrado: {ruta}")
        return

    print(f"\n{'═'*60}")
    print(f"  COMPILANDO: {ruta}")
    print(f"{'═'*60}")

    with open(ruta, 'r', encoding='utf-8') as f:
        contenido = f.read()

    # Pasar todo el archivo al lexer y luego al parser
    eh = ErrorHandler()
    todos_tokens = []
    for i, linea in enumerate(contenido.splitlines(), 1):
        if linea.strip() == '' or linea.strip().startswith('//'):
            continue
        tokens = Lexer(linea, eh, i).tokenizar()
        # Quitar EOF intermedio (solo dejar el del final)
        todos_tokens.extend(t for t in tokens if t.tipo != TokenType.EOF)

    # Agregar EOF final
    from src.costoken import Token
    todos_tokens.append(Token(TokenType.EOF, '', 0, 0))

    print("\n  [1] Análisis Léxico:")
    for t in todos_tokens:
        if t.tipo != TokenType.EOF:
            print(f"      {t.tipo.name:<22} {repr(t.valor)}")

    if eh.hay_errores():
        print("\n  ⚠ Errores léxicos:")
        eh.mostrar_errores()
        return

    if mostrar_ast:
        print("\n  [2] Análisis Sintáctico:")
        ast = _parse_tokens(todos_tokens, eh)
        if eh.hay_errores():
            eh.mostrar_errores()
        else:
            AstPrinter().imprimir_programa(ast)
            print("  ✅ Sintaxis correcta.\n")


def modo_interactivo() -> None:
    print(BANNER)
    mostrar_ast = True
    num = 1

    while True:
        try:
            entrada = input(f"costeñol[{num}]> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Hasta luego!]")
            break

        if entrada.lower() in ('salir', 'exit', 'quit'):
            print("[Hasta luego!]")
            break

        if entrada == '':
            continue

        if entrada.lower() == 'ast':
            mostrar_ast = not mostrar_ast
            estado = "activado" if mostrar_ast else "desactivado"
            print(f"  [AST {estado}]")
            continue

        if entrada.lower() == 'demo':
            demo()
            continue

        compilar_linea(entrada, num, mostrar_ast)
        num += 1


def demo() -> None:
    casos = [
        ("Declaraciones",       ["num1 Entero;", "nombre Texto;", "n1 Real;", "asis Logico;"]),
        ("Capturas",            ["nombre= Captura.Texto();", "num1= Captura.Entero();"]),
        ("Asignaciones",        ["A=b;", "suma=num1+(num2*num3);", 'nombre="Alejandra";', "pi=3.1416;"]),
        ("Mensaje",             ['Mensaje.Texto("Hola mundo costeño!");']),
        ("Estructura Si",       ["Si (x>0) {", "Mensaje.Texto(\"positivo\");", "}"]),
        ("Errores detectados",  ["num1 entero;", "nombre= Captura.Texto()"]),
    ]

    print("\n╔══════════════════════════════════════════════════════════════╗")
    print("║              DEMO - Compilador COSTEÑOL            ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    num = 1
    for titulo, lineas in casos:
        print(f"\n  ══ {titulo} ══")
        for linea in lineas:
            compilar_linea(linea, num, mostrar_ast=True)
            num += 1


if __name__ == '__main__':
    args = sys.argv[1:]

    if not args:
        modo_interactivo()
    elif args[0] == '--demo':
        demo()
    elif args[0] == '--ast' and len(args) > 1:
        compilar_archivo(args[1], mostrar_ast=True)
    elif args[0] == '--help':
        print(__doc__)
    else:
        compilar_archivo(args[0], mostrar_ast=True)
