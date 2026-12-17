import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { PanelView } from '../types'
import { BACKDROP, cards } from './cards'

const PANE = 'canon-panel'
const EMPTY: PanelView = {
  head: '', turn: 0, model: '', guard: 0, checks: 0, lessons: 0, lastGuard: '', lastCheck: '',
  lastLesson: '', big: 0, explore: 0, edited: [], codeReviewed: false, securityReviewed: false,
  warns: {}, calls: [], agents: [], prompt: '', turnStartedAt: 0, now: 0, counts: {}, limits: [],
}
// Change the tag when PanelView changes: it declines what an earlier version stored.
const view = atom({ plugin: 'canon', key: 'panel' } as const, EMPTY, { shape: 'panel-4' })

// The same limits as skills/usage/effect.py, so the panel and /canon:usage agree.
const BIG = 20_000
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
  const line = text
    .replace(/<([a-z_-]+)[^>]*>[\s\S]*?<\/\1>/g, '')
    .replace(/\s+/g, ' ')
    .trim()

  return UNSAFE.test(line) || /pass|secret|token|key/i.test(line) ? '(hidden)' : line.slice(0, 60)
}

const kindOf = (tool: string) => (tool.startsWith('mcp__') ? 'MCP' : tool)
const clip = (text: string) =>(text.split('\n')[0] ?? '').slice(0, 120)
const isAgentOf = (v: PanelView, id: string | undefined, type: string) =>
  v.agents.some(a => a.id === id && a.type === type)

export const register: Register = on => {
  // Opens with every session; /canon:panel close takes it away until the next one.
  on('session.start', async ($, e, next) => {
    await $.ui.open({ id: PANE, title: 'canon', backgroundColor: BACKDROP })
    // Ticks the elapsed time while a turn runs; an idle session redraws nothing.
    $.clock.every(1000, async () => {
      const v = await read($, view)
      if (v.turnStartedAt === 0 || v.turnMs !== undefined) return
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
    const { isPlaced } = await $.ui.open({ id: PANE, title: 'canon', backgroundColor: BACKDROP })

    return { text: isPlaced ? 'canon panel opened.' : 'This surface cannot draw the panel.' }
  })

  // The first line of canon's own SessionStart context names the stacks and kit.
  on('classic.SessionStart', async ($, e, next) => {
    if (e.source === 'clear') await update($, view, () => EMPTY)
    const ran = await next(e)
    const head = ran.additionalContext?.join('\n').match(/^canon \S+ \| stacks: .*$/m)?.[0]
    if (head) await update($, view, v => ({ ...v, head }))

    return ran
  })

  on('turn.start', async ($, e, next) => {
    if (!e.agentId) {
      const now = await $.clock.now()
      const prompt = promptOf(e.text)
      await update($, view, v => ({
        ...v, turn: v.turn + 1, prompt, turnStartedAt: now, now, turnMs: undefined,
      }))
    }

    return next(e)
  })

  on('turn.step', async function* ($, e, next) {
    if (!e.agentId) {
      const leader = /opus|fable/.test(e.model) ? 'Leader is Opus or Fable: Sonnet costs less' : undefined
      await update($, view, v => ({ ...v, model: e.model, warns: { ...v.warns, leader } }))
    }
    const ran = yield* next(e)
    const used = ran.usage
    if (e.agentId && used) {
      const prompt =
        used.input_tokens + (used.cache_read_input_tokens ?? 0) + (used.cache_creation_input_tokens ?? 0)
      if (prompt > SCOUT_PROMPT && isAgentOf(await read($, view), e.agentId, 'canon:scout')) {
        const scoutLong = 'A scout request went over 100k tokens (higher price)'
        await update($, view, v => ({ ...v, warns: { ...v.warns, scoutLong } }))
      }
    }

    return ran
  })

  on('session.measure', async ($, e, next) => {
    const { percent, tokens } = e.context
    const limits = e.rateLimits.map(l => ({ kind: l.kind, percent: l.percentUsed }))
    await update($, view, v => ({ ...v, percent, tokens, limits, usd: e.cost?.usd }))

    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    const startedAt = await $.clock.now()
    const call = {
      id: e.tool_use_id, tool: e.tool, label: labelOf(e), startedAt, isAgent: Boolean(e.agentId),
    }
    const kind = kindOf(e.tool)
    await update($, view, v => ({
      ...v,
      now: startedAt,
      calls: [...v.calls, call].slice(-100),
      counts: { ...v.counts, [kind]: (v.counts[kind] ?? 0) + 1 },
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
      }

      return ran
    } finally {
      const ms = (await $.clock.now()) - startedAt
      await update($, view, v => ({
        ...v,
        calls: v.calls.map(c => (c.id === call.id ? { ...c, ms, isBlocked } : c)),
      }))
    }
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

    return ran
  })

  on('agent.spawn', async ($, e, next) => {
    const ran = await next(e)
    if (ran.deny === undefined) {
      const id = ran.agentId ?? e.tool_use_id
      const agent = { id, type: e.subagentType, model: ran.model, isDone: false }
      const isUpgraded = e.subagentType === 'canon:builder' && e.model !== undefined
      await update($, view, v => ({
        ...v,
        agents: [...v.agents, agent].slice(-5),
        explore: v.explore + (BUILTIN.includes(e.subagentType) ? 1 : 0),
        warns: isUpgraded ? { ...v.warns, upgraded: `Builder was run on ${ran.model}` } : v.warns,
      }))
    }

    return ran
  })

  on('turn.complete', async ($, e, next) => {
    if (!e.agentId) await update($, view, v => ({ ...v, turnMs: e.durationMs }))
    else {
      await update($, view, v => ({
        ...v,
        agents: v.agents.map(a => (a.id === e.agentId ? { ...a, isDone: true } : a)),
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

    return (
      <Box flexDirection="column" gap={1}>
        {cards(v).map(c => (
          <Svg source={c.source} alt={c.alt} />
        ))}
      </Box>
    )
  })
}
