# 🦀 Compilador COSTEÑOL

> Versión **0.6** — 60 % completado  
> Proyecto académico — Análisis Léxico (Fase 1 y 2)

---

## Estructura del proyecto

```
costeñol_compiler/
├── main.py                   ← Punto de entrada
├── README.md                 ← Este archivo
├── src/
│   ├── token_types.py        ✅ Tipos de token (completo)
│   ├── costoken.py              ✅ Clase Token (completo)
│   ├── error_handler.py      ✅ Manejo de errores (completo)
│   ├── lexer.py              ✅ Analizador léxico (completo ~60%)
│   ├── parser.py             🔲 Parser — pendiente (75%)
│   ├── ast_nodes.py          🔲 Nodos AST — pendiente (75%)
│   ├── semantic_analyzer.py  🔲 Semántico — pendiente (final)
│   └── code_generator.py     🔲 Generador — pendiente (final)
├── tests/
│   └── test_lexer.py         ✅ Pruebas unitarias del Lexer
├── ejemplos/
│   └── ejemplo1.cos          ✅ Código COSTEÑOL de ejemplo
└── docs/
    └── gramatica.md          📄 Gramática del lenguaje
```

---

## Qué puede hacer actualmente (60 %)

| Funcionalidad | Estado |
|---|---|
| Declaración de variables (`num1 Entero;`) | ✅ |
| Captura de datos (`Captura.Texto()`) | ✅ |
| Asignación simple (`A=b;`) | ✅ |
| Asignación con expresión (`suma=num1+(num2*num3);`) | ✅ |
| Literales: entero, real, texto, lógico | ✅ |
| Escritura (`Mensaje.Texto("...")`) | ✅ |
| Operadores aritméticos y de comparación | ✅ |
| Comentarios `//` | ✅ |
| Detección de caracteres inválidos | ✅ |
| Parser / AST | 🔲 |
| Análisis semántico | 🔲 |
| Generación de código | 🔲 |

---

## Uso

### Modo interactivo (REPL)
```bash
python main.py
```

### Compilar un archivo `.cos`
```bash
python main.py ejemplos/ejemplo1.cos
```

### Demo rápido
```bash
python main.py --demo
```

### Ejecutar pruebas
```bash
python tests/test_lexer.py
```

---

## Sintaxis COSTEÑOL soportada

```
// Declaración
num1 Entero;
nombre Texto;
n1 Real;
asis Logico;

// Captura
nombre= Captura.Texto();
n1= Captura.Entero();
num1= Captura.Real();
asis=Captura.Logico();

// Asignación
A=b;
suma=num1+(num2*num3);
nombre="Alejandra";
pi=3.1416;

// Salida
Mensaje.Texto("Esto es una prueba");
```

---

## Cronograma

| Fecha | Entregable | Estado |
|---|---|---|
| Mayo 1  | Script 25% + Investigación | ✅ |
| Mayo 8  | 50% compilador + Taller | ✅ |
| Mayo 15 | 75% compilador + Taller | 🔲 |
| Mayo 22 | Compilador completo + Sustentación | 🔲 |
| Mayo 29 | Revisión final + Sustentación | 🔲 |
