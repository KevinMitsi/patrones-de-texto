"""Definiciones de patrones regex en texto."""

PATRONES = {
    "correo": r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    "telefono_co": r"(\+57|57)?[ \-]?3[0-9]{2}[ \-]?[0-9]{3}[ \-]?[0-9]{4}",
    "telefono_fijo": r"\(?\d{1,3}\)?[ \-]?\d{6,8}",
    "fecha_iso": r"\d{4}-\d{2}-\d{2}",
    "fecha_slash": r"\d{1,2}/\d{1,2}/\d{2,4}",
    "fecha_punto": r"\d{1,2}\.\d{1,2}\.\d{4}",
    "url": r"https?://[a-zA-Z0-9.\-/_%?=&#+]+",
    "cedula_co": r"\b[1-9]\d{6,9}\b",
    "placa_co": r"[A-Z]{3}[ \-]?\d{3}",
    "placa_moto": r"[A-Z]{3}[ \-]?\d{2}[A-Z]",
    "ip": r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",
    "tarjeta_credito": r"\d{4}[ \-]?\d{4}[ \-]?\d{4}[ \-]?\d{4}",
    "contrasena_segura": r"(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[!@#$%^&*]).{8,}",
    "nombre_usuario": r"[a-zA-Z][a-zA-Z0-9_.\-]{2,29}",
    "codigo_postal_co": r"\d{6}",
    "hora": r"\d{1,2}:\d{2}(:\d{2})?( ?[AaPp][Mm])?",
    "hashtag": r"#[a-zA-Z_][a-zA-Z0-9_]+",
    "mencion": r"@[a-zA-Z][a-zA-Z0-9_.]{1,29}",
}

DESCRIPCION_PATRONES = {
    "correo": "Correo electronico",
    "telefono_co": "Telefono celular colombiano",
    "telefono_fijo": "Telefono fijo",
    "fecha_iso": "Fecha ISO (YYYY-MM-DD)",
    "fecha_slash": "Fecha con slash",
    "fecha_punto": "Fecha con punto",
    "url": "URL HTTP/HTTPS",
    "cedula_co": "Cedula colombiana",
    "placa_co": "Placa vehiculo",
    "placa_moto": "Placa moto",
    "ip": "Direccion IP",
    "tarjeta_credito": "Tarjeta credito",
    "contrasena_segura": "Contrasena segura (sin lookahead)",
    "nombre_usuario": "Nombre de usuario",
    "codigo_postal_co": "Codigo postal",
    "hora": "Hora",
    "hashtag": "Hashtag",
    "mencion": "Mencion",
}

