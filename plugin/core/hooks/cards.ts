// The panel's two drawings (scene, then one info frame) as SVG, so layout and colors are the same everywhere.
import type { PanelView } from '../types'
import { sceneSvg } from './cow'

export const BACKDROP = '#2a1f21'

const CARD = '#3d2d30'
const LINE = '#554043'
const TEXT = '#fbf1ea'
const DIM = '#bfa29c'
const CREAM = '#efd3a3'
const PINK = '#f49a9a'
const YELLOW = '#ffcf3f'
const RED = '#ff7b7b'
const ROWS = 12

const xml = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const cut = (text: string, max: number) => (text.length > max ? `${text.slice(0, max - 1)}…` : text)
const seconds = (ms: number) =>
  ms < 1000 ? `${ms}ms` : ms < 60_000 ? `${(ms / 1000).toFixed(1)}s` : `${Math.floor(ms / 60_000)}m ${Math.floor((ms % 60_000) / 1000)}s`
const thousands = (n: number) => (n < 1000 ? `${n}` : `${(n / 1000).toFixed(1)}K`)
const clock = (ms: number) => new Date(ms).toTimeString().slice(0, 5)
/** `claude-sonnet-5-5` reads as `Sonnet 5.5`. */
const modelName = (id: string) =>
  id.replace(/^claude-(\w)(\w+)-(\d+)-(\d+).*$/, (_, a: string, b: string, major: string, minor: string) =>
    `${a.toUpperCase()}${b} ${major}.${minor}`)

const text = (x: number, y: number, value: string, color = TEXT, size = 12, extra = '') =>
  `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" ${extra}>${xml(value)}</text>`
const right = (y: number, value: string, color = DIM, size = 11) =>
  text(346, y, value, color, size, 'text-anchor="end"')

const glyph = (tool: string) =>
  tool.startsWith('mcp__') ? '⌁' : tool === 'Bash' ? '›_' : tool === 'Agent' ? '◆'
    : ['Edit', 'Write', 'NotebookEdit'].includes(tool) ? '✎' : ['Read', 'Grep', 'Glob'].includes(tool) ? '≡' : '∘'

/** canon's own facts, only the ones that have something to say. */
function canonLines(v: PanelView): [string, string][] {
  const [version, stacks] = v.head.split(' | ')
  const stack = stacks?.replace('stacks: ', '').replace('none detected', 'no stack')
  const summary = [
    version || 'canon',
    stack,
    v.guard > 0 ? `guard ${v.guard}` : '',
    v.checks > 0 ? `check blocks ${v.checks}` : '',
    v.lessons > 0 ? `lessons ${v.lessons}` : '',
  ].filter(Boolean)
  const review = `code review ${v.codeReviewed ? 'done' : 'not run'}${v.securityReviewed ? ' · security done' : ''}`
  const hasScout = v.agents.some(a => a.type === 'canon:scout')
  const warns = [
    v.explore > 0 ? 'Explore used: canon:scout is cheaper' : '',
    v.big > 1 && !hasScout ? `${v.big} large reads and no scout` : '',
    v.warns.upgraded,
    v.warns.scoutLong,
    v.warns.leader,
  ].filter(Boolean) as string[]
  const notes = [
    v.lastGuard && `guard: ${v.lastGuard}`,
    v.lastCheck && `check: ${v.lastCheck}`,
    v.lastLesson && `lesson: ${v.lastLesson}`,
  ].filter(Boolean)

  return [
    [summary.join('  ·  '), DIM],
    ...(v.edited.length > 0 ? [[`${v.edited.length} file(s) edited  ·  ${review}`, DIM] as [string, string]] : []),
    ...notes.map(note => [note, DIM] as [string, string]),
    ...warns.map(warn => [`! ${warn}`, YELLOW] as [string, string]),
  ]
}

