# Gramática del Lenguaje COSTEÑOL

> Notación BNF extendida  
> Estado: documentada al 60% (secciones futuras marcadas con 🔲)

---

## 1. Programa

```bnf
programa       → sentencia* EOF
sentencia      → declaracion
               | asignacion
               | captura
               | mensaje
               | comentario
               | si              🔲
               | mientras        🔲
               | para            🔲
```

---

## 2. Declaración de variable

```bnf
declaracion    → IDENTIFICADOR tipo_dato PUNTO_COMA

tipo_dato      → "Entero"
               | "Real"
               | "Texto"
               | "Logico"
```

**Ejemplos:**
```
num1 Entero;
nombre Texto;
n1 Real;
asis Logico;
```

---

## 3. Captura de datos

```bnf
captura        → IDENTIFICADOR ASIGNACION comando_captura PUNTO_COMA

comando_captura → "Captura.Texto()"
                | "Captura.Entero()"
                | "Captura.Real()"
                | "Captura.Logico()"
```

**Ejemplos:**
```
nombre= Captura.Texto();
n1= Captura.Entero();
num1= Captura.Real();
asis=Captura.Logico();
```

---

## 4. Asignación

```bnf
asignacion     → IDENTIFICADOR ASIGNACION expresion PUNTO_COMA

expresion      → termino ( ( "+" | "-" ) termino )*
termino        → factor  ( ( "*" | "/" | "%" ) factor )*
factor         → LITERAL
               | IDENTIFICADOR
               | "(" expresion ")"
               | "-" factor

LITERAL        → LITERAL_ENTERO
               | LITERAL_REAL
               | LITERAL_TEXTO
               | LITERAL_LOGICO
```

**Ejemplos:**
```
A=b;
suma=num1+(num2*num3);
nombre="Alejandra";
pi=3.1416;
```

---

## 5. Escritura (Mensaje)

```bnf
mensaje        → "Mensaje.Texto" "(" LITERAL_TEXTO ")" PUNTO_COMA
```

**Ejemplos:**
```
Mensaje.Texto("Esto es una prueba");
Mensaje.Texto("Hola mundo");
```

---

## 6. Comentarios

```bnf
comentario     → "//" texto_hasta_fin_de_linea
```

---

## 7. 🔲 Estructuras de control (pendiente Mayo 15)

```bnf
si             → "Si" "(" condicion ")" bloque ( "Sino" bloque )?
mientras       → "Mientras" "(" condicion ")" bloque
para           → "Para" "(" asignacion condicion PUNTO_COMA expresion ")" bloque
bloque         → "{" sentencia* "}"

condicion      → expresion op_comparacion expresion
op_comparacion → "==" | "!=" | ">" | "<" | ">=" | "<="
```

---

## 8. Tokens del lenguaje

| Token | Ejemplo | Tipo |
|---|---|---|
| `Entero` | `num1 Entero;` | TIPO_ENTERO |
| `Real` | `n1 Real;` | TIPO_REAL |
| `Texto` | `nombre Texto;` | TIPO_TEXTO |
| `Logico` | `asis Logico;` | TIPO_LOGICO |
| `Captura.Texto()` | `nombre= Captura.Texto();` | CAPTURA_TEXTO |
| `Captura.Entero()` | `n1= Captura.Entero();` | CAPTURA_ENTERO |
| `Captura.Real()` | `num1= Captura.Real();` | CAPTURA_REAL |
| `Captura.Logico()` | `asis=Captura.Logico();` | CAPTURA_LOGICO |
| `Mensaje.Texto(...)` | `Mensaje.Texto("Hi");` | MENSAJE_TEXTO |
| `=` | `A=b;` | ASIGNACION |
| `+` `-` `*` `/` `%` | `a+b` | OP_SUMA … |
| `==` `!=` `>` `<` `>=` `<=` | `a==b` | OP_IGUAL … |
| `"cadena"` | `"Alejandra"` | LITERAL_TEXTO |
| `42` | `42` | LITERAL_ENTERO |
| `3.14` | `3.1416` | LITERAL_REAL |
| `Verdadero` `Falso` | `Verdadero` | LITERAL_LOGICO |
| `nombre` | cualquier palabra | IDENTIFICADOR |
| `;` | fin de sentencia | PUNTO_COMA |
| `(` `)` | agrupación | PAREN_ABRE/CIERRA |
| `//` | comentario | COMENTARIO |
