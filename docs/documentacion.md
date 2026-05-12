# Portada

**Proyecto:** Validador de Patrones - Teoria de Lenguajes Formales

**Integrantes:** Kevin Garcia, Miguel Montenegro, Ana Duque

**Fecha:** 2026-05-12

**Institucion:** Universidad Del Quindío

---

## Objetivo general

Construir un motor de expresiones regulares desde cero y una GUI en Tkinter para buscar y validar patrones en texto.

## Descripcion del proyecto

El proyecto implementa un parser de regex y un motor basado en NFA usando la construccion de Thompson. Se incluye una interfaz grafica con tres pestanas: buscador de patrones, formulario con validacion en tiempo real y una tabla de pruebas.

## Arquitectura del sistema

- **motor/**: NFA, parser y API del motor (`match`, `search`, `findall`).
- **patrones/**: catalogo de patrones en texto plano.
- **logica/**: funciones de busqueda y validacion de campos.
- **gui/**: ventanas y pestanas de Tkinter.
- **datos/**: texto de ejemplo para pruebas manuales.
- **docs/**: documentacion tecnica y guia de usuario.

## Fundamento teorico del motor regex

Se usa la construccion de Thompson para convertir una expresion regular a un NFA. Cada operador genera un NFA parcial con transiciones epsilon. La simulacion se realiza con:

- **Epsilon-closure**: conjunto de estados alcanzables sin consumir caracteres.
- **Mover**: transiciones que consumen un simbolo.
- **Aceptacion**: la cadena es valida si al final se alcanza un estado final.

El motor no soporta lookahead/lookbehind. Para la validacion de contrasena se hacen varias busquedas independientes.

## Expresiones regulares implementadas

| Patron | Descripcion | Ejemplo valido | Ejemplo invalido |
|---|---|---|---|
| correo | Correo electronico | usuario@dominio.com | correo@@dominio |
| telefono_co | Celular colombiano | 3001234567 | 12345 |
| telefono_fijo | Telefono fijo | (1)2345678 | (12)12345 |
| fecha_iso | Fecha ISO | 2024-12-31 | 31-12-2024 |
| fecha_slash | Fecha con slash | 1/2/2024 | 2024/12/31 |
| fecha_punto | Fecha con punto | 31.12.2024 | 31-12-2024 |
| url | URL HTTP/HTTPS | https://sitio.co | ftp://sitio |
| cedula_co | Cedula colombiana | 1234567890 | 0123456 |
| placa_co | Placa vehiculo | ABC123 | 12ABC3 |
| placa_moto | Placa moto | ABC12D | ABC123 |
| ip | Direccion IP | 192.168.1.1 | 192.168.1 |
| tarjeta_credito | Tarjeta credito | 4111 1111 1111 1111 | 411111 |
| nombre_usuario | Usuario | user_name | 1usuario |
| codigo_postal_co | Codigo postal | 110111 | 11011 |
| hora | Hora | 9:05 pm | 99 |
| hashtag | Hashtag | #hola_mundo | hola |
| mencion | Mencion | @usuario99 | @9usuario |
| contrasena_segura | Contrasena segura | MiClave#1 | sinsimbolo1A |

## Guia de usuario

### Pestana 1: Busqueda en texto
1. Seleccione patrones en el panel izquierdo.
2. Pegue texto en el area principal o cargue un archivo .txt.
3. Presione **Buscar patrones** para resaltar coincidencias.
4. Exporte el reporte si es necesario.

### Pestana 2: Formulario interactivo
1. Complete los campos del formulario.
2. La validacion se actualiza en tiempo real.
3. La contrasena muestra barra de fortaleza.
4. Presione **Enviar formulario** para validar todo el formulario.

### Pestana 3: Casos de prueba
1. Presione **Ejecutar todas las pruebas**.
2. Revise el estado en la tabla.
3. Use el filtro para ver solo fallos.
4. Exporte el reporte si es necesario.

## Tabla de casos de prueba

| Patron | Entrada | Esperado |
|---|---|---|
| correo | usuario@ejemplo.com | True |
| correo | nombre.apellido+tag@dominio.co | True |
| correo | @sinusuario.com | False |
| correo | sin_arroba.com | False |
| correo | doble@@arroba.com | False |
| telefono_co | 3001234567 | True |
| telefono_co | +573151234567 | True |
| telefono_co | 57 300 123 4567 | True |
| telefono_co | 123456 | False |
| telefono_co | +58 3001234567 | False |
| telefono_fijo | (1)2345678 | True |
| telefono_fijo | 1-234567 | True |
| telefono_fijo | (12)12345 | False |
| telefono_fijo | abc | False |
| fecha_iso | 2024-12-31 | True |
| fecha_iso | 31-12-2024 | False |
| fecha_slash | 1/2/2024 | True |
| fecha_slash | 12/31/24 | True |
| fecha_slash | 2024/12/31 | False |
| fecha_punto | 31.12.2024 | True |
| fecha_punto | 31-12-2024 | False |
| url | https://www.google.com | True |
| url | http://dominio.com/ruta?x=1 | True |
| url | ftp://archivo.txt | False |
| cedula_co | 1234567890 | True |
| cedula_co | 0123456 | False |
| placa_co | ABC123 | True |
| placa_co | ABC 123 | True |
| placa_co | 12ABC3 | False |
| placa_moto | ABC12D | True |
| placa_moto | ABC123 | False |
| ip | 192.168.1.1 | True |
| ip | 192.168.1 | False |
| tarjeta_credito | 4111 1111 1111 1111 | True |
| tarjeta_credito | 4111-1111-1111-1111 | True |
| tarjeta_credito | 411111111111 | False |
| nombre_usuario | user_name | True |
| nombre_usuario | 1usuario | False |
| codigo_postal_co | 110111 | True |
| codigo_postal_co | 11011 | False |
| hora | 23:59 | True |
| hora | 9:05 pm | True |
| hora | 99 | False |
| hashtag | #hola_mundo | True |
| hashtag | hola | False |
| mencion | @usuario99 | True |
| mencion | @9usuario | False |
| contrasena_segura | MiClave#1 | True |
| contrasena_segura | sinsimbolo1A | False |

## Conclusiones

Se implemento un motor de regex funcional para el proyecto y una GUI completa para buscar y validar patrones. La principal limitacion es la ausencia de lookahead/lookbehind, resuelta con validaciones separadas para la contrasena.

