// The panel as one framed SVG: the mascot, then equal-width sections, sized to fit the pane.
import type { PanelCall, PanelView } from '../types'
import { FADE_MS, headerSvg } from './cow'
import type { Mood } from './cow'

export const FRAME = '#f6efe7'
const BOX = '#ffffff'
const LINE = '#eadfd4'
const TEXT = '#3f2b22'
const DIM = '#8a7064'
const PINK = '#a85a32'
const GREEN = '#3f7d3a'
const YELLOW = '#a86f00'
const RED = '#c0362c'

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
const AGENTS = 3
/** How long a finished turn keeps the cow celebrating. */
export const DONE_FOR = 60_000
// About one pane row and column in CSS pixels, on the low side: the host gives no pixel size, and a tall frame scrolls.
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

// Line icons on a 16px grid, drawn as paths so every surface shows the same shapes.
const ICONS = {
  chat: 'M2.5 3.5h11v7.5H7l-3 2.5V11H2.5z',
  agents: 'M3 6h10v7H3zM8 6V3M6 9v1M10 9v1M1.5 9v2M14.5 9v2',
  activity: 'M1.5 8.5h3l2-5 3 9 2-4h3',
  gauge: 'M2.5 12a6 6 0 1 1 11 0M8 10l3-3',
  clock: 'M8 2a6 6 0 1 0 0 12a6 6 0 1 0 0-12M8 5v3l2.5 1.5',
  calendar: 'M2.5 3.5h11v10h-11zM2.5 6.5h11M5.5 2v3M10.5 2v3',
  layers: 'M8 2L14.5 5.5L8 9L1.5 5.5zM2.5 9L8 12l5.5-3',
  folder: 'M1.5 4h5l1.5 2h6.5v7h-13z',
  book: 'M8 4C6 2.5 3.5 2.5 2 3v9.5c1.5-.5 4-.5 6 1c2-1.500 4.5-1.5 6-1V3c-1.5-.5-4-.5-6 1v9.500',
  spark: 'M8 1.5l1.8 4.7L14.5 8l-4.7 1.8L8 14.500L6.2 9.8L1.5 8l4.7-1.8z',
  eye: 'M1.5 8C3 5 5.500 3.5 8 3.500S13 5 14.500 8C13 11 10.500 12.500 8 12.500S3 11 1.5 8zM8 6a2 2 0 1 0 0 4a2 2 0 1 0 0-4',
  shield: 'M8 1.5l5.500 2v4c0 3.500-2.500 6-5.500 7c-3-1-5.500-3.500-5.500-7v-4z',
  checks: 'M2.5 2.5h11v11h-11zM5 8l2 2l4-4',
  bulb: 'M8 1.500a4.500 4.500 0 0 0-2.500 8.300V11.500h5V9.800A4.500 4.500 0 0 0 8 1.500M6 14h4',
  ok: 'M8 1.500a6.500 6.500 0 1 0 0 13a6.500 6.500 0 1 0 0-13M5 8l2 2l4-4',
  warn: 'M8 2L15 14H1zM8 6.500v3.500M8 12v.2',
  info: 'M8 1.500a6.500 6.500 0 1 0 0 13a6.500 6.500 0 1 0 0-13M8 7v4M8 5v.2',
  terminal: 'M2 3h12v10H2zM4.500 6l2 2l-2 2M8.500 10.500h3',
  plug: 'M5 2v3M11 2v3M3.500 5h9v2a4.500 4.500 0 0 1-9 0zM8 11.500V14',
  pencil: 'M3 13l.8-3L10.500 3.300l2.200 2.200L6 12.200zM9 5l2 2',
  file: 'M4 1.500h5.500L12.500 4.500v10h-8.500zM9 1.500v3.500h3.500M6 8.500h4M6 11h4',
  dot: 'M8 6a2 2 0 1 0 0 4a2 2 0 1 0 0-4',
}
type Icon = keyof typeof ICONS

/** `y` is the baseline of the text beside it. */
const icon = (name: Icon, x: number, y: number, color = DIM, size = 12) =>
  `<path d="${ICONS[name]}" transform="translate(${x} ${y - size + 2}) scale(${size / 16})" fill="none" stroke="${color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>`

/** A section's heading: its icon and name. */
const title = (name: Icon, top: number, label: string) =>
  icon(name, LEFT, top + 18, PINK) + text(LEFT + 18, top + 18, label, DIM, 11, 'font-weight="700"')

