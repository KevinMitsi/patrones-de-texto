//  MOTOR DE PATRONES — Implementacion propia sin RegExp nativo
//  Automata finito determinista (DFA) + matcher manual por
//  caracter. Cada funcion valida/busca un patron especifico
//  recorriendo la cadena estado por estado.

// ─── Utilidades basicas ────────────────────────────────────
function esLetra(c) {
  const code = c.charCodeAt(0)
  return (code >= 65 && code <= 90) || (code >= 97 && code <= 122)
}

function esDigito(c) {
  const code = c.charCodeAt(0)
  return code >= 48 && code <= 57
}

function esLetraODigito(c) {
  return esLetra(c) || esDigito(c)
}

function esLetraMinuscula(c) {
  const code = c.charCodeAt(0)
  return code >= 97 && code <= 122
}

function esLetraMayuscula(c) {
  const code = c.charCodeAt(0)
  return code >= 65 && code <= 90
}

function esSimbolo(c) {
  return '!@#$%^&*'.indexOf(c) !== -1
}

function esEspacio(c) {
  return c === ' ' || c === '\t' || c === '\n' || c === '\r'
}

function digitoVal(c) {
  return c.charCodeAt(0) - 48
}

// ─── 1. CORREO ELECTRONICO ─────────────────────────────────
// Patron esperado: local@dominio.tld
// local: letras, digitos, . _ % + -
// dominio: letras, digitos, . -
// tld: 2+ letras
export function matchCorreo(s) {
  let estado = 0
  let lenLocal = 0
  let lenDominio = 0
  let lenTld = 0
  const localValido = (c) => esLetraODigito(c) || '._%+-'.indexOf(c) !== -1
  const dominioValido = (c) => esLetraODigito(c) || c === '-' || c === '.'

  for (let i = 0; i < s.length; i++) {
    const c = s[i]
    if (estado === 0) {
      if (localValido(c)) { lenLocal++; continue }
      if (c === '@' && lenLocal > 0) { estado = 1; continue }
      return false
    }
    if (estado === 1) {
      if (dominioValido(c) && c !== '.') { estado = 2; lenDominio++; continue }
      return false
    }
    if (estado === 2) {
      if (esLetraODigito(c) || c === '-') { lenDominio++; continue }
      if (c === '.' && lenDominio > 0) { estado = 3; lenDominio = 0; continue }
      return false
    }
    if (estado === 3) {
      if (esLetra(c)) { estado = 4; lenTld = 1; continue }
      return false
    }
    if (estado === 4) {
      if (esLetra(c)) { lenTld++; continue }
      if (c === '.' && lenTld >= 2) { estado = 3; lenTld = 0; continue }
      return false
    }
  }
  return estado === 4 && lenTld >= 2
}

// ─── 2. TELEFONO CELULAR COLOMBIANO ───────────────────────
// Acepta: 3XXXXXXXXX | +573XXXXXXXXX | 573XXXXXXXXX
export function matchTelefonoCo(s) {
  let i = 0
  const n = s.length
  if (i < n && s[i] === '+') i++
  if (i + 1 < n && s[i] === '5' && s[i + 1] === '7') {
    i += 2
    if (i < n && (s[i] === ' ' || s[i] === '-')) i++
  }
  if (i >= n || s[i] !== '3') return false
  i++
  let digitos = 1
  let separadores = 0
  while (i < n && digitos < 10) {
    const c = s[i]
    if (esDigito(c)) { digitos++; i++ }
    else if ((c === ' ' || c === '-') && separadores < 2) { separadores++; i++ }
    else break
  }
  return digitos === 10 && i === n
}

// ─── 3. TELEFONO FIJO ─────────────────────────────────────
// Acepta: (indicativo)numero | indicativo-numero
export function matchTelefonoFijo(s) {
  let i = 0
  const n = s.length
  const conParen = i < n && s[i] === '('
  if (conParen) i++
  let indLen = 0
  while (i < n && esDigito(s[i]) && indLen < 3) { indLen++; i++ }
  if (indLen < 1) return false
  if (conParen) {
    if (i >= n || s[i] !== ')') return false
    i++
  }
  if (i < n && (s[i] === ' ' || s[i] === '-')) i++
  let numLen = 0
  while (i < n && esDigito(s[i]) && numLen < 8) { numLen++; i++ }
  return numLen >= 6 && numLen <= 8 && i === n
}

