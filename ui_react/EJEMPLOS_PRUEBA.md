# Ejemplos de prueba para el Validador de Patrones

Este documento contiene textos de ejemplo para probar cada funcionalidad de la aplicacion.

---

## Busqueda en texto

Copia y pega estos textos en el area de texto, selecciona los patrones que quieras probar en el panel izquierdo y haz clic en "Buscar patrones".

### Texto 1 - Todos los patrones combinados

```
Hola, mi correo es juan.perez@email.com y mi backup es juanito2024@outlook.co.
Mi celular es 3001234567 y el fijo (1)2345678.
Naci el 15/03/1990 (o en formato ISO 1990-03-15).
Mi cedula es 1234567890 y vivo en el codigo postal 110111.
Mi pagina web es https://www.ejemplo.com/ruta?q=busqueda.
La placa de mi carro es ABC123 y la de la moto es AB12C.
La IP del server es 192.168.1.1.
Mi tarjeta de credito es 4111 1111 1111 1111.
Mi usuario es juan_perez_99 y mi hashtag favorito es #programacion.
La mencion @usuario_1 me etiqueto a las 14:30.
```

Resultado esperado: resalta practicamente todos los tipos de patrones.
Selecciona todos los checkboxes para verlos resaltados con diferentes colores.

---

### Texto 2 - Solo correos electronicos

```
Lista de correos para probar:

Validos:
- soporte@empresa.com.co
- ventas@business.org
- user+tag@mail.io
- nombre.apellido@dominio.co

Invalidos (no deberian resaltar):
- @usuario.com
- sin_arroba.com
- doble@@arroba.com
- admin@.com
- 123@dominio.com
```

Selecciona solo el patron "correo" para probar.

---

### Texto 3 - Telefonos colombianos y fechas

```
Telefonos colombianos validos:
- 3001234567
- +573151234567
- 57 300 123 4567
- 3109876543
- 3214567890

Telefonos no colombianos (no deberian resaltar):
- +58 3001234567 (codigo Venezuela)
- 123456 (muy corto)

Telefonos fijos:
- (1)2345678
- (4)5678901

Fechas en diferentes formatos:
- 31/12/2024 (slash)
- 1/2/24 (slash corto)
- 2024-12-31 (ISO)
- 31.12.2024 (punto)

Fechas invalidas (no deberian resaltar):
- 31-12-2024 (guiones)
- 2024/12/31 (slash invertido)
```

Selecciona los patrones "telefono_co", "telefono_fijo", "fecha_iso", "fecha_slash" y "fecha_punto".

---

### Texto 4 - Placas, IPs y tarjetas de credito

```
Placas de vehiculo:
- ABC123 (carro - valida)
- ABC 123 (carro - valida con espacio)
- AB12C (moto - valida)
- XYZ789 (carro - valida)

Placas invalidas (no deberian resaltar):
- 12ABC3
- A1B2C3
- ABCD12

Direcciones IP:
- 192.168.1.1 (valida)
- 10.0.0.255 (valida)
- 172.16.0.1 (valida)
- 8.8.8.8 (valida)

IPs invalidas (pueden resaltar pero 256 no es valido):
- 256.100.50.25
- 192.168.1

Tarjetas de credito:
- 4111 1111 1111 1111 (valida)
- 4111-1111-1111-1111 (valida con guiones)
- 5500 0000 0000 0004 (valida)

Tarjeta invalida (no deberia resaltar):
- 411111111111 (solo 12 digitos)
```

Selecciona los patrones "placa_co", "placa_moto", "ip" y "tarjeta_credito".

---

### Texto 5 - Texto sin patrones (falsos positivos)

```
Este es un texto de prueba que no contiene ningun patron valido.
Solo palabras sueltas como hola mundo y frases comunes.
No hay correos, telefonos, fechas, placas, IPs ni nada similar.
Ideal para probar que la aplicacion no marca falsos positivos.
El dia de hoy es lunes y la temperatura es de 25 grados.
```

Resultado esperado: el reporte debe mostrar "Sin resultados" para cualquier patron que selecciones.

---

### Texto 6 - Varios de cada tipo

