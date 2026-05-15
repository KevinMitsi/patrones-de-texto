import { useState, useRef } from 'react'
import { buscarPatron, buscarPatronPersonalizado } from '../motor-patrones.js'

const PATRONES_PREDEFINIDOS = {
  correo: "Correo electronico",
  telefono_co: "Telefono celular colombiano",
  telefono_fijo: "Telefono fijo",
  fecha_iso: "Fecha ISO (YYYY-MM-DD)",
  fecha_slash: "Fecha con slash",
  fecha_punto: "Fecha con punto",
  url: "URL HTTP/HTTPS",
  cedula_co: "Cedula colombiana",
  placa_co: "Placa vehiculo",
  placa_moto: "Placa moto",
  ip: "Direccion IP",
  tarjeta_credito: "Tarjeta credito",
  nombre_usuario: "Nombre de usuario",
  codigo_postal_co: "Codigo postal",
  hora: "Hora",
  hashtag: "Hashtag",
  mencion: "Mencion",
}

const COLORES = [
  '#f87171', '#60a5fa', '#34d399', '#fbbf24',
  '#c084fc', '#f472b6', '#22d3ee', '#a3e635',
]

function buscarEnTexto(texto, patronesSel, personalizados) {
  const res = {}
  for (const nombre of patronesSel) {
    if (nombre.startsWith('personalizado_')) {
      const patronStr = personalizados[nombre]
      if (!patronStr) continue
      const matches = buscarPatronPersonalizado(texto, patronStr)
      res[nombre] = matches.map((m) => [m.valor, m.inicio, m.fin])
    } else {
      const matches = buscarPatron(texto, nombre)
      res[nombre] = matches.map((m) => [m.valor, m.inicio, m.fin])
    }
  }
  return res
}

function generarReporte(resultados) {
  const lineas = []
  for (const [nombre, coincidencias] of Object.entries(resultados)) {
    lineas.push(`Patron: ${nombre} | Coincidencias: ${coincidencias.length}`)
    for (const [match, inicio, fin] of coincidencias) {
      lineas.push(`  - '${match}' (${inicio}, ${fin})`)
    }
    lineas.push('')
  }
  return lineas.join('\n').trim()
}

