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

/** How long one mood takes to give way to the next, in ms. */
export const FADE_MS = 600

/**
 * `from` is the mood being left, `age` how long ago: the panel redraws mid-fade,
 * so the animation starts that far in and does not replay.
 */
export const headerSvg = (mood: Mood, page: string, from?: Mood, age = 0) => {
  const label = LABELS[mood]
  const image = (of: Mood) => `<image href="${ART[of]}" x="96" y="3" width="168" height="168"/>`
  const sticker = (of: Mood, motion: string) =>
    `<g clip-path="url(#round)"><g class="${motion}">${image(of)}</g></g>`
  const cup = (of: Mood, motion: string) => {
    const path = CUPS[of]

    return path
      ? `<clipPath id="cup-${of}"><path d="${path}"/></clipPath><g class="${motion}"><g clip-path="url(#cup-${of})">${image(of)}</g></g>`
      : ''
  }
  // The old sticker stays solid underneath, so the card never shows through; only its cup, outside the frame, fades out.
  const fade = from === undefined ? '' : `<style>
.in,.out{transform-origin:180px 87px;animation:${FADE_MS}ms ease-in-out -${age}ms both}
.in{animation-name:in}.out{animation-name:out}
@keyframes in{from{opacity:0;transform:scale(1.06)}to{opacity:1;transform:scale(1)}}
@keyframes out{from{opacity:1}to{opacity:0}}
</style>`

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180" width="360" height="180" font-family="-apple-system,Segoe UI,sans-serif">
<rect width="360" height="180" fill="${page}"/>
<defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9d3c0"/><stop offset="1" stop-color="#cfa98f"/></linearGradient></defs>
<rect width="360" height="174" rx="16" fill="url(#wall)"/>
${fade}<clipPath id="round"><circle cx="180" cy="87" r="81"/></clipPath>
${from === undefined ? '' : sticker(from, 'old')}${sticker(mood, 'in')}
<circle cx="180" cy="87" r="78.5" fill="none" stroke="#fff" stroke-width="5"/>
${from === undefined ? '' : cup(from, 'out')}${cup(mood, 'in')}
<rect x="10" y="146" width="${label.length * 6.4 + 18}" height="20" rx="10" fill="#4a3228" fill-opacity=".85"/>
<text x="19" y="160" fill="#fbf1ea" font-size="11" font-weight="700">${label}</text>
</svg>`
}