const glyph = (tool: string): Icon =>
  tool.startsWith('mcp__') ? 'plug' : tool === 'Bash' ? 'terminal' : tool === 'Agent' ? 'agents'
    : ['Edit', 'Write', 'NotebookEdit'].includes(tool) ? 'pencil' : ['Read', 'Grep', 'Glob'].includes(tool) ? 'file' : 'dot'

const isWorking = (v: PanelView) => v.turnStartedAt > 0 && v.turnMs === undefined

/** What the main session itself is doing: a sub agent's calls are not its own. */
function mainDoing(v: PanelView): string {
  if (!isWorking(v)) return v.turn === 0 ? 'idle' : 'turn done'
  if (v.isAsking) return 'waiting for you'
  const call = [...v.calls].reverse().find(c => !c.isAgent && c.ms === undefined)
  if (!call) return 'thinking'

  return call.tool === 'Agent' ? 'waiting for a sub agent' : call.label
}

/** A model's name in a pill, placed after `name` drawn bold at 12px. */
function badge(x: number, y: number, label: string): string {
  if (label === '') return ''

  return (
    `<rect x="${x}" y="${y - 11}" width="${Math.round(label.length * 5.2) + 10}" height="15" rx="4" fill="${LINE}"/>` +
    text(x + 5, y, label, TEXT, 10)
  )
}

/**
 * A cow's head: brown and larger for the main session, cream and smaller for a sub agent.
 * Its eyes are open while it works and closed happily when it is done.
 */
function avatar(x: number, y: number, isMain: boolean, isBusy: boolean): string {
  const coat = isMain ? '#a85a32' : '#ecd2b4'
  const eye = (cx: number) =>
    isBusy
      ? `<circle cx="${cx}" cy="12" r="1.9" fill="#3f2b22"/>`
      : `<path d="M${cx - 2.4} 13q2.4-3.4 4.8 0" fill="none" stroke="#3f2b22" stroke-width="1.5" stroke-linecap="round"/>`

  return (
    `<g transform="translate(${x} ${y - 13}) scale(${isMain ? 1.05 : 0.92})">` +
    `<path d="M7 5Q3 4 3 0Q8 0 10 4M21 5Q25 4 25 0Q20 0 18 4" fill="#d9b88f"/>` +
    `<ellipse cx="3" cy="11" rx="4" ry="3" fill="${coat}"/><ellipse cx="25" cy="11" rx="4" ry="3" fill="${coat}"/>` +
    `<ellipse cx="14" cy="13.500" rx="12.500" ry="11" fill="${coat}"/>` +
    (isMain ? '<path d="M5 9q3-6 9-5q1 5-3 7q-5 1-6-2z" fill="#fff"/>' : '') +
    `<ellipse cx="6" cy="17" rx="2.600" ry="1.800" fill="#f2a9a0" opacity=".7"/><ellipse cx="22" cy="17" rx="2.600" ry="1.800" fill="#f2a9a0" opacity=".7"/>` +
    eye(9) + eye(19) +
    `<ellipse cx="14" cy="19" rx="7.500" ry="4.800" fill="#f6c3ba"/>` +
    `<circle cx="11.300" cy="19" r="1.100" fill="#8a4a44"/><circle cx="16.700" cy="19" r="1.100" fill="#8a4a44"/></g>`
  )
}

type Row = { isMain?: boolean; isBusy: boolean; name: string; model: string; time: string; status: string; tokens: string }

/** Two lines: who on which model and how long, then what it does now or how it ended. */
function agentRow(y: number, r: Row): string {
  const name = cut(r.isMain ? r.name : `sub · ${r.name}`, 22)
  const x = LEFT + 34

  return (
    avatar(LEFT, y + 6, r.isMain === true, r.isBusy) +
    text(x, y, name, r.isBusy ? PINK : TEXT, 12, 'font-weight="700"') +
    badge(x + Math.round(name.length * 6.2) + 10, y, r.model) +
    right(y, r.time) +
    text(x, y + 16, cut(r.status, r.tokens ? 36 : 42), r.isBusy ? TEXT : GREEN, 11) +
    right(y + 16, r.tokens, DIM, 10)
  )
}