// ─── 4. FECHA ISO (YYYY-MM-DD) ─────────────────────────────
export function matchFechaISO(s) {
  if (s.length !== 10) return false
  for (let i = 0; i < 4; i++) if (!esDigito(s[i])) return false
  if (s[4] !== '-') return false
  if (!esDigito(s[5]) || !esDigito(s[6])) return false
  if (s[7] !== '-') return false
  if (!esDigito(s[8]) || !esDigito(s[9])) return false
  const mm = digitoVal(s[5]) * 10 + digitoVal(s[6])
  const dd = digitoVal(s[8]) * 10 + digitoVal(s[9])
  return mm >= 1 && mm <= 12 && dd >= 1 && dd <= 31
}

// ─── 5. FECHA CON SLASH (D/M/YYYY o DD/MM/YY) ─────────────
export function matchFechaSlash(s) {
  const partes = []
  let parte = ''
  for (let i = 0; i <= s.length; i++) {
    if (i === s.length || s[i] === '/') {
      partes.push(parte); parte = ''
    } else {
      if (!esDigito(s[i])) return false
      parte += s[i]
    }
  }
  if (partes.length !== 3) return false
  const [d, m, a] = partes
  return d.length >= 1 && d.length <= 2 &&
    m.length >= 1 && m.length <= 2 &&
    (a.length === 2 || a.length === 4)
}

// ─── 6. FECHA CON PUNTO (D.M.YYYY) ─────────────────────────
export function matchFechaPunto(s) {
  const partes = []
  let parte = ''
  for (let i = 0; i <= s.length; i++) {
    if (i === s.length || s[i] === '.') {
      partes.push(parte); parte = ''
    } else {
      if (!esDigito(s[i])) return false
      parte += s[i]
    }
  }
  if (partes.length !== 3) return false
  const [d, m, a] = partes
  return d.length >= 1 && d.length <= 2 &&
    m.length >= 1 && m.length <= 2 &&
    a.length === 4
}

// ─── 7. URL HTTP/HTTPS ─────────────────────────────────────
export function matchURL(s) {
  let i = 0
  const n = s.length
  const preHttp = 'http'
  if (s.slice(i, i + 4) !== preHttp) return false
  i += 4
  if (i < n && s[i] === 's') i++
  if (s.slice(i, i + 3) !== '://') return false
  i += 3
  const hostValido = (c) => esLetraODigito(c) || '.-'.indexOf(c) !== -1
  let hostLen = 0
  while (i < n && hostValido(s[i])) { hostLen++; i++ }
  if (hostLen < 1) return false
  const restoValido = (c) => esLetraODigito(c) || '/_.-%?=&#+'.indexOf(c) !== -1
  while (i < n && restoValido(s[i])) i++
  return i === n
}

// ─── 8. CEDULA COLOMBIANA ──────────────────────────────────
// 7 a 10 digitos, no empieza en 0
export function matchCedula(s) {
  if (s.length < 7 || s.length > 10) return false
  if (s[0] === '0') return false
  for (let i = 0; i < s.length; i++) {
    if (!esDigito(s[i])) return false
  }
  return true
}

// ─── 9. PLACA VEHICULO (AAA000) ───────────────────────────
export function matchPlacaCarro(s) {
  let t = s
  if (s.length === 7 && (s[3] === ' ' || s[3] === '-')) {
    t = s.slice(0, 3) + s.slice(4)
  }
  if (t.length !== 6) return false
  for (let i = 0; i < 3; i++) if (!esLetraMayuscula(t[i])) return false
  for (let i = 3; i < 6; i++) if (!esDigito(t[i])) return false
  return true
}

