import { useState } from 'react'
import {
  matchCorreo, matchTelefonoCo, matchContrasena, matchCedula,
  matchNombreUsuario, matchCodigoPostal, matchFechaSlash,
  matchFechaISO, matchURL, matchNombreCompleto,
} from '../motor-patrones.js'

const CAMPOS = [
  { id: 'nombre_completo', label: 'Nombre completo', placeholder: 'Ej: Juan Perez' },
  { id: 'correo', label: 'Correo electronico', placeholder: 'Ej: usuario@dominio.com', type: 'email' },
  { id: 'contrasena', label: 'Contrasena', type: 'password', placeholder: 'Min. 8 caracteres' },
  { id: 'confirmacion_contrasena', label: 'Confirmar contrasena', type: 'password', placeholder: 'Repita la contrasena' },
  { id: 'telefono', label: 'Telefono', placeholder: 'Ej: 3001234567' },
  { id: 'fecha_nacimiento', label: 'Fecha de nacimiento', placeholder: 'DD/MM/AAAA o AAAA-MM-DD' },
  { id: 'cedula', label: 'Cedula', placeholder: 'Ej: 1234567890' },
  { id: 'nombre_usuario', label: 'Nombre de usuario', placeholder: 'Ej: usuario_123' },
  { id: 'url_sitio', label: 'Sitio web (opcional)', placeholder: 'Ej: https://ejemplo.com' },
  { id: 'codigo_postal', label: 'Codigo postal', placeholder: 'Ej: 110111' },
]

function validarCampo(id, valor, contrasenaRef) {
  if (!valor.trim()) return { valido: false, mensaje: 'Campo requerido' }

  if (id === 'confirmacion_contrasena') {
    if (valor !== contrasenaRef) return { valido: false, mensaje: 'No coincide' }
    return { valido: true, mensaje: 'Coincide' }
  }

  if (id === 'contrasena') {
    const valido = matchContrasena(valor)
    return { valido, mensaje: valido ? 'Contrasena segura' : 'Debe tener 8+ caracteres, mayuscula, minuscula, digito y simbolo' }
  }

  if (id === 'fecha_nacimiento') {
    const valido = matchFechaSlash(valor) || matchFechaISO(valor)
    return { valido, mensaje: valido ? 'Fecha valida' : 'Formato invalido (DD/MM/AAAA o AAAA-MM-DD)' }
  }

  if (id === 'url_sitio' && !valor.trim()) {
    return { valido: true, mensaje: 'Opcional' }
  }

  const validadores = {
    nombre_completo: (v) => matchNombreCompleto(v),
    correo: (v) => matchCorreo(v),
    telefono: (v) => matchTelefonoCo(v),
    cedula: (v) => matchCedula(v),
    nombre_usuario: (v) => matchNombreUsuario(v),
    url_sitio: (v) => matchURL(v),
    codigo_postal: (v) => matchCodigoPostal(v),
  }

  const fn = validadores[id]
  if (!fn) return { valido: false, mensaje: 'Tipo no soportado' }

  const valido = fn(valor)
  const mensajesOK = {
    nombre_completo: 'Nombre valido',
    correo: 'Correo valido',
    telefono: 'Telefono valido',
    cedula: 'Cedula valida',
    nombre_usuario: 'Usuario disponible',
    url_sitio: 'URL valida',
    codigo_postal: 'Codigo postal valido',
  }
  const errores = {
    nombre_completo: 'Ingrese nombre y apellido completos',
    correo: 'Correo invalido',
    telefono: 'Telefono invalido',
    cedula: 'Cedula invalida',
    nombre_usuario: 'Debe empezar con letra, 3-30 caracteres',
    url_sitio: 'URL invalida',
    codigo_postal: 'Debe tener 6 digitos',
  }
  return { valido, mensaje: valido ? (mensajesOK[id] || 'Valido') : (errores[id] || 'Invalido') }
}