/** The turn: what was asked, for how long, on which model and since when. */
function turnSection(v: PanelView): Section {
  const elapsed = v.turnStartedAt === 0 ? '' : seconds(v.turnMs ?? Math.max(0, v.now - v.turnStartedAt))
  const facts = [v.model ? modelName(v.model) : 'Main', `turn ${v.turn}`]
  if (v.turnStartedAt > 0) facts.push(`from ${clock(v.turnStartedAt)}`)

  const empty = isWorking(v) ? 'Working' : 'Waiting for a prompt'

  return {
    height: 54,
    body: top =>
      icon('chat', LEFT, top + 23, PINK, 13) +
      text(LEFT + 20, top + 23, v.prompt === '' ? empty : cut(v.prompt, 35), v.prompt === '' ? DIM : TEXT, 13, 'font-weight="700"') +
      right(top + 23, elapsed, v.turnMs === undefined ? PINK : DIM, 12) +
      text(LEFT + 20, top + 42, facts.join(' · '), DIM, 11),
  }
}

/** The main session first, then the sub agents, running ones before the newest finished. */
function agentsSection(v: PanelView): Section {
  const list = [...v.agents].reverse().sort((a, b) => Number(a.isDone) - Number(b.isDone)).slice(0, AGENTS)
  const running = v.agents.filter(a => !a.isDone).length
  const elapsed = v.turnStartedAt === 0 ? '' : seconds(v.turnMs ?? Math.max(0, v.now - v.turnStartedAt))
  const rows: Row[] = [
    {
      isMain: true, isBusy: isWorking(v), name: 'main', model: v.model ? modelName(v.model) : '', time: elapsed,
      status: mainDoing(v), tokens: '',
    },
    ...list.map(a => {
      const time = a.isDone ? a.ms : Math.max(0, v.now - a.startedAt)
      const now = a.isDone ? `done · ${a.calls} steps` : `→ ${a.doing || 'starting'}`

      return {
        isBusy: !a.isDone, name: a.type.replace('canon:', ''), model: a.model ? modelName(a.model) : '',
        time: time === undefined ? '' : seconds(time),
        status: a.task ? `${now} · ${a.task}` : now, tokens: a.tokens === undefined ? '' : thousands(a.tokens),
      }
    }),
  ]
  const empty = v.agents.length === 0

  return {
    height: 26 + rows.length * 36 + (empty ? 18 : 0),
    body: top =>
      title('agents', top, 'agents') +
      right(top + 18, empty ? '' : `${running} running · ${v.agents.length - running} done`, running ? PINK : DIM, 10) +
      rows.map((r, i) => agentRow(top + 38 + i * 36, r)).join('') +
      (empty ? text(LEFT, top + 74, 'No sub agent in this session', DIM, 11) : ''),
  }
}

/** Work still running in the background; no section when there is none. */
function backgroundSection(v: PanelView): Section | undefined {
  const list = v.background.slice(-3)
  if (list.length === 0) return undefined

  return {
    height: 26 + list.length * ROW,
    body: top =>
      title('terminal', top, 'background') +
      right(top + 18, `${v.background.length} running`, PINK, 10) +
      list
        .map((b, i) => {
          const y = top + 42 + i * ROW

          return (
            icon(b.type === 'shell' ? 'terminal' : 'plug', LEFT, y, PINK) +
            text(LEFT + 20, y, cut(b.label, 34), TEXT, 12) +
            right(y, seconds(Math.max(0, v.now - b.startedAt)), PINK, 11)
          )
        })
        .join(''),
  }
}

/** How long a call has run or ran; unknown for one read back from a transcript. */
const spent = (c: PanelCall, now: number) => c.ms ?? Math.max(0, now - c.startedAt)

/** The calls that no longer fit, as one line: how many, of which tools, and their time. */
function earlierRow(y: number, calls: PanelCall[]): string {
  const tools = new Map<string, number>()
  for (const c of calls) {
    const name = c.tool.startsWith('mcp__') ? 'MCP' : c.tool
    tools.set(name, (tools.get(name) ?? 0) + 1)
  }
  const most = [...tools].sort((a, b) => b[1] - a[1]).slice(0, 2).map(([name, n]) => `${name} ${n}`).join(', ')
  const ms = calls.reduce((sum, c) => sum + Math.max(0, c.ms ?? 0), 0)

  return (
    icon('layers', LEFT, y) +
    text(LEFT + 20, y, cut(`${calls.length} earlier steps (${most})`, 40), DIM, 12) +
    right(y, ms > 0 ? seconds(ms) : '')
  )
}