```
DATOS DE CONTACTO:
Nombre: Carlos Andres Martinez
Email: carlos.martinez@empresa.com.co
Email secundario: carlitos2024@hotmail.com
Telefono: 3105554433
Telefono alternativo: +57 315 678 9012
Direccion: Calle 123 # 45-67, Bogota
Codigo postal: 110111
Sitio web: https://carlosmartinez.dev

DOCUMENTOS:
Cedula: 1012345678
Placa vehiculo: XYZ789
Placa moto: MB34A

REDES:
Usuario: @carlos_mtz
Hashtags: #desarrollador #programacion #python
Mencion: @empresa_colombia

FECHAS IMPORTANTES:
Fecha de nacimiento: 15/06/1988
Ingreso a la empresa: 2020-03-01
Ultima actualizacion: 31.12.2024

HORARIOS:
Entrada: 8:00 am
Salida: 17:30
Almuerzo: 12:00
```

Este texto combina practicamente todos los patrones. Selecciona todos los checkboxes para ver el resaltado completo.

---

## Formulario interactivo

Prueba estos valores en el formulario para ver las validaciones en accion.

### Valores validos (todo en verde)

| Campo | Valor |
|---|---|
| Nombre completo | Carlos Martinez |
| Correo electronico | carlos@empresa.com |
| Contrasena | MiClave#1 |
| Confirmar contrasena | MiClave#1 |
| Telefono | 3001234567 |
| Fecha de nacimiento | 15/03/1990 |
| Cedula | 1234567890 |
| Nombre de usuario | carlos_mtz |
| Sitio web | https://carlos.com |
| Codigo postal | 110111 |

### Valores para probar errores especificos

**Nombre completo:**
- "Carlos" -> error (solo un nombre, falta apellido)
- "carlos martinez" -> error (minúsculas al inicio)
- "" -> error (campo requerido)

**Correo:**
- "carlos@empresa" -> error (falta .com)
- "carlos" -> error (sin arroba)
- "@empresa.com" -> error (sin usuario)

**Contrasena:**
- "hola123" -> error (solo 7 caracteres, falta mayuscula y simbolo)
- "SOLO MAYUSCULAS 1" -> error (faltan minusculas)
- "solominusculas1" -> error (falta mayuscula y simbolo)
- "SinNumero!" -> error (falta digito)
- "SinSimbolo1A" -> error (falta simbolo especial)
- "MiClave#1" -> valida (8+ chars, Mayus, minus, digito, simbolo)

**Confirmar contrasena:**
- Escribe una contrasena en el campo "Contrasena"
- Escribe algo diferente en "Confirmar contrasena" -> error "No coincide"
- Escribe exactamente lo mismo -> OK "Coincide"

**Telefono:**
- "3001234567" -> valido (10 digitos, empieza con 3)
- "+573001234567" -> valido (con codigo de pais)
- "123456" -> invalido (muy corto)
- "+58 3001234567" -> invalido (codigo de Venezuela)

**Fecha de nacimiento:**
- "15/03/1990" -> valida (formato DD/MM/AAAA)
- "1990-03-15" -> valida (formato ISO)
- "31-12-2024" -> invalida (guiones no validos)
- "2024/12/31" -> invalida

**Cedula:**
- "1234567890" -> valida (10 digitos)
- "0123456" -> invalida (empieza con 0)
- "12345" -> invalida (muy corta)

**Nombre de usuario:**
- "carlos_mtz" -> valido
- "user123" -> valido
- "1usuario" -> invalido (empieza con numero)
- "a" -> invalido (muy corto)

**Codigo postal:**
- "110111" -> valido (6 digitos)
- "11011" -> invalido (5 digitos)
- "ABCDEF" -> invalido (letras)

### Barra de fortaleza de contrasena

A medida que escribes en el campo "Contrasena", la barra se actualiza:

| Contrasena | Fortaleza |
|---|---|
| (vacio) | 0/4 |
| "hola1234" | 1/4 (solo longitud) |
| "Hola1234" | 2/4 (longitud + mayuscula) |
| "Hola1234!" | 4/4 (todo: Mayus, minus, digito, simbolo) |

---

## Casos de prueba

Haz clic en "Ejecutar todas las pruebas" para ver 52 casos automatizados.

La tabla muestra:
- **Patron**: el tipo de patron evaluado
- **Entrada**: el valor de prueba
- **Esperado**: true (deberia coincidir) o false (no deberia)
- **Obtenido**: el resultado real
- **Estado**: Paso (correcto) o Fallo (incorrecto)

Usa los filtros "Todos", "Pasaron" o "Fallaron" para enfocarte en los resultados que te interesen.

Puedes exportar los resultados a un archivo .txt con el boton "Exportar".
