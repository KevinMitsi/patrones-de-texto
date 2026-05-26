# Proyecto Patrones

Motor de expresiones regulares implementado desde cero (NFA con Thompson) y GUI en Tkinter para buscar y validar patrones.

## Requisitos

- Python 3.10+
- Tkinter (incluido en Python)

## Ejecutar

```cmd
python -u main.py
```

## Pruebas basicas del motor

```cmd
python -u tests_engine.py
```

## Estructura del proyecto

- `main.py`: punto de entrada de la aplicacion.
- `gui/`: interfaz grafica (pestanas, estilos).
- `motor/`: parser y motor regex (NFA, simulacion).
- `patrones/`: catalogo de patrones regex.
- `logica/`: validaciones y busquedas sobre texto.
- `datos/`: archivos de ejemplo.
- `docs/`: documentacion adicional.

## Funcionalidades principales

### Busqueda en texto
Permite seleccionar patrones predefinidos, ingresar texto y resaltar coincidencias. Tambien admite patrones personalizados.

- Seleccion de patrones predefinidos desde `patrones/definiciones.py`.
- Agregar regex personalizada en la UI y buscarla en el texto.
- Exportacion de reporte con coincidencias y posiciones.

Archivos clave:
- `gui/tab_buscador.py`
- `logica/buscador.py`
- `motor/regex_engine.py`

### Formulario interactivo
Valida campos en tiempo real (nombre, correo, telefono, etc.) y muestra el estado de cada campo.

- Cada campo tiene un patron y mensajes de validacion.
- La contrasena se valida con varias busquedas (sin lookahead).
- Se muestra fuerza de contrasena con barra de progreso.

Archivos clave:
- `gui/tab_formulario.py`
- `logica/validador.py`

### Casos de prueba
Ejecuta una bateria de pruebas de patrones y muestra resultados en una tabla.

- Caso = (patron, entrada, esperado).
- El motor valida con `match` y compara contra el esperado.
- Reporte exportable a texto.

Archivos clave:
- `gui/tab_pruebas.py`
- `tests_engine.py`

### Automatas
Muestra los automatas NFA compilados para todas las regex usadas por la app.

- Lista de patrones con su fuente (catalogo o formulario).
- Detalle con estados, transiciones y epsilons.

Archivos clave:
- `gui/tab_automatas.py`
- `logica/regex_catalogo.py`
- `motor/regex_parser.py`
- `motor/automata.py`

## Motor de expresiones regulares (NFA)

### Como funciona

- Se tokeniza la expresion regular.
- Se inserta concatenacion explicita.
- Se convierte a notacion postfija (shunting-yard).
- Se construye un NFA con Thompson.
- El NFA se simula con epsilon-closure y transiciones.

### Operadores soportados

- Literales: `a`, `b`, `1`, etc.
- Punto: `.` (cualquier caracter)
- Clases: `[a-z]`, `[A-Z0-9_]`, `[^0-9]`
- Escape: `\d`, `\w`, `\s`, `\n`, `\t`, `\r`
- Agrupacion: `( ... )`
- Alternancia: `a|b`
- Cuantificadores: `*`, `+`, `?`, `{n}`, `{n,m}`
- Limite de palabra: `\b`
- Anclas: `^` y `$` (solo inicio/fin)

### Limitaciones

- No se soportan lookahead/lookbehind.
- La validacion de contrasena se hace con varias busquedas simples.

Archivos clave:
- `motor/regex_parser.py`
- `motor/automata.py`
- `motor/regex_engine.py`

## Catalogo de REGEXP

### Patrones predefinidos
Se encuentran en `patrones/definiciones.py`:

- `PATRONES`: diccionario nombre -> regex.
- `DESCRIPCION_PATRONES`: descripcion corta para la UI.

Estos patrones se usan en:
- Busqueda en texto (pestana de buscador).
- Casos de prueba.
- Validaciones de algunos campos del formulario.

### Validaciones del formulario
Se definen en `logica/validador.py` dentro de `VALIDACIONES_FORMULARIO`.

- Cada campo define un `patron`, mensaje de error y mensaje OK.
- `fecha_nacimiento` valida contra `fecha_slash` o `fecha_iso`.
- `url_sitio` es opcional si el campo esta vacio.
- `contrasena` se valida con `validar_contrasena`.

### Catalogo unificado
Para mostrar todas las regex usadas por la app, se arma un catalogo unico en `logica/regex_catalogo.py`.

- Incluye todas las regex de `PATRONES`.
- Agrega las regex extra del formulario que no esten en `PATRONES`.
- Evita duplicados por valor de regex.

## Como agregar una nueva REGEXP

### 1) Agregar al catalogo
Editar `patrones/definiciones.py`:

```py
PATRONES["nuevo_patron"] = r"..."
DESCRIPCION_PATRONES["nuevo_patron"] = "Descripcion corta"
```

Con esto aparece en:
- Buscador de patrones.
- Casos de prueba (si lo agregas a la lista).
- Pestaana de automatas.

### 2) Agregar validacion de formulario (opcional)
Editar `logica/validador.py` en `VALIDACIONES_FORMULARIO`:

```py
"mi_campo": {
    "patron": PATRONES["nuevo_patron"],
    "mensaje_error": "...",
    "mensaje_ok": "...",
},
```

### 3) Agregar pruebas (opcional)
Editar `gui/tab_pruebas.py` y agregar un caso en `CASOS_PRUEBA`:

```py
("nuevo_patron", "entrada", True),
```

## Como funcionan las validaciones

### Validacion general

- `motor.match(patron, cadena)` valida la cadena completa.
- `motor.search(patron, cadena)` busca la primera coincidencia.
- `motor.findall_con_posicion` retorna coincidencias con indices.

### Validacion de contrasena

`validar_contrasena` verifica:

- Largo minimo 8.
- Al menos una mayuscula.
- Al menos una minuscula.
- Al menos un digito.
- Al menos un simbolo de `!@#$%^&*`.

No se usa lookahead; se realizan varias `search()` independientes.

## Como se crean los automatas

1. Se tokeniza la regex con `tokenizar`.
2. Se agrega concatenacion explicita.
3. Se pasa a postfijo con `a_postfijo`.
4. Se construye el NFA con `construir_nfa_desde_postfijo`.
5. Se simula con `ejecutar_nfa` y `encontrar_coincidencia`.

La pestaana de automatas lista estados y transiciones usando `listar_estados`.

## Como se cargan las pruebas

- En la UI: `CASOS_PRUEBA` en `gui/tab_pruebas.py`.
- Cada caso se ejecuta con `match` y se compara con el esperado.
- Los resultados se muestran en un `Treeview` con filtro por estado.
- Se pueden exportar a texto.

## Notas

- No usa `re` ni librerias externas.
- Lookahead/lookbehind no soportado.

