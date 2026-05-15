import { useState, useMemo } from 'react'
import { VALIDADORES } from '../motor-patrones.js'

const CASOS_PRUEBA = [
  { patron: 'correo', entrada: 'usuario@ejemplo.com', esperado: true },
  { patron: 'correo', entrada: 'nombre.apellido+tag@dominio.co', esperado: true },
  { patron: 'correo', entrada: '@sinusuario.com', esperado: false },
  { patron: 'correo', entrada: 'sin_arroba.com', esperado: false },
  { patron: 'correo', entrada: 'doble@@arroba.com', esperado: false },
  { patron: 'telefono_co', entrada: '3001234567', esperado: true },
  { patron: 'telefono_co', entrada: '+573151234567', esperado: true },
  { patron: 'telefono_co', entrada: '57 300 123 4567', esperado: true },
  { patron: 'telefono_co', entrada: '123456', esperado: false },
  { patron: 'telefono_co', entrada: '+58 3001234567', esperado: false },
  { patron: 'telefono_fijo', entrada: '(1)2345678', esperado: true },
  { patron: 'telefono_fijo', entrada: '1-234567', esperado: true },
  { patron: 'telefono_fijo', entrada: 'abc', esperado: false },
  { patron: 'fecha_iso', entrada: '2024-12-31', esperado: true },
  { patron: 'fecha_iso', entrada: '31-12-2024', esperado: false },
  { patron: 'fecha_slash', entrada: '1/2/2024', esperado: true },
  { patron: 'fecha_slash', entrada: '12/31/24', esperado: true },
  { patron: 'fecha_slash', entrada: '2024/12/31', esperado: false },
  { patron: 'fecha_punto', entrada: '31.12.2024', esperado: true },
  { patron: 'fecha_punto', entrada: '31-12-2024', esperado: false },
  { patron: 'url', entrada: 'https://www.google.com', esperado: true },
  { patron: 'url', entrada: 'http://dominio.com/ruta?x=1', esperado: true },
  { patron: 'url', entrada: 'ftp://archivo.txt', esperado: false },
  { patron: 'cedula_co', entrada: '1234567890', esperado: true },
  { patron: 'cedula_co', entrada: '0123456', esperado: false },
  { patron: 'placa_co', entrada: 'ABC123', esperado: true },
  { patron: 'placa_co', entrada: 'ABC 123', esperado: true },
  { patron: 'placa_co', entrada: '12ABC3', esperado: false },
  { patron: 'placa_moto', entrada: 'ABC12D', esperado: true },
  { patron: 'placa_moto', entrada: 'ABC123', esperado: false },
  { patron: 'ip', entrada: '192.168.1.1', esperado: true },
  { patron: 'ip', entrada: '192.168.1', esperado: false },
  { patron: 'tarjeta_credito', entrada: '4111 1111 1111 1111', esperado: true },
  { patron: 'tarjeta_credito', entrada: '4111-1111-1111-1111', esperado: true },
  { patron: 'tarjeta_credito', entrada: '411111111111', esperado: false },
  { patron: 'nombre_usuario', entrada: 'user_name', esperado: true },
  { patron: 'nombre_usuario', entrada: '1usuario', esperado: false },
  { patron: 'codigo_postal_co', entrada: '110111', esperado: true },
  { patron: 'codigo_postal_co', entrada: '11011', esperado: false },
  { patron: 'hora', entrada: '23:59', esperado: true },
  { patron: 'hora', entrada: '9:05 pm', esperado: true },
  { patron: 'hora', entrada: '99', esperado: false },
  { patron: 'hashtag', entrada: '#hola_mundo', esperado: true },
  { patron: 'hashtag', entrada: 'hola', esperado: false },
  { patron: 'mencion', entrada: '@usuario99', esperado: true },
  { patron: 'mencion', entrada: '@9usuario', esperado: false },
  { patron: 'contrasena_segura', entrada: 'MiClave#1', esperado: true },
  { patron: 'contrasena_segura', entrada: 'sinsimbolo1A', esperado: false },
]

const MAPA_NOMBRES = {
  correo: 'correo',
  telefono_co: 'telefono_co',
  telefono_fijo: 'telefono_fijo',
  fecha_iso: 'fecha_iso',
  fecha_slash: 'fecha_slash',
  fecha_punto: 'fecha_punto',
  url: 'url',
  cedula_co: 'cedula_co',
  placa_co: 'placa_co',
  placa_moto: 'placa_moto',
  ip: 'ip',
  tarjeta_credito: 'tarjeta_credito',
  contrasena_segura: 'contrasena_segura',
  nombre_usuario: 'nombre_usuario',
  codigo_postal_co: 'codigo_postal_co',
  hora: 'hora',
  hashtag: 'hashtag',
  mencion: 'mencion',
}

