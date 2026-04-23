import { createContext, useContext, type ReactNode } from 'react'
import { useWidgetState } from '../hooks/useOpenAI'
import type { View } from '../types'

interface NavigationContextValue {
  current: View | null
  canGoBack: boolean
  navigate: (tool: string, args: Record<string, unknown>) => Promise<void>
  back: () => void
}

const NavigationContext = createContext<NavigationContextValue | null>(null)

export function NavigationProvider({ children }: { children: ReactNode }) {
  const { current, canGoBack, pop, navigate } = useWidgetState()
  return (
    <NavigationContext.Provider value={{ current, canGoBack, navigate, back: pop }}>
      {children}
    </NavigationContext.Provider>
  )
}

export function useNavigation() {
  const ctx = useContext(NavigationContext)
  if (!ctx) throw new Error('useNavigation must be inside NavigationProvider')
  return ctx
}
