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

### Lista de REGEXP base
Todas las regex base viven en `patrones/definiciones.py` y se muestran en la UI.

| Nombre | Regex | Que valida |
|---|---|---|
| correo | `[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}` | Correos electronicos basicos con dominio y TLD. |
| telefono_co | `(\+57|57)?[ \-]?3[0-9]{2}[ \-]?[0-9]{3}[ \-]?[0-9]{4}` | Celulares de Colombia con o sin prefijo. |
| telefono_fijo | `\(?\d{1,3}\)?[ \-]?\d{6,8}` | Telefonos fijos con prefijo opcional. |
| fecha_iso | `\d{4}-\d{2}-\d{2}` | Fechas tipo YYYY-MM-DD. |
| fecha_slash | `\d{1,2}/\d{1,2}/\d{2,4}` | Fechas con slash (D/M/YYYY o variantes). |
| fecha_punto | `\d{1,2}\.\d{1,2}\.\d{4}` | Fechas con punto DD.MM.YYYY. |
| url | `https?://[a-zA-Z0-9.\-/_~:?&=#%@!$'()*,;+]+` | URLs HTTP/HTTPS con ruta y query. |
| cedula_co | `\b[1-9]\d{6,9}\b` | Cedulas colombianas (7 a 10 digitos, sin 0 inicial). |
| placa_co | `\b[A-Z]{3}\d{3}\b` | Placas de carro colombianas tipo ABC123. |
| placa_moto | `[A-Z]{3}[ \-]?\d{2}[A-Z]` | Placas de moto tipo ABC12D. |
| ip | `\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}` | Direcciones IPv4 basicas. |
| tarjeta_credito | `\d{4}[ \-]?\d{4}[ \-]?\d{4}[ \-]?\d{4}` | Tarjetas de credito en bloques de 4. |
| contrasena_segura | `.{8,}` | Longitud minima de 8 caracteres. |
| nombre_usuario | `\b[a-zA-Z][a-zA-Z0-9_]{2,29}\b` | Usuario: inicia con letra, 3 a 30 chars. |
| codigo_postal_co | `\d{6}` | Codigo postal colombiano de 6 digitos. |
| hora | `\d{1,2}:\d{2}(:\d{2})?( ?[AaPp][Mm])?` | Hora 24h o 12h con AM/PM opcional. |
| hashtag | `#[a-zA-Z_][a-zA-Z0-9_]+` | Hashtag con letra o _ al inicio. |
| mencion | `@[a-zA-Z][a-zA-Z0-9_.]{1,29}` | Mencion tipo @usuario, 2 a 30 chars. |

### Regex usadas en validacion de formulario
Además de las anteriores, el formulario usa esta regex propia:

| Campo | Regex | Que valida |
|---|---|---|
| nombre_completo | `[A-ZÁÉÍÓÚÑa-záéíóúñ]{2,}( [A-ZÁÉÍÓÚÑa-záéíóúñ]{2,})+` | Nombre y apellido con letras y espacios. |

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
- Pestana de automatas.

### 1) Agregarla desde la interfaz
En la pestana "Busqueda en texto" puedes escribir una regex en el campo de texto
"Patron personalizado" y presionar "+ Agregar patron".

- La regex se usa solo en esa ejecucion (no se guarda en archivos).
- Aparece en la lista de patrones con el nombre `personalizado_X`.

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

La pestana de automatas lista estados y transiciones usando `listar_estados`.

## Como se cargan las pruebas

- En la UI: `CASOS_PRUEBA` en `gui/tab_pruebas.py`.
- Cada caso se ejecuta con `match` y se compara con el esperado.
- Los resultados se muestran en un `Treeview` con filtro por estado.
- Se pueden exportar a texto.

## Notas

- No usa `re` ni librerias externas.
- Lookahead/lookbehind no soportado.
