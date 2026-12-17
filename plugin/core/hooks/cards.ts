// The panel as one framed SVG: the mascot, then equal-width sections, sized to fit the pane.
import type { PanelView } from '../types'
import { headerSvg } from './cow'
import type { Mood } from './cow'

const FRAME = '#2a1f21'
const BOX = '#3a2b2e'
const LINE = '#554043'
const TEXT = '#fbf1ea'
const DIM = '#bfa29c'
const PINK = '#f49a9a'
const GREEN = '#9fd08f'
const YELLOW = '#ffcf3f'
const RED = '#ff7b7b'

// One grid for everything: the frame, the section edge, and the text edges inside a section.
const WIDTH = 360
const EDGE = 12
const INNER = WIDTH - EDGE * 2
const LEFT = EDGE + 12
const RIGHT = WIDTH - LEFT
const GAP = 8
const HEADER = Math.round((INNER * 174) / 360)
const ROW = 22
const LINE_HEIGHT = 18
/** How long a finished turn keeps the cow celebrating. */
export const DONE_FOR = 60_000
// About one pane row and column in CSS pixels.
const PANE_ROW = 18
const PANE_COLUMN = 8
// Rows left free below the frame: a frame as tall as the pane still scrolls by the app's padding.
const SPARE_ROWS = 1.5

const xml = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const cut = (text: string, max: number) => (text.length > max ? `${text.slice(0, max - 1)}…` : text)
const clamp = (n: number, low: number, high: number) => Math.min(high, Math.max(low, n))
const seconds = (ms: number) =>
  ms < 1000 ? `${ms}ms` : ms < 60_000 ? `${(ms / 1000).toFixed(1)}s` : `${Math.floor(ms / 60_000)}m ${Math.floor((ms % 60_000) / 1000)}s`
const thousands = (n: number) => (n < 1000 ? `${n}` : `${(n / 1000).toFixed(1)}K`)
const clock = (ms: number) => new Date(ms).toTimeString().slice(0, 5)
const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
const WINDOWS: Record<string, string> = { five_hour: '5h quota', seven_day: '7d quota', spend_limit: 'spend' }
/** When a quota window resets: the time, with the day when it is not within 24 hours. */
function resetOf(iso: string | undefined, now: number): string {
  const at = iso ? Date.parse(iso) : NaN
  if (Number.isNaN(at)) return ''

  return `resets ${at - now < 86_400_000 ? '' : `${WEEKDAYS[new Date(at).getDay()]} `}${clock(at)}`
}
/** `claude-sonnet-5-5` reads as `Sonnet 5.5`. */
const modelName = (id: string) =>
  id.replace(/^claude-(\w)(\w+)-(\d+)-(\d+).*$/, (_, a: string, b: string, major: string, minor: string) =>
    `${a.toUpperCase()}${b} ${major}.${minor}`)

const text = (x: number, y: number, value: string, color = TEXT, size = 12, extra = '') =>
  `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" ${extra}>${xml(value)}</text>`
const right = (y: number, value: string, color = DIM, size = 11) =>
  text(RIGHT, y, value, color, size, 'text-anchor="end"')

/** One section: its box, and a body drawn from the box's top. */
type Section = { height: number; body: (top: number) => string }

const glyph = (tool: string) =>
  tool.startsWith('mcp__') ? '⌁' : tool === 'Bash' ? '›' : tool === 'Agent' ? '◆'
    : ['Edit', 'Write', 'NotebookEdit'].includes(tool) ? '✎' : ['Read', 'Grep', 'Glob'].includes(tool) ? '≡' : '∘'

/** The turn: what was asked, for how long, on which model and since when. */
function turnSection(v: PanelView): Section {
  const elapsed = v.turnStartedAt === 0 ? '' : seconds(v.turnMs ?? Math.max(0, v.now - v.turnStartedAt))
  const facts = [v.model ? modelName(v.model) : 'Main', `turn ${v.turn}`]
  if (v.turnStartedAt > 0) facts.push(`from ${clock(v.turnStartedAt)}`)

  return {
    height: 54,
    body: top =>
      text(LEFT, top + 23, v.prompt === '' ? 'Waiting for a prompt' : cut(v.prompt, 38), v.prompt === '' ? DIM : TEXT, 13, 'font-weight="700"') +
      right(top + 23, elapsed, v.turnMs === undefined ? PINK : DIM, 12) +
      text(LEFT, top + 42, facts.join(' · '), DIM, 11),
  }
}

