import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { PanelView } from '../types'
import { cards, DONE_FOR, FRAME } from './cards'

const PANE = 'canon-panel'
const EMPTY: PanelView = {
  head: '', applied: [], skills: [], turn: 0, model: '', guard: 0, checks: 0, lessons: 0, lastGuard: '', lastCheck: '',
  lastLesson: '', big: 0, explore: 0, edited: [], codeReviewed: false, securityReviewed: false,
  warns: {}, calls: [], agents: [], background: [], prompt: '', turnStartedAt: 0, now: 0, counts: {}, limits: [],
}
// Change the tag when PanelView changes: it declines what an earlier version stored.
const view = atom({ plugin: 'canon', key: 'panel' } as const, EMPTY, { shape: 'panel-10' })

// The same limits as skills/report/effect.py, so the panel and /canon:report usage agree.
const BIG = 20_000
// Tools that stop and wait for the person.
const ASKS = ['AskUserQuestion', 'ExitPlanMode']
const SCOUT_PROMPT = 100_000
const READERS = ['Read', 'Grep', 'Glob', 'Bash']
const BUILTIN = ['Explore', 'general-purpose']
const WRITERS = ['Edit', 'Write', 'NotebookEdit']
// The lesson hook's filter: nothing link, mail or key shaped.
const UNSAFE = /:\/\/|@\w+\.|[A-Za-z0-9_\-]{32,}|</

/** A short row label that never shows a command line, which may hold a secret. */
function labelOf(e: object): string {
  const input = e as { tool: string; description?: string; command?: string; file_path?: string }
  const tool = input.tool.split('__').pop() ?? input.tool
  const about =
    input.description ?? input.file_path?.split('/').pop() ?? input.command?.trim().split(/\s+/)[0]

  return about ? `${tool} ${about}` : tool
}

/** The prompt as one short line: no injected blocks, and nothing that looks like a secret. */
function promptOf(text: string): string {
  // A slash command arrives as tags only: keep its name and arguments.
  const name = text.match(/<command-name>\/?([^<]+)<\/command-name>/)?.[1]
  const args = text.match(/<command-args>([^<]*)<\/command-args>/)?.[1] ?? ''
  const line = (name ? `/${name} ${args}` : text)
    .replace(/<([a-z_-]+)[^>]*>[\s\S]*?<\/\1>/g, '')
    .replace(/\s+/g, ' ')
    .trim()

  return UNSAFE.test(line) || /pass|secret|token|key/i.test(line) ? '(hidden)' : line.slice(0, 60)
}

const kindOf = (tool: string) => (tool.startsWith('mcp__') ? 'MCP' : tool)
const limitsOf = (list: readonly { kind: string; percentUsed: number; resetsAt?: string }[]) =>
  list.map(l => ({ kind: l.kind, percent: l.percentUsed, resetsAt: l.resetsAt }))
const clip = (text: string) =>(text.split('\n')[0] ?? '').slice(0, 120)
const isAgentOf = (v: PanelView, id: string | undefined, type: string) =>
  v.agents.some(a => a.id === id && a.type === type)