// ─── 10. PLACA MOTO (AAA00A) ──────────────────────────────
export function matchPlacaMoto(s) {
  let t = s
  if (s.length === 7 && (s[3] === ' ' || s[3] === '-')) {
    t = s.slice(0, 3) + s.slice(4)
  }
  if (t.length !== 6) return false
  for (let i = 0; i < 3; i++) if (!esLetraMayuscula(t[i])) return false
  for (let i = 3; i < 5; i++) if (!esDigito(t[i])) return false
  if (!esLetraMayuscula(t[5])) return false
  return true
}

// ─── 11. DIRECCION IP ──────────────────────────────────────
export function matchIP(s) {
  const partes = []
  let parte = ''
  for (let i = 0; i <= s.length; i++) {
    if (i === s.length || s[i] === '.') {
      partes.push(parte); parte = ''
    } else {
      if (!esDigito(s[i])) return false
      parte += s[i]
    }
  }
  if (partes.length !== 4) return false
  for (const p of partes) {
    if (p.length === 0 || p.length > 3) return false
    let val = 0
    for (const c of p) val = val * 10 + digitoVal(c)
    if (val > 255) return false
  }
  return true
}

// ─── 12. TARJETA DE CREDITO (16 digitos en grupos de 4) ───
export function matchTarjeta(s) {
  let limpio = ''
  for (let i = 0; i < s.length; i++) {
    const c = s[i]
    if (esDigito(c)) limpio += c
    else if (c === ' ' || c === '-') continue
    else return false
  }
  return limpio.length === 16
}

// ─── 13. CONTRASENA SEGURA ─────────────────────────────────
// Min 8 chars, 1 mayuscula, 1 minuscula, 1 digito, 1 simbolo
export function matchContrasena(s) {
  if (s.length < 8) return false
  let tieneMay = false, tieneMen = false, tieneNum = false, tieneSym = false
  for (let i = 0; i < s.length; i++) {
    const c = s[i]
    if (esLetraMayuscula(c)) tieneMay = true
    else if (esLetraMinuscula(c)) tieneMen = true
    else if (esDigito(c)) tieneNum = true
    else if (esSimbolo(c)) tieneSym = true
  }
  return tieneMay && tieneMen && tieneNum && tieneSym
}

// ─── 14. NOMBRE DE USUARIO ─────────────────────────────────
// Empieza con letra, 3-30 chars, solo letras/digitos/._-
export function matchNombreUsuario(s) {
  if (s.length < 3 || s.length > 30) return false
  if (!esLetra(s[0])) return false
  for (let i = 1; i < s.length; i++) {
    const c = s[i]
    if (!esLetraODigito(c) && '._-'.indexOf(c) === -1) return false
  }
  return true
}

// ─── 15. CODIGO POSTAL COLOMBIANO (6 digitos) ─────────────
export function matchCodigoPostal(s) {
  if (s.length !== 6) return false
  for (let i = 0; i < 6; i++) if (!esDigito(s[i])) return false
  return true
}

// ─── 16. HORA ──────────────────────────────────────────────
// HH:MM o HH:MM:SS con am/pm opcional
export function matchHora(s) {
  let i = 0
  const n = s.length
  let hLen = 0
  while (i < n && esDigito(s[i]) && hLen < 2) { hLen++; i++ }
  if (hLen < 1) return false
  if (i >= n || s[i] !== ':') return false
  i++
  if (i + 1 >= n || !esDigito(s[i]) || !esDigito(s[i + 1])) return false
  i += 2
  if (i < n && s[i] === ':') {
    i++
    if (i + 1 >= n || !esDigito(s[i]) || !esDigito(s[i + 1])) return false
    i += 2
  }
  if (i < n) {
    if (s[i] === ' ') i++
    const resto = s.slice(i).toLowerCase()
    if (resto === 'am' || resto === 'pm') i += 2
    else return false
  }
  return i === n
}

// ─── 17. HASHTAG ───────────────────────────────────────────
export function matchHashtag(s) {
  if (s.length < 2 || s[0] !== '#') return false
  const c1 = s[1]
  if (!esLetra(c1) && c1 !== '_') return false
  for (let i = 2; i < s.length; i++) {
    const c = s[i]
    if (!esLetraODigito(c) && c !== '_') return false
  }
  return true
}