export default function BuscadorPatrones() {
  const [texto, setTexto] = useState('')
  const [patronesSeleccionados, setPatronesSeleccionados] = useState({})
  const [patronPersonalizado, setPatronPersonalizado] = useState('')
  const [resultados, setResultados] = useState(null)
  const [reporte, setReporte] = useState('')
  const [archivoNombre, setArchivoNombre] = useState('')
  const textAreaRef = useRef(null)

  const alternarPatron = (nombre) => {
    setPatronesSeleccionados((prev) => ({ ...prev, [nombre]: !prev[nombre] }))
  }

  const agregarPatronPersonalizado = () => {
    if (!patronPersonalizado.trim()) return
    const num = Object.keys(patronesSeleccionados).filter(k => k.startsWith('personalizado_')).length + 1
    const nombre = `personalizado_${num}`
    setPatronesSeleccionados((prev) => ({
      ...prev,
      [nombre]: true,
      [`_patron_${nombre}`]: patronPersonalizado.trim(),
    }))
    setPatronPersonalizado('')
  }

  const buscarPatrones = () => {
    const seleccionados = Object.entries(patronesSeleccionados)
      .filter(([k, v]) => v === true && !k.startsWith('_patron_'))
      .map(([k]) => k)

    if (seleccionados.length === 0) {
      setResultados({})
      setReporte('Seleccione al menos un patron para buscar.')
      return
    }

    const personalizados = {}
    for (const nombre of seleccionados) {
      if (nombre.startsWith('personalizado_')) {
        personalizados[nombre] = patronesSeleccionados[`_patron_${nombre}`]
      }
    }

    const res = buscarEnTexto(texto, seleccionados, personalizados)
    setResultados(res)
    setReporte(generarReporte(res))
  }

  const cargarArchivo = () => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = '.txt'
    input.onchange = (e) => {
      const file = e.target.files[0]
      if (file) {
        setArchivoNombre(file.name)
        const reader = new FileReader()
        reader.onload = (ev) => setTexto(ev.target.result)
        reader.readAsText(file)
      }
    }
    input.click()
  }

  const limpiar = () => {
    setTexto('')
    setResultados(null)
    setReporte('')
    setArchivoNombre('')
  }

  const exportarReporte = () => {
    if (!reporte) return
    const blob = new Blob([reporte], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'reporte_patrones.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  const getResaltadoHTML = () => {
    if (!resultados || !texto) return texto
    const spans = []
    let idx = 0
    const colorMap = {}
    let colorIdx = 0
    const todas = []

    for (const [nombre, coincidencias] of Object.entries(resultados)) {
      if (!colorMap[nombre]) {
        colorMap[nombre] = COLORES[colorIdx % COLORES.length]
        colorIdx++
      }
      for (const c of coincidencias) {
        todas.push({ valor: c[0], inicio: c[1], fin: c[2], nombre })
      }
    }
    todas.sort((a, b) => a.inicio - b.inicio)
    if (todas.length === 0) return texto

    const merged = []
    for (const item of todas) {
      if (merged.length > 0 && item.inicio < merged[merged.length - 1].fin) continue
      merged.push(item)
    }

    for (const item of merged) {
      if (item.inicio > idx) spans.push(<span key={`t${idx}`}>{texto.slice(idx, item.inicio)}</span>)
      spans.push(
        <span key={`m${item.inicio}`} className="rounded px-0.5 font-medium"
          style={{ backgroundColor: colorMap[item.nombre], color: '#0f172a' }}
          title={item.nombre}>
          {texto.slice(item.inicio, item.fin)}
        </span>
      )
      idx = item.fin
    }
    if (idx < texto.length) spans.push(<span key={`t${idx}`}>{texto.slice(idx)}</span>)
    return spans
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="lg:col-span-1">
        <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 p-5">
          <h2 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <svg className="w-4 h-4 text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
            Patrones predefinidos
          </h2>
          <div className="space-y-1 max-h-56 overflow-y-auto custom-scrollbar pr-1">
            {Object.entries(PATRONES_PREDEFINIDOS).map(([nombre, desc]) => (
              <label key={nombre}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg cursor-pointer transition-all duration-200 ${
                  patronesSeleccionados[nombre] ? 'bg-indigo-500/15 border border-indigo-500/30' : 'hover:bg-slate-700/30 border border-transparent'
                }`}>
                <input type="checkbox" checked={!!patronesSeleccionados[nombre]}
                  onChange={() => alternarPatron(nombre)}
                  className="w-4 h-4 rounded border-slate-600 text-indigo-500 focus:ring-indigo-500 focus:ring-offset-0 bg-slate-700" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-slate-200 truncate">{nombre}</p>
                  <p className="text-xs text-slate-500 truncate">{desc}</p>
                </div>
              </label>
            ))}
          </div>
          <div className="mt-5 pt-4 border-t border-slate-700/50">
            <h3 className="text-xs font-medium text-slate-400 mb-2">Patron personalizado</h3>
            <div className="flex gap-2">
              <input type="text" value={patronPersonalizado}
                onChange={(e) => setPatronPersonalizado(e.target.value)}
                placeholder="Ingrese expresion regular..."
                className="flex-1 px-3 py-2 bg-slate-700/50 border border-slate-600/50 rounded-lg text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500/50"
                onKeyDown={(e) => e.key === 'Enter' && agregarPatronPersonalizado()} />
              <button onClick={agregarPatronPersonalizado}
                className="px-3 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-sm rounded-lg transition-colors">+</button>
            </div>
          </div>
        </div>
      </div>

      <div className="lg:col-span-2 space-y-6">
        <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-white flex items-center gap-2">
              <svg className="w-4 h-4 text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              Texto de entrada
              {archivoNombre && <span className="text-xs text-slate-500 font-normal ml-2">({archivoNombre})</span>}
            </h2>
          </div>
          <div className="relative">
            {resultados ? (
              <div className="w-full min-h-[200px] bg-slate-900/80 border border-slate-700/50 rounded-lg p-4 text-sm text-slate-200 font-mono leading-relaxed whitespace-pre-wrap break-words">
                {getResaltadoHTML()}
              </div>
            ) : (
              <textarea ref={textAreaRef} value={texto}
                onChange={(e) => setTexto(e.target.value)}
                placeholder="Ingrese o pegue el texto a analizar aqui..."
                className="w-full min-h-[200px] bg-slate-900/80 border border-slate-700/50 rounded-lg p-4 text-sm text-slate-200 font-mono placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500/50 resize-y" />
            )}
          </div>
          <div className="flex flex-wrap gap-2 mt-3">
            <button onClick={cargarArchivo}
              className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-slate-200 text-sm rounded-lg transition-all flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" /></svg>
              Cargar .txt
            </button>
            <button onClick={limpiar}
              className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-slate-200 text-sm rounded-lg transition-all flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
              Limpiar
            </button>
            <button onClick={buscarPatrones}
              className="px-5 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white text-sm rounded-lg transition-all flex items-center gap-2 shadow-lg shadow-indigo-500/25">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
              Buscar patrones
            </button>
          </div>
        </div>

        <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-white flex items-center gap-2">
              <svg className="w-4 h-4 text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
              </svg>
              Resultados
            </h2>
            {reporte && (
              <button onClick={exportarReporte}
                className="px-3 py-1.5 bg-slate-700 hover:bg-slate-600 text-slate-200 text-xs rounded-lg transition-all flex items-center gap-1">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                Exportar
              </button>
            )}
          </div>
          <pre className="w-full min-h-[120px] bg-slate-900/80 border border-slate-700/50 rounded-lg p-4 text-sm text-slate-300 font-mono whitespace-pre-wrap overflow-auto">
            {reporte || 'Los resultados apareceran aqui...'}
          </pre>
        </div>
      </div>
    </div>
  )
}
