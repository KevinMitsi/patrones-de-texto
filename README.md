# Proyecto Patrones

Motor de expresiones regulares implementado desde cero y GUI con Tkinter.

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

## Notas

- No usa `re` ni librerias externas.
- Lookahead/lookbehind no soportado. La validacion de contrasena usa multiples `search()`.

