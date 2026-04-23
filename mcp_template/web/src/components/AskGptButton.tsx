import { useState } from 'react'
import { useSendMessage } from '../hooks/useOpenAI'

type State = 'idle' | 'sending' | 'sent'

interface Props {
  message: string
  label?: string
  className?: string
}

export default function AskGptButton({ message, label = '💬 Ask GPT about this', className }: Props) {
  const sendMessage = useSendMessage()
  const [state, setState] = useState<State>('idle')

  const handleClick = async () => {
    if (state !== 'idle') return
    setState('sending')
    try {
      await sendMessage(message)
      setState('sent')
      // Reset after 3s so the button can be used again if needed
      setTimeout(() => setState('idle'), 5000)
    } catch {
      setState('idle')
    }
  }

  const content = {
    idle:    label,
    sending: '⏳ Sending…',
    sent:    '✓ Sent — check the chat below ↓',
  }[state]

  return (
    <button
      className={`ask-gpt-btn ask-gpt-btn--${state}${className ? ` ${className}` : ''}`}
      onClick={handleClick}
      disabled={state !== 'idle'}
    >
      {content}
    </button>
  )
}
