// The header scene: an original baby dairy cow typing at a desk, beside a screen with the latest steps.
export type Mood = 'idle' | 'busy' | 'blocked'
export type Step = { text: string; isDone: boolean }

const INK = '#4a3436'
const SKIN = '#fff6ef'
const PINK = '#ffa8b0'

const loop = (attribute: string, values: string, dur: string) =>
  `<animate attributeName="${attribute}" values="${values}" dur="${dur}" repeatCount="indefinite"/>`
const move = (type: 'translate' | 'rotate', values: string, dur: string) =>
  `<animateTransform attributeName="transform" type="${type}" values="${values}" dur="${dur}" repeatCount="indefinite"/>`

/** A big glossy eye that blinks now and then. */
const shiny = (x: number) =>
  `<ellipse cx="${x}" cy="72" rx="7" ry="9" fill="${INK}">${loop('ry', '9;9;1;9', '4s')}</ellipse><circle cx="${x + 2.5}" cy="68" r="3" fill="#fff"/><circle cx="${x - 2.5}" cy="76" r="1.5" fill="#fff"/>`

const EYES: Record<Mood, string> = {
  idle: `<path d="M-30 74q8-10 16 0M14 74q8-10 16 0" fill="none" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>`,
  busy: shiny(-22) + shiny(22),
  blocked: `${shiny(-22)}${shiny(22)}<path d="M-32 58l14 5M32 58l-14 5" stroke="${INK}" stroke-width="3" stroke-linecap="round"/><path d="M34 82q7 10 0 13t0-13Z" fill="#9fd8f5">${loop('opacity', '0;1;1;0', '1.6s')}</path>`,
}

const HEAD: Record<Mood, [string, string]> = {
  idle: ['-4 0 100;4 0 100;-4 0 100', '5s'],
  busy: ['-5 0 100;5 0 100;-5 0 100', '1.2s'],
  blocked: ['0 0 100;-7 0 100;7 0 100;0 0 100', '0.6s'],
}

// Drawn around x = 0 so it can be placed anywhere; the desk covers it below y = 128.
const cow = (mood: Mood) => {
  const tap = (delay: string) =>
    mood === 'busy'
      ? `<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="0.36s" begin="${delay}" repeatCount="indefinite"/>`
      : ''
  const hoof = (x: number, delay: string) =>
    `<g><rect x="${x - 10}" y="115" width="20" height="17" rx="8.5" fill="${INK}"/>${tap(delay)}</g>`

  return `<ellipse cx="0" cy="130" rx="34" ry="30" fill="${SKIN}"/>
<path d="M18 112q18 4 14 26-18 0-14-26Z" fill="${INK}"/>
<g>${move('rotate', ...HEAD[mood])}
<path d="M-28 26q-10-6-6-18 12 2 16 14Z" fill="#f3c08a"/><path d="M28 26q10-6 6-18-12 2-16 14Z" fill="#f3c08a"/>
<g>${move('rotate', '0 -44 52;-10 -44 52;0 -44 52;0 -44 52', '2.8s')}<ellipse cx="-56" cy="54" rx="18" ry="11" fill="${INK}" transform="rotate(-18 -56 54)"/><ellipse cx="-56" cy="55" rx="10" ry="5.5" fill="${PINK}" transform="rotate(-18 -56 55)"/></g>
<ellipse cx="56" cy="54" rx="18" ry="11" fill="${SKIN}" transform="rotate(18 56 54)"/><ellipse cx="56" cy="55" rx="10" ry="5.5" fill="${PINK}" transform="rotate(18 56 55)"/>
<ellipse cx="0" cy="66" rx="52" ry="46" fill="${SKIN}"/>
<path d="M12 21q32 6 39 38-4 18-18 14-20-6-21-52Z" fill="${INK}"/>
<path d="M-10 22q4-12 12-8 0 6-4 9 8-6 12 1-8 9-20-2Z" fill="${INK}"/>
${EYES[mood]}
<ellipse cx="-35" cy="86" rx="9" ry="5.5" fill="${PINK}" opacity=".8"/><ellipse cx="35" cy="86" rx="9" ry="5.5" fill="${PINK}" opacity=".8"/>
<ellipse cx="0" cy="92" rx="25" ry="16" fill="${PINK}"/>
<ellipse cx="-9" cy="88" rx="3" ry="4" fill="#d9606c"/><ellipse cx="9" cy="88" rx="3" ry="4" fill="#d9606c"/>
<path d="M-7 98q3.5 4 7 0 3.5 4 7 0" fill="none" stroke="#a8444c" stroke-width="2" stroke-linecap="round"/>
<path d="M-50 58C-52 0 52 0 50 58" fill="none" stroke="#efd3a3" stroke-width="7" stroke-linecap="round"/>
<rect x="-57" y="52" width="13" height="30" rx="6.5" fill="#efd3a3"/><rect x="44" y="52" width="13" height="30" rx="6.5" fill="#efd3a3"/>
</g>
<circle cx="0" cy="114" r="7" fill="#ffcf3f"/><path d="M-6 115h12" stroke="#c99413" stroke-width="2"/>
<rect x="-40" y="128" width="80" height="8" rx="3" fill="#cdb9d8"/>
${hoof(-22, '0s')}${hoof(22, '0.18s')}`
}

const xml = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

const stepLine = (step: Step, i: number) => {
  const text = step.text.length > 19 ? `${step.text.slice(0, 18)}…` : step.text

  return `<text x="34" y="${50 + i * 22}" fill="${step.isDone ? '#c9a99f' : '#fff'}" font-family="Menlo,monospace" font-size="11">${step.isDone ? '✓' : '›'} ${xml(text)}</text>`
}

const star = (x: number, y: number, size: number, delay: string) =>
  `<path transform="translate(${x} ${y}) scale(${size})" d="M0-10L3-3H10L4 2 6 9 0 5-6 9-4 2-10-3H-3Z" fill="#ffcf3f"><animate attributeName="opacity" values="1;.25;1" dur="2s" begin="${delay}" repeatCount="indefinite"/></path>`

export const sceneSvg = (mood: Mood, steps: Step[]) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180" width="360" height="180">
<rect width="360" height="180" rx="14" fill="#a87566"/>
${star(206, 28, 0.9, '0s')}${star(338, 40, 1.1, '0.7s')}${star(322, 92, 0.6, '1.3s')}
<rect x="18" y="20" width="178" height="112" rx="12" fill="#efd3a3"/>
<rect x="26" y="28" width="162" height="96" rx="7" fill="${INK}"/>
<path d="M95 132h24l4 14h-32Z" fill="#efd3a3"/>
${steps.slice(-3).map(stepLine).join('')}
<rect x="34" y="106" width="7" height="10" fill="#ffcf3f">${loop('opacity', '1;0;1', '1s')}</rect>
<g transform="translate(270 16)">${cow(mood)}</g>
<path d="M0 148h360v18a14 14 0 0 1-14 14H14A14 14 0 0 1 0 166Z" fill="#8d5f52"/>
<rect x="12" y="144" width="336" height="10" rx="5" fill="#f0d3ac"/>
<path d="M321 130q11 0 9 7t-12 6" fill="none" stroke="#fff6ef" stroke-width="4"/>
<path d="M304 124h19q0 20-9.5 20t-9.5-20Z" fill="#fff6ef"/>
<path d="M310 118q-5-6 0-11t0-10" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round">${loop('opacity', '.1;.8;.1', '2.4s')}</path>
</svg>`