// ─── 18. MENCION (@usuario) ────────────────────────────────
export function matchMencion(s) {
  if (s.length < 2 || s[0] !== '@') return false
  if (!esLetra(s[1])) return false
  if (s.length > 31) return false
  for (let i = 2; i < s.length; i++) {
    const c = s[i]
    if (!esLetraODigito(c) && '._'.indexOf(c) === -1) return false
  }
  return true
}

// ─── 19. NOMBRE COMPLETO ───────────────────────────────────
// Al menos dos palabras de 2+ letras (incluyendo tildes y n)
export function matchNombreCompleto(s) {
  const esLetraExtendida = (c) => {
    if (esLetra(c)) return true
    const especiales = 'aeiouAEIOUnNuu'
    return especiales.indexOf(c) !== -1
  }
  const palabras = s.split(' ').filter(p => p.length > 0)
  if (palabras.length < 2) return false
  for (const p of palabras) {
    if (p.length < 2) return false
    for (const c of p) if (!esLetraExtendida(c)) return false
  }
  return true
}

//  MOTOR DE BUSQUEDA EN TEXTO
//  Desliza una ventana por el texto y prueba cada funcion
//  de matching contra subcadenas de longitud variable.

const LIMITES = {
  correo:          [6,   100],
  telefono_co:     [10,  15],
  telefono_fijo:   [7,   14],
  fecha_iso:       [10,  10],
  fecha_slash:     [6,   10],
  fecha_punto:     [8,   10],
  url:             [10,  300],
  cedula_co:       [7,   10],
  placa_co:        [6,   7],
  placa_moto:      [6,   7],
  ip:              [7,   15],
  tarjeta_credito: [16,  19],
  nombre_usuario:  [3,   30],
  codigo_postal_co: [6,   6],
  hora:            [4,   10],
  hashtag:         [2,   50],
  mencion:         [2,   31],
}

const MATCHERS = {
  correo:           matchCorreo,
  telefono_co:      matchTelefonoCo,
  telefono_fijo:    matchTelefonoFijo,
  fecha_iso:        matchFechaISO,
  fecha_slash:      matchFechaSlash,
  fecha_punto:      matchFechaPunto,
  url:              matchURL,
  cedula_co:        matchCedula,
  placa_co:         matchPlacaCarro,
  placa_moto:       matchPlacaMoto,
  ip:               matchIP,
  tarjeta_credito:  matchTarjeta,
  contrasena_segura: matchContrasena,
  nombre_usuario:   matchNombreUsuario,
  codigo_postal_co: matchCodigoPostal,
  hora:             matchHora,
  hashtag:          matchHashtag,
  mencion:          matchMencion,
}

function puedeIniciar(c, patron) {
  if (patron === 'correo' || patron === 'nombre_usuario') return esLetraODigito(c)
  if (patron === 'telefono_co') return c === '+' || c === '3' || c === '5'
  if (patron === 'telefono_fijo') return c === '(' || esDigito(c)
  if (patron === 'fecha_iso' || patron === 'fecha_slash' || patron === 'fecha_punto' || patron === 'cedula_co' || patron === 'ip' || patron === 'tarjeta_credito' || patron === 'codigo_postal_co' || patron === 'hora') return esDigito(c)
  if (patron === 'url') return c === 'h'
  if (patron === 'placa_co' || patron === 'placa_moto') return esLetraMayuscula(c)
  if (patron === 'hashtag') return c === '#'
  if (patron === 'mencion') return c === '@'
  return true
}

/**
 * buscarPatron(texto, nombrePatron)
 * Retorna array de { valor, inicio, fin }
 */
export function buscarPatron(texto, nombrePatron) {
  const matcher = MATCHERS[nombrePatron]
  if (!matcher) return []
  const limites = LIMITES[nombrePatron] || [1, 100]
  const [minLen, maxLen] = limites
  const resultados = []
  const n = texto.length
  let i = 0
  while (i < n) {
    if (!puedeIniciar(texto[i], nombrePatron)) { i++; continue }
    let encontrado = false
    for (let len = Math.min(maxLen, n - i); len >= minLen; len--) {
      const sub = texto.slice(i, i + len)
      if (matcher(sub)) {
        resultados.push({ valor: sub, inicio: i, fin: i + len })
        i += len
        encontrado = true
        break
      }
    }
    if (!encontrado) i++
  }
  return resultados
}

