"""
error_handler.py
════════════════
Recolecta y muestra errores léxicos, sintácticos y semánticos.

Durante el análisis léxico (fase actual) sólo se generan errores léxicos.
Las fases futuras (parser, semántico) agregarán sus propios errores aquí.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Error:
    tipo: str          # 'LEXICO' | 'SINTACTICO' | 'SEMANTICO'
    linea: int
    columna: int
    mensaje: str

    def __str__(self) -> str:
        return (
            f"  [{self.tipo}] Línea {self.linea}, Col {self.columna}: "
            f"{self.mensaje}"
        )


class ErrorHandler:
    """Acumula errores y los presenta al final del análisis."""

    def __init__(self):
        self._errores: List[Error] = []

    # ── Agregar errores ────────────────────────────────────────

    def agregar_error(self, linea: int, columna: int, mensaje: str,
                      tipo: str = 'LEXICO') -> None:
        self._errores.append(Error(tipo, linea, columna, mensaje))

    def agregar_error_sintactico(self, linea: int, columna: int, mensaje: str) -> None:
        self.agregar_error(linea, columna, mensaje, tipo='SINTACTICO')

    def agregar_error_semantico(self, linea: int, columna: int, mensaje: str) -> None:
        self.agregar_error(linea, columna, mensaje, tipo='SEMANTICO')

    # ── Consultas ──────────────────────────────────────────────

    def hay_errores(self) -> bool:
        return len(self._errores) > 0

    def cantidad(self) -> int:
        return len(self._errores)

    def obtener_errores(self) -> List[Error]:
        return list(self._errores)

    # ── Presentación ───────────────────────────────────────────

    def mostrar_errores(self) -> None:
        if not self._errores:
            return
        print(f"\n  ⚠ Se encontraron {len(self._errores)} error(es):")
        for e in self._errores:
            print(e)

    def limpiar(self) -> None:
        self._errores.clear()