export default function CasosPrueba() {
  const [ejecutado, setEjecutado] = useState(false)
  const [resultados, setResultados] = useState([])
  const [filtro, setFiltro] = useState('todos')

  const ejecutarPruebas = () => {
    const res = CASOS_PRUEBA.map((caso) => {
      const key = MAPA_NOMBRES[caso.patron]
      const fn = key ? VALIDADORES[key] : undefined
      const obtenido = fn ? fn(caso.entrada) : false
      return { ...caso, obtenido, estado: obtenido === caso.esperado ? 'Paso' : 'Fallo' }
    })
    setResultados(res)
    setEjecutado(true)
  }

  const resultadosFiltrados = useMemo(() => {
    if (filtro === 'todos') return resultados
    return resultados.filter((r) => r.estado === filtro)
  }, [resultados, filtro])

  const stats = useMemo(() => {
    if (!resultados.length) return { total: 0, pasaron: 0, fallaron: 0, porcentaje: 0 }
    const total = resultados.length
    const pasaron = resultados.filter((r) => r.estado === 'Paso').length
    return { total, pasaron, fallaron: total - pasaron, porcentaje: ((pasaron / total) * 100).toFixed(1) }
  }, [resultados])

  const exportarReporte = () => {
    if (!resultados.length) return
    const texto = resultados.map((r) => `${r.patron} | ${r.entrada} | ${r.esperado} | ${r.obtenido} | ${r.estado}`).join('\n')
    const blob = new Blob([texto], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'casos_prueba.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      {ejecutado && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-800/40 backdrop-blur-sm rounded-xl border border-slate-700/50 p-4">
            <p className="text-2xl font-bold text-white">{stats.total}</p>
            <p className="text-xs text-slate-400">Total pruebas</p>
          </div>
          <div className="bg-slate-800/40 backdrop-blur-sm rounded-xl border border-green-700/30 p-4">
            <p className="text-2xl font-bold text-green-400">{stats.pasaron}</p>
            <p className="text-xs text-slate-400">Pasaron</p>
          </div>
          <div className="bg-slate-800/40 backdrop-blur-sm rounded-xl border border-red-700/30 p-4">
            <p className="text-2xl font-bold text-red-400">{stats.fallaron}</p>
            <p className="text-xs text-slate-400">Fallaron</p>
          </div>
          <div className="bg-slate-800/40 backdrop-blur-sm rounded-xl border border-indigo-700/30 p-4">
            <p className="text-2xl font-bold text-indigo-400">{stats.porcentaje}%</p>
            <p className="text-xs text-slate-400">Efectividad</p>
          </div>
        </div>
      )}

      <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button onClick={ejecutarPruebas}
              className="px-5 py-2.5 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white text-sm font-medium rounded-lg transition-all shadow-lg shadow-indigo-500/25 flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {ejecutado ? 'Re-ejecutar pruebas' : 'Ejecutar todas las pruebas'}
            </button>
            {ejecutado && (
              <button onClick={exportarReporte}
                className="px-4 py-2.5 bg-slate-700 hover:bg-slate-600 text-slate-200 text-sm rounded-lg transition-all flex items-center gap-2">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                Exportar
              </button>
            )}
          </div>
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-400">Filtrar:</span>
            <select value={filtro} onChange={(e) => setFiltro(e.target.value)}
              className="px-3 py-1.5 bg-slate-700 border border-slate-600 rounded-lg text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/50">
              <option value="todos">Todos</option>
              <option value="Paso">Pasaron</option>
              <option value="Fallo">Fallaron</option>
            </select>
          </div>
        </div>
      </div>

      <div className="bg-slate-800/40 backdrop-blur-sm rounded-2xl border border-slate-700/50 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-900/60">
                <th className="px-4 py-3 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Patron</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Entrada</th>
                <th className="px-4 py-3 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Esperado</th>
                <th className="px-4 py-3 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Obtenido</th>
                <th className="px-4 py-3 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Estado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/30">
              {ejecutado ? (
                resultadosFiltrados.length > 0 ? (
                  resultadosFiltrados.map((r, i) => (
                    <tr key={i}
                      className={`${r.estado === 'Paso' ? 'hover:bg-green-900/10' : 'hover:bg-red-900/10'} transition-colors`}>
                      <td className="px-4 py-3 text-sm">
                        <span className="px-2 py-0.5 bg-slate-700/50 rounded text-xs font-mono text-slate-300">{r.patron}</span>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-300 font-mono">{r.entrada}</td>
                      <td className="px-4 py-3 text-center">
                        <span className={`text-xs font-mono ${r.esperado ? 'text-green-400' : 'text-red-400'}`}>{r.esperado ? 'true' : 'false'}</span>
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className={`text-xs font-mono ${r.obtenido ? 'text-green-400' : 'text-red-400'}`}>{r.obtenido ? 'true' : 'false'}</span>
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium ${
                          r.estado === 'Paso' ? 'bg-green-500/10 text-green-400 border border-green-500/20' : 'bg-red-500/10 text-red-400 border border-red-500/20'
                        }`}>
                          {r.estado === 'Paso' ? (
                            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
                          ) : (
                            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                          )}
                          {r.estado}
                        </span>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr><td colSpan={5} className="px-4 py-8 text-center text-sm text-slate-500">No hay resultados con el filtro seleccionado</td></tr>
                )
              ) : (
                <tr><td colSpan={5} className="px-4 py-8 text-center text-sm text-slate-500">Haga clic en "Ejecutar todas las pruebas" para comenzar</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
