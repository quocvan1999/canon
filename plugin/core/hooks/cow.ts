// The header: the mascot sticker of the working state on its card, with the state's name.
import { ART } from './cow-art'

export type Mood = 'idle' | 'think' | 'read' | 'edit' | 'run' | 'agent' | 'ask' | 'error' | 'done' | 'tired'

const LABELS: Record<Mood, string> = {
  idle: 'resting', think: 'thinking', read: 'reading', edit: 'writing code', run: 'running',
  agent: 'delegating', ask: 'waiting for you', error: 'blocked', done: 'done', tired: 'quota low',
}

/** The cups that stand in front of the frame: that piece of the picture is drawn again over it. */
const CUPS: Partial<Record<Mood, string>> = {
  idle: 'M219 127Q219 123 231 123Q243 123 244 128Q251 128 251 134Q250 141 242 141Q238 147 231 147Q221 146 219 127Z',
  tired: 'M220 143Q222 132 233 132L245 137Q252 143 249 153Q247 156 245 156Q246 163 238 163Q232 162 232 158Q221 154 220 143Z',
}

export const headerSvg = (mood: Mood, page: string) => {
  const label = LABELS[mood]
  const cup = CUPS[mood]
  const picture = (clip: string) =>
    `<image href="${ART[mood]}" x="96" y="3" width="168" height="168" clip-path="url(#${clip})"/>`

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180" width="360" height="180" font-family="-apple-system,Segoe UI,sans-serif">
<rect width="360" height="180" fill="${page}"/>
<defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b47e6d"/><stop offset="1" stop-color="#966162"/></linearGradient></defs>
<rect width="360" height="174" rx="16" fill="url(#wall)"/>
<clipPath id="round"><circle cx="180" cy="87" r="81"/></clipPath>${picture('round')}
<circle cx="180" cy="87" r="78.5" fill="none" stroke="#fff" stroke-width="5"/>
${cup ? `<clipPath id="cup"><path d="${cup}"/></clipPath>${picture('cup')}` : ''}
<rect x="10" y="146" width="${label.length * 6.4 + 18}" height="20" rx="10" fill="#2a1f21" fill-opacity=".75"/>
<text x="19" y="160" fill="#fbf1ea" font-size="11" font-weight="700">${label}</text>
</svg>`
}