/** Two agents, two lines each: who and how long, then the task and what it is doing now. */
function agentsSection(v: PanelView): Section {
  // Running ones first, then the newest.
  const list = [...v.agents].reverse().sort((a, b) => Number(a.isDone) - Number(b.isDone))
  const running = v.agents.filter(a => !a.isDone).length

  return {
    height: 96,
    body: top =>
      text(LEFT, top + 18, 'agents', DIM, 11) +
      right(top + 18, v.agents.length === 0 ? '' : `${running} running · ${v.agents.length - running} done`, running ? PINK : DIM, 10) +
      [0, 1]
        .map(i => {
          const a = list[i]
          const y = top + 36 + i * 34
          if (!a) return text(LEFT, y, i === 0 ? 'No agent in this session' : '–', i === 0 ? DIM : LINE, 11)
          const time = a.isDone ? a.ms : Math.max(0, v.now - a.startedAt)
          const name = [a.type.replace('canon:', ''), a.model ? modelName(a.model) : ''].filter(Boolean).join(' · ')
          const doing = a.isDone ? `done · ${a.calls} calls` : `→ ${a.doing || 'starting'}`

          return (
            text(LEFT, y, `${a.isDone ? '✓' : '◆'} ${cut(name, 36)}`, a.isDone ? DIM : PINK, 12, 'font-weight="700"') +
            right(y, time === undefined ? '' : seconds(time)) +
            text(LEFT + 14, y + 15, cut(a.task || 'no description', 28), a.isDone ? DIM : TEXT, 11) +
            right(y + 15, cut(doing, 24), a.isDone ? DIM : TEXT, 10)
          )
        })
        .join(''),
  }
}

/** Always `room` rows, so the panel keeps one shape; a row without a call is a dim dash. */
/** `height` is what the other sections leave: it takes as many rows as fit. */
function timelineSection(v: PanelView, height: number): Section {
  const room = Math.floor((height - 12) / ROW)
  const shown = v.calls.slice(-room)

  return {
    height,
    body: top =>
      Array.from({ length: room }, (_, i) => {
        const c = shown[i]
        const y = top + 21 + i * ROW
        if (!c) {
          const empty = i === 0 ? 'No tool calls yet' : '–'

          return text(LEFT + 6, y, '∘', LINE, 12, 'text-anchor="middle"') + text(LEFT + 20, y, empty, i === 0 ? DIM : LINE, 12)
        }
        const x = c.isAgent ? LEFT + 10 : LEFT
        const color = c.isBlocked ? RED : c.ms === undefined ? PINK : TEXT

        return (
          text(x + 6, y, glyph(c.tool), c.ms === undefined ? PINK : DIM, 12, 'text-anchor="middle"') +
          text(x + 20, y, cut(c.label, c.isAgent ? 34 : 36), color, 12, c.ms === undefined ? 'font-weight="700"' : '') +
          right(y, c.isBlocked ? 'blocked' : c.ms === undefined ? `${seconds(Math.max(0, v.now - c.startedAt))}…` : c.ms < 0 ? '' : seconds(c.ms), c.isBlocked ? RED : DIM)
        )
      }).join(''),
  }
}

/** One labelled bar each for the 5h and 7d quota and the context; a dash until it is known. */
function usageSection(v: PanelView): Section {
  const quota = (kind: string) => {
    const limit = v.limits.find(l => l.kind === kind)

    return {
      name: WINDOWS[kind]!, percent: limit?.percent, note: limit ? resetOf(limit.resetsAt, v.now) : 'after a reply',
      // `~` is what an earlier session last saw.
      mark: v.isStale ? '~' : '',
    }
  }
  const list = [
    quota('five_hour'),
    quota('seven_day'),
    {
      name: 'context', percent: v.percent, note: v.tokens === undefined ? '' : `${thousands(v.tokens)} tokens`,
      mark: '',
    },
  ]

  return {
    height: list.length * LINE_HEIGHT + 14,
    body: top =>
      list.map((m, i) => {
        const y = top + 21 + i * LINE_HEIGHT
        const percent = m.percent ?? 0
        const color = m.percent === undefined || m.mark ? DIM : percent >= 90 ? RED : percent >= 70 ? YELLOW : GREEN
        const bar = (width: number, fill: string) =>
          `<rect x="84" y="${y - 7}" width="${width}" height="6" rx="3" fill="${fill}"/>`

        return (
          text(LEFT, y, m.name, DIM, 11) + bar(132, LINE) +
          (m.percent === undefined ? '' : bar(clamp(percent * 1.32, 6, 132), color)) +
          text(248, y, m.percent === undefined ? '–' : `${m.mark}${Math.round(percent)}%`, color, 11, 'font-weight="700" text-anchor="end"') +
          right(y, m.note, DIM, 10)
        )
      }).join(''),
  }
}

/** What the cow acts out: a question first, then the newest running call, then how the turn ended. */
function moodOf(v: PanelView): Mood {
  const isTired = v.limits.some(l => l.percent >= 90)
  if (v.isAsking) return 'ask'
  const isOver = v.turnStartedAt === 0 || v.turnMs !== undefined
  const isFresh = v.doneAt !== undefined && v.now - v.doneAt < DONE_FOR
  if (v.calls.at(-1)?.isBlocked && (!isOver || isFresh)) return 'error'
  if (isOver) return isFresh ? 'done' : isTired ? 'tired' : 'idle'
  const tool = [...v.calls].reverse().find(c => c.ms === undefined)?.tool
  if (tool === undefined) return isTired ? 'tired' : 'think'
  if (['Read', 'Grep', 'Glob', 'WebFetch', 'WebSearch', 'ToolSearch'].includes(tool)) return 'read'
  if (['Edit', 'Write', 'NotebookEdit'].includes(tool)) return 'edit'

  return tool === 'Agent' ? 'agent' : 'run'
}