// ─── Busqueda de patron personalizado ──────────────────────

function matchChar(c, p, pi) {
  if (c === undefined) return false
  const pc = p[pi]
  if (pc === '.') return true
  if (pc === '\\') {
    const esc = p[pi + 1]
    if (esc === 'd') return esDigito(c)
    if (esc === 'D') return !esDigito(c)
    if (esc === 'w') return esLetraODigito(c) || c === '_'
    if (esc === 'W') return !(esLetraODigito(c) || c === '_')
    if (esc === 's') return esEspacio(c)
    if (esc === 'S') return !esEspacio(c)
    return c === esc
  }
  if (pc === '[') {
    let j = pi + 1
    let negado = false
    if (j < p.length && p[j] === '^') { negado = true; j++ }
    let dentro = false
    while (j < p.length && p[j] !== ']') {
      if (p[j + 1] === '-' && p[j + 2] && p[j + 2] !== ']') {
        if (c >= p[j] && c <= p[j + 2]) dentro = true
        j += 3
      } else {
        if (c === p[j]) dentro = true
        j++
      }
    }
    return negado ? !dentro : dentro
  }
  return c === pc
}

function saltarClase(p, pi) {
  let j = pi + 1
  while (j < p.length && p[j] !== ']') j++
  return j + 1 - pi
}

function coincide(texto, p, ti, pi) {
  if (pi === p.length) return ti
  const pc = p[pi]
  const siguiente = p[pi + 1]
  const cuantificador = siguiente === '*' || siguiente === '+' || siguiente === '?'
  if (cuantificador) {
    const minRep = siguiente === '+' ? 1 : 0
    const maxRep = siguiente === '?' ? 1 : Infinity
    let rep = 0, tj = ti
    const posiciones = [ti]
    while (rep < maxRep && tj < texto.length && matchChar(texto[tj], p, pi)) {
      tj++; rep++; posiciones.push(tj)
    }
    for (let k = posiciones.length - 1; k >= minRep; k--) {
      const salto = cuantificador ? 2 : 1
      const res = coincide(texto, p, posiciones[k], pi + salto)
      if (res !== -1) return res
    }
    return -1
  }
  if (!matchChar(texto[ti], p, pi)) return -1
  const avance = pc === '[' ? saltarClase(p, pi) : 1
  return coincide(texto, p, ti + 1, pi + avance)
}

export function buscarPatronPersonalizado(texto, patronStr) {
  const resultados = []
  const n = texto.length
  for (let i = 0; i < n; i++) {
    try {
      const fin = coincide(texto, patronStr, i, 0)
      if (fin !== -1 && fin > i) {
        resultados.push({ valor: texto.slice(i, fin), inicio: i, fin })
        i = fin - 1
      }
    } catch { /* ignorar */ }
  }
  return resultados
}

// ─── Mapa de nombres de patron a funcion de validacion ─────
export const VALIDADORES = {
  correo:            matchCorreo,
  telefono_co:       matchTelefonoCo,
  telefono_fijo:     matchTelefonoFijo,
  fecha_iso:         matchFechaISO,
  fecha_slash:       matchFechaSlash,
  fecha_punto:       matchFechaPunto,
  url:               matchURL,
  cedula_co:         matchCedula,
  placa_co:          matchPlacaCarro,
  placa_moto:        matchPlacaMoto,
  ip:                matchIP,
  tarjeta_credito:   matchTarjeta,
  contrasena_segura: matchContrasena,
  nombre_usuario:    matchNombreUsuario,
  codigo_postal_co:  matchCodigoPostal,
  hora:              matchHora,
  hashtag:           matchHashtag,
  mencion:           matchMencion,
  nombre_completo:   matchNombreCompleto,
}