/** `## canon web rules` and the like: how session-start titles what it put in the context. */
function appliedOf(context: string): string[] {
  const titles = context.matchAll(/^(?:## canon (.+)|- ((?:core|[a-z]+) (?:rules|lanes)|kit [^:]+|lessons[^:]*): .+)$/gm)
  const names = [...titles].map(m => {
    const title = m[1] ?? m[2]!
    const name = title.startsWith('kit ') ? 'kit' : title.startsWith('lessons') ? 'lessons'
      : title === 'working lanes' ? 'lanes' : title.replace(' rules', '')

    // Too big to inline: the model was told to read it.
    return m[1] ? name : `${name} (to read)`
  })

  return [...new Set(names)]
}

/** A value the host may not have: the panel shows a dash for it. */
async function attempt<T>(ask: () => Promise<T>): Promise<T | undefined> {
  try {
    return await ask()
  } catch {
    return undefined
  }
}

/** What the transcript cannot give back after a restart, kept per session. */
const KEPT = [
  'turn', 'guard', 'checks', 'lessons', 'lastGuard', 'lastCheck', 'lastLesson',
  'edited', 'codeReviewed', 'securityReviewed', 'skills',
] as const
type Kept = Partial<Pick<PanelView, (typeof KEPT)[number]>>

async function savedSessions($: EngineInterface) {
  return ((await attempt(() => $.store.get('sessions'))) ?? {}) as Record<string, Kept>
}

async function save($: EngineInterface) {
  const id = await attempt(() => $.session.id())
  if (!id) return
  const v = await read($, view)
  const kept = Object.fromEntries(KEPT.map(key => [key, v[key]])) as Kept
  const others = Object.entries(await savedSessions($)).filter(([key]) => key !== id).slice(-9)
  await attempt(() => $.store.set('sessions', Object.fromEntries([...others, [id, kept]])))
}

/** What a session last saw of the quota, without the windows that have reset since. */
async function savedLimits($: EngineInterface, now: number) {
  const seen = (await attempt(() => $.store.get('limits'))) as PanelView['limits'] | undefined

  return (seen ?? []).filter(l => l.resetsAt !== undefined && Date.parse(l.resetsAt) > now)
}

/** Edits, reviews and canon skills as the transcript shows them, for a session nothing was saved for. */
function doneIn(uses: readonly { tool: string; input: object }[]): Kept {
  let edited: string[] = []
  let codeReviewed = false
  let securityReviewed = false
  let skills: string[] = []
  for (const u of uses) {
    const input = u.input as { file_path?: string; subagent_type?: string; skill?: string }
    if (WRITERS.includes(u.tool) && input.file_path) {
      edited = [...new Set([...edited, input.file_path])]
      codeReviewed = securityReviewed = false
    }
    codeReviewed ||= input.subagent_type === 'canon:code-reviewer'
    securityReviewed ||= input.subagent_type === 'canon:security-reviewer'
    const skill = u.tool === 'Skill' && input.skill?.startsWith('canon:') ? input.skill.slice(6) : ''
    if (skill && skill !== 'panel') skills = [...skills.filter(s => s !== skill), skill]
  }

  return { edited, codeReviewed, securityReviewed, skills }
}

/** A resumed session keeps its transcript, not the panel's state: read the turns and calls back. */
async function restore($: EngineInterface) {
  const before = await read($, view)
  if (before.turn > 0 || before.calls.length > 0) return
  const id = await attempt(() => $.session.id())
  const kept = id ? (await savedSessions($))[id] : undefined
  if (kept) await update($, view, v => ({ ...v, ...kept }))
  const rows = await attempt(() => $.session.messages())
  if (!rows || 'deny' in rows) return
  const asked = rows
    .filter(m => m.role === 'user' && !m.toolResults?.length)
    .map(m => promptOf(m.text))
    .filter(line => line !== '')
  if (!kept) {
    const done = doneIn(rows.flatMap(m => m.toolUses))
    await update($, view, v => (v.calls.length > 0 ? v : { ...v, ...done }))
  }
  // Durations are not stored: -1 marks a finished call without one.
  const calls = rows
    .flatMap(m => m.toolUses)
    .map(u => ({ id: u.tool_use_id, tool: u.tool, label: labelOf({ ...u.input, tool: u.tool }), startedAt: 0, ms: -1 }))
  const counts: Record<string, number> = {}
  for (const c of calls) counts[kindOf(c.tool)] = (counts[kindOf(c.tool)] ?? 0) + 1
  await update($, view, v =>
    v.calls.length > 0
      ? v
      : { ...v, turn: kept?.turn ?? asked.length, prompt: asked.at(-1) ?? '', calls: calls.slice(-100), counts },
  )
}

/** What is already known before the first prompt: project, model, context and quota. */
async function loadBasics($: EngineInterface) {
  const root = await attempt(() => $.session.root())
  const git = await attempt(() => $.process.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD']))
  const model = await attempt(() => $.session.model())
  const usage = await attempt(() => $.session.usage())
  const now = (await attempt(() => $.clock.now())) ?? 0
  // Quota is only reported after a reply: until then, what the last session saw and has not reset.
  const limits = usage?.rateLimits.length ? limitsOf(usage.rateLimits) : await savedLimits($, now)
  await update($, view, v => ({
    ...v,
    folder: root?.split('/').pop(),
    branch: git?.exitCode === 0 ? git.stdout.trim() : undefined,
    model: v.model || (model ?? ''),
    percent: usage?.context.percent ?? v.percent,
    tokens: usage?.context.tokens ?? v.tokens,
    limits,
    isStale: !usage?.rateLimits.length,
    now,
  }))
  await restore($)
}

export const register: Register = on => {
  // Opens with every session; /canon:panel close takes it away until the next one.
  on('session.start', async ($, e, next) => {
    await $.ui.open({ id: PANE, title: 'canon' })
    await loadBasics($)
    // Ticks while a turn runs and a minute after; then the cow rests and nothing redraws.
    let ticks = 0
    $.clock.every(1000, async () => {
      const v = await read($, view)
      // No reply here yet: another session may have saved a reading meanwhile.
      if ((v.limits.length === 0 || v.isStale) && ++ticks % 10 === 0) {
        const limits = await savedLimits($, await $.clock.now())
        if (limits.length > 0 && JSON.stringify(limits) !== JSON.stringify(v.limits)) {
          await update($, view, old => ({ ...old, limits, isStale: true }))
        }
      }
      const isResting = v.turnStartedAt === 0 || (v.doneAt !== undefined && v.now - v.doneAt >= DONE_FOR)
      // A background agent can outlast its turn.
      if (isResting && v.agents.every(a => a.isDone)) return
      const now = await $.clock.now()
      await update($, view, old => ({ ...old, now }))
    })

    return next(e)
  })

  // skills/panel is what lists the command; this answers it without a model call.
  on('command.run', { command: 'canon:panel' }, async ($, e) => {
    if (e.args.trim() === 'close') {
      await $.ui.close({ id: PANE })

      return { text: 'canon panel closed.' }
    }
    await loadBasics($)
    const { isPlaced } = await $.ui.open({ id: PANE, title: 'canon' })

    return { text: isPlaced ? 'canon panel opened.' : 'This surface cannot draw the panel.' }
  })

  // The first line of canon's own SessionStart context names the stacks and kit.
  on('classic.SessionStart', async ($, e, next) => {
    if (e.source === 'clear') await update($, view, () => EMPTY)
    const ran = await next(e)
    const head = ran.additionalContext?.join('\n').match(/^canon \S+ \| stacks: .*$/m)?.[0]
    const applied = appliedOf(ran.additionalContext?.join('\n') ?? '')
    if (head) await update($, view, v => ({ ...v, head, applied }))
    if (e.source === 'clear') await loadBasics($)

    return ran
  })

  on('turn.start', async ($, e, next) => {
    // A background task that ended wakes the session with a notice naming it.
    const ended = [...e.text.matchAll(/<task-id>(\w+)<\/task-id>[\s\S]*?<status>(?:completed|failed|killed|stopped)<\/status>/g)].map(m => m[1])
    if (ended.length > 0) await update($, view, v => ({ ...v, background: v.background.filter(b => !ended.includes(b.id)) }))
    if (!e.agentId) {
      const now = await $.clock.now()
      const prompt = promptOf(e.text)
      await update($, view, v => ({
        ...v, turn: v.turn + 1, prompt, turnStartedAt: now, now, turnMs: undefined,
        doneAt: undefined, isAsking: false,
      }))
    }

    return next(e)
  })

  // Every way a skill runs: typed, called by the model, or preloaded.
  on('skill.prompt', async ($, e, next) => {
    const name = e.skill.startsWith('canon:') ? e.skill.slice(6) : ''
    if (name && name !== 'panel') {
      await update($, view, v => ({ ...v, skills: [...v.skills.filter(s => s !== name), name] }))
    }

    return next(e)
  })

  on('turn.step', async function* ($, e, next) {
    if (!e.agentId) {
      const leader = /opus|fable/.test(e.model) ? 'Leader is Opus or Fable: Sonnet costs less' : undefined
      await update($, view, v => ({ ...v, model: e.model, warns: { ...v.warns, leader } }))
    }
    // The id the request really goes to: a spawn may have answered with an alias.
    if (e.agentId) {
      await update($, view, v => ({
        ...v, agents: v.agents.map(a => (a.id === e.agentId ? { ...a, model: e.model } : a)),
      }))
    }
    const ran = yield* next(e)
    const used = ran.usage
    if (e.agentId && used) {
      const prompt =
        used.input_tokens + (used.cache_read_input_tokens ?? 0) + (used.cache_creation_input_tokens ?? 0)
      const tokens = prompt + (used.output_tokens ?? 0)
      await update($, view, v => ({
        ...v, agents: v.agents.map(a => (a.id === e.agentId ? { ...a, tokens } : a)),
      }))
      if (prompt > SCOUT_PROMPT && isAgentOf(await read($, view), e.agentId, 'canon:scout')) {
        const scoutLong = 'A scout request went over 100k tokens (higher price)'
        await update($, view, v => ({ ...v, warns: { ...v.warns, scoutLong } }))
      }
    }

    return ran
  })

  on('session.measure', async ($, e, next) => {
    const { percent, tokens } = e.context
    const limits = limitsOf(e.rateLimits)
    if (limits.length > 0) await attempt(() => $.store.set('limits', limits))
    // A measurement before the first reply has no quota: keep what is already shown.
    await update($, view, v => ({
      ...v, percent, tokens, limits: limits.length > 0 ? limits : v.limits,
      isStale: limits.length > 0 ? false : v.isStale,
    }))

    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    const startedAt = await $.clock.now()
    const call = {
      id: e.tool_use_id, tool: e.tool, label: labelOf(e), startedAt, isAgent: Boolean(e.agentId), agentId: e.agentId,
    }
    const kind = kindOf(e.tool)
    // A command sent to the background: shown at once; the next Stop replaces it with the real list.
    const isBackground = (e as { run_in_background?: boolean }).run_in_background === true
    await update($, view, v => ({
      ...v,
      background: isBackground
        ? [...v.background, { id: e.tool_use_id, type: 'shell', label: call.label, startedAt }].slice(-10)
        : v.background,
      now: startedAt,
      isAsking: ASKS.includes(e.tool),
      calls: [...v.calls, call].slice(-100),
      counts: { ...v.counts, [kind]: (v.counts[kind] ?? 0) + 1 },
      agents: v.agents.map(a => (a.id === e.agentId ? { ...a, calls: a.calls + 1, doing: call.label } : a)),
    }))
    let isBlocked = true
    try {
      const ran = await next(e)
      isBlocked = ran.deny !== undefined
      if (!isBlocked) {
        const path = (e as { file_path?: string }).file_path
        // An edit after a review makes that review stale.
        if (WRITERS.includes(e.tool) && path) {
          await update($, view, v => ({
            ...v,
            edited: v.edited.includes(path) ? v.edited : [...v.edited, path],
            codeReviewed: false,
            securityReviewed: false,
          }))
        }
        const isBig =
          !e.agentId && READERS.includes(e.tool) && JSON.stringify(ran.result ?? '').length >= BIG
        if (isBig) await update($, view, v => ({ ...v, big: v.big + 1 }))
        // The host names the task it started: the notice that it ended uses that id.
        const taskId = isBackground ? JSON.stringify(ran.result ?? '').match(/background with ID: (\w+)/)?.[1] : undefined
        if (taskId) {
          await update($, view, v => ({ ...v, background: v.background.map(b => (b.id === e.tool_use_id ? { ...b, id: taskId } : b)) }))
        }
      }

      return ran
    } finally {
      const ms = (await $.clock.now()) - startedAt
      await update($, view, v => ({
        ...v,
        isAsking: false,
        calls: v.calls.map(c => (c.id === call.id ? { ...c, ms, isBlocked } : c)),
      }))
    }
  })

  // A permission dialog is open until the call it is for ends.
  on('classic.PermissionRequest', async ($, e, next) => {
    await update($, view, v => ({ ...v, isAsking: true }))

    return next(e)
  })

  on('classic.PreToolUse', async ($, e, next) => {
    const ran = await next(e)
    const reason = ran.deny ?? ran.ask
    if (reason?.includes('canon guard')) {
      const lastGuard = clip(reason.replace(/^.*canon guard: /, ''))
      await update($, view, v => ({ ...v, guard: v.guard + 1, lastGuard }))
    }

    return ran
  })

  on('classic.Stop', async ($, e, next) => {
    const ran = await next(e)
    // What still runs after this turn, as the host lists it; a task seen before keeps its start time.
    const tasks = (e as { background_tasks?: { id: string; type: string; description: string; command?: string }[] }).background_tasks ?? []
    const now = await $.clock.now()
    await update($, view, v => ({
      ...v,
      background: tasks.map(task => {
        const label = clip(task.description || task.command?.trim().split(/\s+/)[0] || task.type)
        const known = v.background.find(b => b.id === task.id || b.label.endsWith(task.description))

        return { id: task.id, type: task.type, label, startedAt: known?.startedAt ?? now }
      }),
    }))
    if (ran.block?.includes('canon check')) {
      // The first finding, on the line after the header.
      const lastCheck = clip(ran.block.split('\n')[1] ?? '')
      await update($, view, v => ({ ...v, checks: v.checks + 1, lastCheck }))
    }
    const lesson = e.last_assistant_message
      ?.replace(/```[\s\S]*?```/g, '')
      .match(/^canon-lesson:[ \t]*(\S.*)$/m)?.[1]
    if (lesson && !UNSAFE.test(lesson)) {
      await update($, view, v => ({ ...v, lessons: v.lessons + 1, lastLesson: clip(lesson) }))
    }
    await save($)

    return ran
  })

  on('agent.spawn', async ($, e, next) => {
    const ran = await next(e)
    if (ran.deny === undefined) {
      const id = ran.agentId ?? e.tool_use_id
      const startedAt = await $.clock.now()
      const agent = {
        id, type: e.subagentType, model: ran.model ?? '', isDone: false, startedAt,
        task: promptOf(e.description ?? ''), calls: 0, doing: '',
      }
      await update($, view, v => ({
        ...v,
        agents: [...v.agents, agent].slice(-20),
        explore: v.explore + (BUILTIN.includes(e.subagentType) ? 1 : 0),
      }))
    }

    return ran
  })

  on('turn.complete', async ($, e, next) => {
    if (!e.agentId) {
      const now = await $.clock.now()
      await update($, view, v => ({ ...v, turnMs: e.durationMs, now, doneAt: now, isAsking: false }))
      await save($)
    } else {
      const now = await $.clock.now()
      await update($, view, v => ({
        ...v,
        now,
        agents: v.agents.map(a => (a.id === e.agentId ? { ...a, isDone: true, ms: now - a.startedAt } : a)),
        codeReviewed: v.codeReviewed || isAgentOf(v, e.agentId, 'canon:code-reviewer'),
        securityReviewed: v.securityReviewed || isAgentOf(v, e.agentId, 'canon:security-reviewer'),
      }))
    }

    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const v = await read($, view)
    // The terminal has no vector drawing: it gets the essentials as text.
    if (e.surface === 'terminal') {
      return (
        <Box flexDirection="column">
          <Text bold wrap="truncate">{v.calls.at(-1)?.label ?? 'Ready'}</Text>
          <Text dimColor>{`turn ${v.turn} · guard ${v.guard} · check blocks ${v.checks} · lessons ${v.lessons}`}</Text>
        </Box>
      )
    }
    const { Svg } = $.ui.resolve(e)

    // Exactly the pane's rows: never a scrollbar, and the frame's color down to the last row.
    return (
      <Box flexDirection="column" alignItems="center" height={e.props.scroll.bodyRows} overflow="hidden" backgroundColor={FRAME}>
        {cards(v, e.props.scroll.bodyRows, e.props.bodyColumns).map(c => (
          <Svg source={c.source} alt={c.alt} {...(c.width ? { width: c.width } : {})} />
        ))}
      </Box>
    )
  })
}
