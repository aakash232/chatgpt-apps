import { useState } from 'react'
import { NavigationProvider, useNavigation } from './context/NavigationContext'
import CategoryBrowser from './views/CategoryBrowser'
import EquipmentResults from './views/EquipmentResults'
import EquipmentDetail from './views/EquipmentDetail'

function FullscreenButton() {
  const [isFs, setIsFs] = useState(false)

  const toggle = async () => {
    if (!window.openai?.requestDisplayMode) return
    try {
      await window.openai.requestDisplayMode({ mode: isFs ? 'inline' : 'fullscreen' })
      setIsFs(f => !f)
    } catch {
      // host may not support this mode
    }
  }

  if (!window.openai?.requestDisplayMode) return null

  return (
    <button
      className="fullscreen-btn"
      onClick={toggle}
      title={isFs ? 'Exit fullscreen' : 'Expand to fullscreen'}
    >
      {isFs ? '⊠' : '⛶'}
    </button>
  )
}

function Views() {
  const { current } = useNavigation()

  if (!current) return <div className="loading-state">Loading…</div>

  if (current.type === 'categories') return <CategoryBrowser data={current.data} />
  if (current.type === 'results')   return <EquipmentResults data={current.data} />
  if (current.type === 'detail')    return <EquipmentDetail data={current.data} />
  return null
}

export default function App() {
  return (
    <NavigationProvider>
      <Views />
      <FullscreenButton />
    </NavigationProvider>
  )
}