/** `height` is what the other sections leave: it takes as many rows as fit. */
function timelineSection(v: PanelView, height: number): Section {
  const room = Math.floor((height - 12) / ROW)
  const hidden = v.calls.length > room ? v.calls.length - room + 1 : 0
  const shown = v.calls.slice(hidden)
  const longest = Math.max(1, ...shown.map(c => spent(c, v.now)))

  return {
    height,
    body: top =>
      Array.from({ length: room }, (_, i) => {
        const y = top + 21 + i * ROW
        if (hidden > 0 && i === 0) return earlierRow(y, v.calls.slice(0, hidden))
        const c = shown[hidden > 0 ? i - 1 : i]
        if (!c) {
          const empty = i === 0 ? 'No tool calls yet' : '–'

          return icon('dot', LEFT, y, LINE) + text(LEFT + 20, y, empty, i === 0 ? DIM : LINE, 12)
        }
        const x = c.isAgent ? LEFT + 12 : LEFT
        const isRunning = c.ms === undefined
        const color = c.isBlocked ? RED : isRunning ? PINK : TEXT
        const ms = spent(c, v.now)
        const bar = (width: number, fill: string) =>
          `<rect x="242" y="${y - 6}" width="${width}" height="4" rx="2" fill="${fill}"/>`

        return (
          icon(glyph(c.tool), x, y, c.isBlocked ? RED : isRunning ? PINK : DIM) +
          text(x + 20, y, cut(c.label, c.isAgent ? 28 : 30), color, 12, isRunning ? 'font-weight="700"' : '') +
          (c.isBlocked || ms < 0 ? '' : bar(44, LINE) + bar(clamp(Math.round((44 * ms) / longest), 4, 44), isRunning ? PINK : DIM)) +
          right(y, c.isBlocked ? 'blocked' : isRunning ? `${seconds(ms)}…` : ms < 0 ? '' : seconds(ms), c.isBlocked ? RED : DIM)
        )
      }).join(''),
  }
}

