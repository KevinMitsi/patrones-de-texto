import { useState } from 'react'
import BuscadorPatrones from './components/BuscadorPatrones'
import FormularioInteractivo from './components/FormularioInteractivo'
import CasosPrueba from './components/CasosPrueba'
import './App.css'

const TABS = [
  { id: 'buscador', label: 'Busqueda en texto' },
  { id: 'formulario', label: 'Formulario interactivo' },
  { id: 'pruebas', label: 'Casos de prueba' },
]

function App() {
  const [tabActiva, setTabActiva] = useState('buscador')

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-indigo-950">
      {/* Header */}
      <header className="border-b border-indigo-500/20 bg-slate-950/60 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-14">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/25">
                <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <h1 className="text-base font-bold text-white">Validador de Patrones</h1>
            </div>
            <div className="hidden sm:flex items-center gap-2 text-xs text-slate-500">
              <span className="px-3 py-1 rounded-full bg-indigo-500/10 text-indigo-300 border border-indigo-500/20">
                Python + React
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Navegacion de pestañas */}
      <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6">
        <div className="flex gap-1 bg-slate-800/50 p-1 rounded-xl border border-slate-700/50">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setTabActiva(tab.id)}
              className={`flex-1 px-4 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                tabActiva === tab.id
                  ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/25'
                  : 'text-slate-400 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </nav>

      {/* Contenido */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {tabActiva === 'buscador' && <BuscadorPatrones />}
        {tabActiva === 'formulario' && <FormularioInteractivo />}
        {tabActiva === 'pruebas' && <CasosPrueba />}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-xs text-slate-600">
            Proyecto de busqueda y validacion de patrones en textos y sistemas interactivos
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
