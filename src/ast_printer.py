"""
ast_printer.py
══════════════
Imprime el AST en forma de árbol visual con sangría.

Uso:
    printer = AstPrinter()
    printer.imprimir(nodo_programa)

Ejemplo de salida:
    Programa
    ├── Declaracion(num1 : Entero)
    ├── Captura(nombre = Captura.Texto())
    ├── Asignacion(suma = (num1 + (num2 * num3)))
    └── Mensaje(Mensaje.Texto("Hola"))
"""

from src.ast_nodes import (
    NodoAST, NodoPrograma, NodoDeclaracion, NodoAsignacion,
    NodoCaptura, NodoMensaje, NodoBloque, NodoSi, NodoMientras,
    NodoPara, NodoBinario, NodoUnario, NodoLiteral, NodoIdentificador,
)

VERDE   = "\033[92m"
CYAN    = "\033[96m"
AMARILLO= "\033[93m"
MAGENTA = "\033[95m"
RESET   = "\033[0m"


class AstPrinter:
    """Recorre el AST e imprime un árbol con líneas de conexión."""

    def imprimir(self, nodo: NodoAST, prefijo: str = "", es_ultimo: bool = True) -> None:
        conector = "└── " if es_ultimo else "├── "
        extension = "    " if es_ultimo else "│   "

        linea = self._describir(nodo)
        print(f"{prefijo}{conector}{linea}")

        hijos = self._hijos(nodo)
        for i, hijo in enumerate(hijos):
            ultimo = (i == len(hijos) - 1)
            self.imprimir(hijo, prefijo + extension, ultimo)

    def imprimir_programa(self, programa: NodoPrograma) -> None:
        print(f"\n{CYAN}  AST - Árbol de Sintaxis Abstracta{RESET}")
        print(f"  {'─'*40}")
        print(f"  {VERDE}Programa ({len(programa.sentencias)} sentencias){RESET}")
        for i, sent in enumerate(programa.sentencias):
            ultimo = (i == len(programa.sentencias) - 1)
            self.imprimir(sent, "  ", ultimo)
        print()

    def _describir(self, nodo: NodoAST) -> str:
        if isinstance(nodo, NodoDeclaracion):
            return f"{CYAN}Declaracion{RESET}  {nodo.nombre.valor} : {AMARILLO}{nodo.tipo.valor}{RESET}"
        if isinstance(nodo, NodoAsignacion):
            return f"{VERDE}Asignacion{RESET}   {nodo.nombre.valor} ="
        if isinstance(nodo, NodoCaptura):
            return f"{MAGENTA}Captura{RESET}      {nodo.nombre.valor} = {nodo.comando.valor}"
        if isinstance(nodo, NodoMensaje):
            return f"{VERDE}Mensaje{RESET}      {nodo.token.valor}"
        if isinstance(nodo, NodoBinario):
            return f"Binario      [{nodo.operador.valor}]"
        if isinstance(nodo, NodoUnario):
            return f"Unario       [{nodo.operador.valor}]"
        if isinstance(nodo, NodoLiteral):
            return f"{AMARILLO}Literal{RESET}      {nodo.token.valor}"
        if isinstance(nodo, NodoIdentificador):
            return f"Ident        {nodo.token.valor}"
        if isinstance(nodo, NodoBloque):
            return f"Bloque       ({len(nodo.sentencias)} sentencias)"
        if isinstance(nodo, NodoSi):
            return f"{CYAN}Si{RESET}"
        if isinstance(nodo, NodoMientras):
            return f"{CYAN}Mientras{RESET}"
        if isinstance(nodo, NodoPara):
            return f"{CYAN}Para{RESET}"
        return repr(nodo)

    def _hijos(self, nodo: NodoAST) -> list:
        if isinstance(nodo, NodoAsignacion):
            return [nodo.expresion]
        if isinstance(nodo, NodoBinario):
            return [nodo.izquierda, nodo.derecha]
        if isinstance(nodo, NodoUnario):
            return [nodo.operando]
        if isinstance(nodo, NodoBloque):
            return nodo.sentencias
        if isinstance(nodo, NodoSi):
            hijos = [nodo.condicion, nodo.bloque_si]
            if nodo.bloque_sino:
                hijos.append(nodo.bloque_sino)
            return hijos
        if isinstance(nodo, NodoMientras):
            return [nodo.condicion, nodo.bloque]
        if isinstance(nodo, NodoPara):
            return [nodo.inicio, nodo.condicion, nodo.incremento, nodo.bloque]
        return []