/** One labelled bar each for the 5h and 7d quota and the context; a dash until it is known. */
function usageSection(v: PanelView): Section {
  const quota = (kind: string) => {
    const limit = v.limits.find(l => l.kind === kind)

    return {
      name: WINDOWS[kind]!, icon: (kind === 'five_hour' ? 'clock' : 'calendar') as Icon, percent: limit?.percent, note: limit ? resetOf(limit.resetsAt, v.now) : 'after a reply',
      // `~` is what an earlier session last saw.
      mark: v.isStale ? '~' : '',
    }
  }
  const list = [
    quota('five_hour'),
    quota('seven_day'),
    {
      name: 'context', icon: 'gauge' as Icon, percent: v.percent, note: v.tokens === undefined ? '' : `${thousands(v.tokens)} tokens`,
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
          `<rect x="100" y="${y - 7}" width="${width}" height="6" rx="3" fill="${fill}"/>`

        return (
          icon(m.icon, LEFT, y) + text(LEFT + 18, y, m.name, DIM, 11) + bar(116, LINE) +
          (m.percent === undefined ? '' : bar(clamp(percent * 1.16, 6, 116), color)) +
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

/** The mood last drawn and the one before it, so a change fades over. */
let shown: { mood: Mood; from?: Mood; at: number } | undefined

function headerOf(mood: Mood): string {
  if (shown?.mood !== mood) shown = { mood, from: shown?.mood, at: Date.now() }
  const age = Date.now() - shown.at

  return headerSvg(mood, FRAME, age < FADE_MS ? shown.from : undefined, age)
}

/** canon: what it put into this session and what it did here, one line each. */
function canonSection(v: PanelView): Section {
  const [version, stack, kit] = v.head.split(' | ')
  const review = v.edited.length > 0
    ? `${v.edited.length} edited · code ${v.codeReviewed ? '✓' : '–'} · sec ${v.securityReviewed ? '✓' : '–'}`
    : 'nothing edited'
  const stackName = stack?.replace('stacks: ', '') ?? '–'
  const kitName = kit === undefined ? '–' : kit.includes('/canon:setup onboard') ? 'run /canon:setup onboard' : kit.replace('kit: ', '')
  const rows: [Icon, string][] = [
    ['folder', [v.folder, v.branch].filter(Boolean).join(' · ') || '–'],
    ['layers', `stack ${stackName} · kit ${kitName}`],
    ['spark', [...v.applied, ...v.skills].join(' · ') || 'no rules or skills yet'],
    ['eye', review],
  ]

  return {
    height: rows.length * LINE_HEIGHT + 32,
    body: top =>
      title('info', top, 'session') +
      right(top + 18, version || 'canon', DIM, 10) +
      rows
        .map(([mark, value], i) => {
          const y = top + 39 + i * LINE_HEIGHT

          return icon(mark, LEFT, y) + text(LEFT + 18, y, cut(value, 46), TEXT, 12)
        })
        .join(''),
  }
}

const SLOW = 300_000

/** An agent that runs long, or the same task started twice (a retry). */
function agentWarns(v: PanelView): string[] {
  const slow = v.agents.find(a => !a.isDone && v.now - a.startedAt > SLOW)
  const retry = v.agents.find((a, i) => a.task !== '' && v.agents.findIndex(b => b.type === a.type && b.task === a.task) < i)

  return [
    slow ? `${slow.type.replace('canon:', '')} has run over ${Math.floor((v.now - slow.startedAt) / 60_000)} min` : '',
    retry ? `${retry.type.replace('canon:', '')} ran again: ${cut(retry.task, 20)}` : '',
  ]
}

/** What canon stopped or learned here, and the one thing worth attention when there is one. */
function healthSection(v: PanelView): Section {
  const reason =
    (v.lastCheck && `check: ${v.lastCheck}`) ||
    (v.lastGuard && `guard: ${v.lastGuard}`) ||
    (v.lastLesson && `lesson: ${v.lastLesson}`)
  const warns = [
    v.explore > 0 ? 'Explore used: canon:scout is cheaper' : '',
    v.big > 1 && !v.agents.some(a => a.type === 'canon:scout') ? `${v.big} large reads and no scout` : '',
    v.warns.scoutLong,
    v.warns.leader,
    ...agentWarns(v),
  ].filter(Boolean) as string[]
  const more = warns.length > 1 ? `  (+${warns.length - 1})` : ''
  const note: [Icon, string, string] | undefined = warns[0]
    ? ['warn', `${cut(warns[0], 42)}${more}`, YELLOW]
    : reason ? ['info', reason, DIM] : undefined
  const counts: [Icon, string, number, string][] = [
    ['shield', 'guard', v.guard, RED],
    ['checks', 'checks', v.checks, YELLOW],
    ['bulb', 'lessons', v.lessons, GREEN],
  ]

  return {
    height: note ? 50 : 32,
    body: top =>
      counts
        .map(([mark, name, count, hot], i) => {
          const x = LEFT + i * 100

          return icon(mark, x, top + 21, count > 0 ? hot : DIM) + text(x + 18, top + 21, `${name} ${count}`, count > 0 ? TEXT : DIM, 11)
        })
        .join('') +
      (note ? icon(note[0], LEFT, top + 39, note[2]) + text(LEFT + 18, top + 39, cut(note[1], 50), note[2], 11) : ''),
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
  const background = backgroundSection(v)
  const fixed = [turnSection(v), agentsSection(v), usageSection(v), canonSection(v), healthSection(v)]
  const extra = background ? [background] : []
  const others = EDGE * 2 + HEADER + GAP * (6 + extra.length) + [...fixed, ...extra].reduce((sum, section) => sum + section.height, 0)
  const timeline = timelineSection(v, Math.max(3 * ROW + 12, tall - others))
  const [turn, agents, usage, canon, health] = fixed as [Section, Section, Section, Section, Section]
  // The header is a drawing of its own, placed on the same edges as the sections.
  const header = headerOf(moodOf(v))
    .replace('viewBox="0 0 360 180" width="360" height="180"', `viewBox="0 0 360 174" x="${EDGE}" y="${EDGE}" width="${INNER}" height="${HEADER}"`)
  let y = EDGE + HEADER
  const body = [turn, agents, ...extra, timeline, usage, canon, health].map(section => {
    const top = y + GAP
    y = top + section.height

    return `<rect x="${EDGE}" y="${top}" width="${INNER}" height="${section.height}" rx="12" fill="${BOX}"/>${section.body(top)}`
  }).join('')
  const height = y + EDGE
  // A markup wider than any pane: the surface draws it at the pane's width.
  const source =
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${height}" width="${WIDTH * 10}" height="${height * 10}" font-family="-apple-system,Segoe UI,sans-serif">` +
    `<rect width="${WIDTH}" height="${height}" fill="${FRAME}"/>${header}${body}</svg>`

  return [
    {
      alt: 'canon cow, current turn, agents, timeline, quota and canon status',
      source,
      width: height > tall ? Math.round((paneWidth * tall) / height) : undefined,
    },
  ]
}