function calcularFortaleza(pwd) {
  let puntos = 0
  if (pwd.length >= 8) puntos++
  if (/[A-Z]/.test(pwd)) puntos++
  if (/[a-z]/.test(pwd)) puntos++
  if (/[0-9]/.test(pwd)) puntos++
  if (/[!@#$%^&*]/.test(pwd)) puntos = Math.min(4, puntos + 1)
  return Math.min(puntos, 4)
}

export default function FormularioInteractivo() {
  const [valores, setValores] = useState({})
  const [errores, setErrores] = useState({})
  const [tocados, setTocados] = useState({})
  const [fortaleza, setFortaleza] = useState(0)

  const actualizar = (id, valor) => {
    setValores((prev) => ({ ...prev, [id]: valor }))
    setTocados((prev) => ({ ...prev, [id]: true }))

    const ref = id === 'confirmacion_contrasena' ? (valores.contrasena || '') : ''
    const resultado = validarCampo(id, valor, ref)
    setErrores((prev) => ({ ...prev, [id]: resultado }))

    if (id === 'contrasena') setFortaleza(calcularFortaleza(valor))
  }

  const enviarFormulario = () => {
    const nuevosTocados = {}
    const nuevosErrores = {}
    let valido = true

    for (const campo of CAMPOS) {
      nuevosTocados[campo.id] = true
      const valor = valores[campo.id] || ''
      const ref = campo.id === 'confirmacion_contrasena' ? (valores.contrasena || '') : ''
      const resultado = validarCampo(campo.id, valor, ref)
      nuevosErrores[campo.id] = resultado
      if (!resultado.valido) valido = false
    }

    setTocados(nuevosTocados)
    setErrores(nuevosErrores)

    if (valido) alert('Formulario valido! Todos los campos cumplen con los criterios.')
    else alert('Corrija los errores antes de enviar.')
  }

  const barrasFortaleza = [
    { color: 'bg-red-500', label: 'Debil' },
    { color: 'bg-orange-500', label: 'Debil' },
    { color: 'bg-yellow-500', label: 'Media' },
    { color: 'bg-lime-500', label: 'Fuerte' },
    { color: 'bg-green-500', label: 'Muy fuerte' },
  ]

  return (
    <div className="max-w-3xl mx-auto">
      <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 p-6 md:p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
            <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <h2 className="text-lg font-bold text-white">Formulario de validacion</h2>
            <p className="text-xs text-slate-400">Complete todos los campos con datos validos</p>
          </div>
        </div>

        <div className="space-y-5">
          {CAMPOS.map((campo) => {
            const error = errores[campo.id]
            const tocado = tocados[campo.id]
            const valor = valores[campo.id] || ''
            const mostrarError = tocado && error && !error.valido
            const mostrarOK = tocado && error && error.valido

            return (
              <div key={campo.id}>
                <label className="block text-sm font-medium text-slate-300 mb-1.5">{campo.label}</label>
                <div className="relative">
                  <input type={campo.type || 'text'} value={valor}
                    onChange={(e) => actualizar(campo.id, e.target.value)}
                    placeholder={campo.placeholder}
                    className={`w-full px-4 py-2.5 bg-slate-900/80 border rounded-lg text-sm text-white placeholder-slate-600 focus:outline-none focus:ring-2 transition-all ${
                      mostrarError ? 'border-red-500/50 focus:ring-red-500/50'
                        : mostrarOK ? 'border-green-500/50 focus:ring-green-500/50'
                        : 'border-slate-700/50 focus:ring-indigo-500/50 focus:border-indigo-500/50'
                    }`} />
                  {mostrarOK && (
                    <div className="absolute right-3 top-1/2 -translate-y-1/2">
                      <svg className="w-5 h-5 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                      </svg>
                    </div>
                  )}
                </div>
                {tocado && error && (
                  <p className={`mt-1 text-xs ${error.valido ? 'text-green-400' : 'text-red-400'}`}>
                    {error.valido ? '✓ ' : '✗ '}{error.mensaje}
                  </p>
                )}
              </div>
            )
          })}

          <div className="pt-2">
            <label className="block text-sm font-medium text-slate-300 mb-2">Fortaleza de contrasena</label>
            <div className="flex items-center gap-3">
              <div className="flex-1 h-2 bg-slate-700 rounded-full overflow-hidden">
                <div className={`h-full rounded-full transition-all duration-300 ${barrasFortaleza[fortaleza]?.color || 'bg-slate-600'}`}
                  style={{ width: `${(fortaleza / 4) * 100}%` }} />
              </div>
              <span className="text-xs text-slate-400 w-20 text-right">
                {fortaleza}/4 - {barrasFortaleza[fortaleza]?.label || ''}
              </span>
            </div>
          </div>
        </div>

        <button onClick={enviarFormulario}
          className="mt-8 w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-medium rounded-xl transition-all shadow-lg shadow-indigo-500/25 flex items-center justify-center gap-2">
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Enviar formulario
        </button>
      </div>
    </div>
  )
}
