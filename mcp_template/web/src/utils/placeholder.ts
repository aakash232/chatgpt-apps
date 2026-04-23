import { CAT_EMOJI } from '../constants/categoryEmojis'

function hashCode(s: string): number {
  let h = 0
  for (let i = 0; i < s.length; i++) h = (Math.imul(31, h) + s.charCodeAt(i)) | 0
  return Math.abs(h)
}

export function makePlaceholder(category: string, sku: string): string {
  const emoji = CAT_EMOJI[category] ?? '🔧'
  const hue = hashCode(sku) % 360
  const bg1 = `hsl(${hue},28%,14%)`
  const bg2 = `hsl(${hue},42%,28%)`
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
    <defs>
      <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="${bg1}"/>
        <stop offset="100%" stop-color="${bg2}"/>
      </linearGradient>
    </defs>
    <rect width="400" height="300" fill="url(#g)"/>
    <text x="200" y="160" text-anchor="middle" dominant-baseline="middle" font-size="100" font-family="system-ui">${emoji}</text>
  </svg>`
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`
}
