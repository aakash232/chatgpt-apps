import { useEffect, useRef, useState } from 'react';
import type {
  View,
  ListCategoriesResult,
  SearchEquipmentResult,
  EquipmentDetailsResult,
} from '../types';

declare global {
  interface Window {
    openai?: {
      toolOutput: unknown;
      toolInput: unknown;
      callTool: (name: string, args: Record<string, unknown>) => Promise<{ structuredContent: unknown }>;
      sendFollowUpMessage?: (opts: { prompt: string }) => Promise<void>;
      requestDisplayMode?: (opts: { mode: string }) => Promise<void>;
      displayMode?: string;
      theme?: string;
      [key: string]: unknown;
    };
  }
}

function detectView(output: unknown): View | null {
  if (!output || typeof output !== 'object') return null;
  const o = output as Record<string, unknown>;
  if ('categories' in o && Array.isArray(o.categories)) {
    return { type: 'categories', data: o as unknown as ListCategoriesResult };
  }
  if ('items' in o && Array.isArray(o.items)) {
    return { type: 'results', data: o as unknown as SearchEquipmentResult };
  }
  if ('sku' in o && 'specs' in o) {
    return { type: 'detail', data: o as unknown as EquipmentDetailsResult };
  }
  return null;
}

export function useWidgetState() {
  const [stack, setStack] = useState<View[]>(() => {
    const initial = detectView(window.openai?.toolOutput);
    return initial ? [initial] : [];
  });

  const isNavigating = useRef(false);

  // Log the full window.openai surface once on mount so we can see every
  // available method/property — useful for debugging ui/message support.
  useEffect(() => {
    console.log('[openai bridge] window.openai =', window.openai);
    if (window.openai) {
      console.log('[openai bridge] keys =', Object.keys(window.openai));
    }
  }, []);

  useEffect(() => {
    const handleMessage = (event: MessageEvent) => {
      if (event.source !== window.parent) return;
      const msg = event.data as Record<string, unknown>;
      if (!msg || msg.jsonrpc !== '2.0') return;
      if (msg.method === 'ui/notifications/tool-result') {
        if (isNavigating.current) return;
        const params = msg.params as Record<string, unknown> | undefined;
        const view = detectView(params?.structuredContent);
        if (view) setStack([view]);
      }
    };

    const handleSetGlobals = (event: Event) => {
      if (isNavigating.current) return;
      const detail = (event as CustomEvent).detail as Record<string, unknown> | undefined;
      const globals = detail?.globals as Record<string, unknown> | undefined;
      const out = globals?.toolOutput ?? window.openai?.toolOutput;
      const view = detectView(out);
      if (view) setStack([view]);
    };

    window.addEventListener('message', handleMessage);
    window.addEventListener('openai:set_globals', handleSetGlobals);
    return () => {
      window.removeEventListener('message', handleMessage);
      window.removeEventListener('openai:set_globals', handleSetGlobals);
    };
  }, []);

  const push = (view: View) => setStack(prev => [...prev, view]);
  const pop = () => setStack(prev => (prev.length > 1 ? prev.slice(0, -1) : prev));

  const navigate = async (toolName: string, args: Record<string, unknown>): Promise<void> => {
    if (!window.openai?.callTool || isNavigating.current) return;
    isNavigating.current = true;
    try {
      const res = await window.openai.callTool(toolName, args);
      const view = detectView(res?.structuredContent);
      if (view) push(view);
    } catch {
      // stay on current view
    } finally {
      isNavigating.current = false;
    }
  };

  return {
    current: stack[stack.length - 1] ?? null,
    canGoBack: stack.length > 1,
    pop,
    navigate,
  };
}

export function useSendMessage() {
  return async (text: string) => {
    if (window.openai?.sendFollowUpMessage) {
      console.log('[sendFollowUpMessage] sending:', text.slice(0, 60));
      await window.openai.sendFollowUpMessage({ prompt: text });
      return;
    }

    // Fallback: raw JSON-RPC postMessage
    console.log('[ui/message] fallback postMessage');
    const payload = {
      jsonrpc: '2.0',
      method: 'ui/message',
      params: { role: 'user', content: [{ type: 'text', text }] },
    };
    window.parent.postMessage(payload, '*');
    if (window.top && window.top !== window.parent) {
      window.top.postMessage(payload, '*');
    }
  };
}