function infoSvg(v: PanelView): string {
  const elapsed = v.turnStartedAt === 0 ? '' : seconds(v.turnMs ?? Math.max(0, v.now - v.turnStartedAt))
  // The weekly window is only worth a word when it runs high.
  const quota = v.limits
    .filter(l => l.kind === 'five_hour' || l.percent >= 60)
    .map(l => `${l.kind === 'five_hour' ? '5h' : l.kind === 'seven_day' ? '7d' : 'spend'} ${Math.round(l.percent)}%`)
  const facts = [
    v.model ? modelName(v.model) : 'Main',
    `turn ${v.turn}`,
    v.percent === undefined ? '' : `ctx ${v.tokens === undefined ? '' : `${thousands(v.tokens)} `}(${Math.round(v.percent)}%)`,
    ...quota,
  ].filter(Boolean)
  const shown = v.calls.slice(-ROWS)
  const longest = Math.max(1, ...shown.map(c => c.ms ?? 0))
  let y = 100
  const rows = shown.map(c => {
    y += 21
    const x = c.isAgent ? 26 : 14
    const color = c.isBlocked ? RED : c.ms === undefined ? PINK : TEXT
    const width = Math.max(3, ((c.ms ?? 0) / longest) * 44)

    return (
      text(x, y, glyph(c.tool), c.ms === undefined ? PINK : DIM, 11) +
      text(x + 20, y, cut(`${c.ms === undefined ? '● ' : c.isBlocked ? '✗ ' : ''}${c.label}`, c.isAgent ? 33 : 35), color, 12,
        c.ms === undefined ? 'font-weight="700"' : '') +
      `<rect x="246" y="${y - 5}" width="44" height="2" rx="1" fill="${LINE}"/><rect x="246" y="${y - 5}" width="${width}" height="2" rx="1" fill="${PINK}"/>` +
      right(y, c.ms === undefined ? '…' : seconds(c.ms))
    )
  })
  if (rows.length === 0) rows.push(text(14, (y += 21), 'No tool calls yet', DIM))
  const totals = Object.entries(v.counts).sort((a, b) => b[1] - a[1]).slice(0, 4)
  const foot = totals.length > 0 ? text(14, (y += 26), totals.map(([name, n]) => `${name} ${n}`).join('  ·  '), DIM, 11) : ''
  y += 14
  const rule = `<rect x="14" y="${y}" width="332" height="1" fill="${LINE}"/>`
  y += 4
  const canon = canonLines(v).map(([value, color]) => text(14, (y += 18), cut(value, 56), color, 11))
  const height = y + 14

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 ${height}" width="360" height="${height}" font-family="-apple-system,Segoe UI,sans-serif">` +
    `<rect width="360" height="${height}" rx="14" fill="${CARD}"/>` +
    text(14, 28, cut(v.calls.at(-1)?.label ?? 'Ready', 36), PINK, 14, 'font-weight="700"') +
    right(28, elapsed, TEXT, 12) +
    text(14, 48, facts.join('  ·  '), CREAM, 11) +
    text(14, 72, 'Timeline', DIM, 11) + `<rect x="68" y="68" width="278" height="1" fill="${LINE}"/>` +
    text(14, 93, v.prompt === '' ? '› waiting for a prompt' : `${clock(v.turnStartedAt)} › ${cut(v.prompt, 45)}`, PINK, 11) +
    rows.join('') + foot + rule + canon.join('') +
    '</svg>'
  )
}

export function cards(v: PanelView): { alt: string; source: string }[] {
  const running = v.calls.some(c => c.ms === undefined)
  const mood = v.calls.at(-1)?.isBlocked ? 'blocked' : running ? 'busy' : 'idle'
  const steps = v.calls.slice(-3).map(c => ({ text: c.label, isDone: c.ms !== undefined }))

  return [
    { alt: 'canon cow at work', source: sceneSvg(mood, steps) },
    { alt: 'current turn, timeline and canon status', source: infoSvg(v) },
  ]
}