/** canon: what it put into this session and what it did here. */
function canonSection(v: PanelView): Section {
  const [version, stack, kit] = v.head.split(' | ')
  const hasScout = v.agents.some(a => a.type === 'canon:scout')
  const review = v.edited.length > 0
    ? `${v.edited.length} edited · review ${v.codeReviewed ? '✓' : '–'} · security ${v.securityReviewed ? '✓' : '–'}`
    : 'nothing edited'
  const reason =
    (v.lastCheck && `check: ${v.lastCheck}`) ||
    (v.lastGuard && `guard: ${v.lastGuard}`) ||
    (v.lastLesson && `lesson: ${v.lastLesson}`)
  const warns = [
    v.explore > 0 ? 'Explore used: canon:scout is cheaper' : '',
    v.big > 1 && !hasScout ? `${v.big} large reads and no scout` : '',
    v.warns.upgraded,
    v.warns.scoutLong,
    v.warns.leader,
  ].filter(Boolean) as string[]
  const more = warns.length > 1 ? `  (+${warns.length - 1})` : ''
  const stackName = stack?.replace('stacks: ', '') ?? '–'
  const kitName = kit === undefined ? '–' : kit.includes('/canon:onboard') ? 'none, run /canon:onboard' : kit.replace('kit: ', '')
  const rows: [string, string][] = [
    ['stack', `${stackName} · kit ${kitName}`],
    ['project', [v.folder, v.branch].filter(Boolean).join(' · ') || '–'],
    ['rules', v.applied.join(' · ') || '–'],
    ['skills', v.skills.join(' · ') || 'none yet'],
    ['review', review],
  ]
  const lines: [string, string][] = [
    [`${version || 'canon'} · guard ${v.guard} · checks ${v.checks} · lessons ${v.lessons}`, DIM],
    warns[0] ? [`! ${cut(warns[0], 46)}${more}`, YELLOW] : [reason || 'no warnings', DIM],
  ]

  return {
    height: (rows.length + lines.length) * LINE_HEIGHT + 14,
    body: top =>
      rows
        .map(([name, value], i) => {
          const y = top + 21 + i * LINE_HEIGHT

          return text(LEFT, y, name, DIM, 11) + text(84, y, cut(value, 44), TEXT, 11)
        })
        .join('') +
      lines
        .map(([value, color], i) => text(LEFT, top + 21 + (rows.length + i) * LINE_HEIGHT, cut(value, 54), color, 11))
        .join(''),
  }
}

export type Card = { alt: string; source: string; width?: number }

/**
 * The frame takes the pane's full width, and is as tall as the pane's shape:
 * the timeline absorbs the difference. A pane too short for three rows gets a narrower frame.
 */
export function cards(v: PanelView, paneRows: number, paneColumns: number): Card[] {
  const paneWidth = paneColumns * PANE_COLUMN
  const tall = Math.floor((WIDTH * (paneRows - SPARE_ROWS) * PANE_ROW) / paneWidth)
  const fixed = [turnSection(v), agentsSection(v), usageSection(v), canonSection(v)]
  const others = EDGE * 2 + HEADER + GAP * 5 + fixed.reduce((sum, section) => sum + section.height, 0)
  const timeline = timelineSection(v, Math.max(3 * ROW + 12, tall - others))
  const [turn, agents, usage, canon] = fixed as [Section, Section, Section, Section]
  // The header is a drawing of its own, placed on the same edges as the sections.
  const header = headerSvg(moodOf(v), FRAME)
    .replace('viewBox="0 0 360 180" width="360" height="180"', `viewBox="0 0 360 174" x="${EDGE}" y="${EDGE}" width="${INNER}" height="${HEADER}"`)
  let y = EDGE + HEADER
  const body = [turn, agents, timeline, usage, canon].map(section => {
    const top = y + GAP
    y = top + section.height

    return `<rect x="${EDGE}" y="${top}" width="${INNER}" height="${section.height}" rx="12" fill="${BOX}"/>${section.body(top)}`
  }).join('')
  const height = y + EDGE
  // A markup wider than any pane: the surface draws it at the pane's width.
  const source =
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${height}" width="${WIDTH * 10}" height="${height * 10}" font-family="-apple-system,Segoe UI,sans-serif">` +
    `<rect width="${WIDTH}" height="${height}" rx="22" fill="${FRAME}"/>${header}${body}</svg>`

  return [
    {
      alt: 'canon cow, current turn, agents, timeline, quota and canon status',
      source,
      width: height > tall ? Math.round((paneWidth * tall) / height) : undefined,
    },
  ]
}
