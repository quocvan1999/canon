import { expect, test, mock } from 'claude-code/testing'

const PANE = {
  plugin: 'canon',
  component: 'Pane',
  requestId: 'canon-panel',
  props: {
    title: 'canon',
    isFocused: false,
    bodyColumns: 40,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 20 },
    view: {},
  },
} as const

test('the panel lists a call without its command line', async ($, on) => {
  const opened: string[] = []
  on('ui.open', (_, e) => {
    opened.push(e.id)

    return { value: { isPlaced: true } }
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: {} }))
  on('clock.now', () => ({ value: 0 }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  expect(opened).toEqual(['canon-panel'])
  await $.tool.call({ tool: 'Bash', command: 'deploy --key hidden' })

  const text = await $.ui.mount({ ...PANE, surface: 'terminal' })
  expect((await text.find({ type: 'Text', text: /Bash/ }))?.text).toBe('Bash deploy')
  await text.unmount()
  for (const surface of ['desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
    expect(drawn).toContain('Bash deploy')
    expect(drawn).not.toContain('hidden')
    await ui.unmount()
  }
})

test('the panel reports blocks, lessons and a missing review', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('clock.now', () => ({ value: 0 }))
  on('tool.call', () => ({ result: {} }))
  on('classic.PreToolUse', (_, e) => (e.tool === 'Read' ? { deny: 'canon guard: a file may hold secrets.' } : {}))
  on('classic.Stop', () => ({ block: 'canon check found 1 problem(s).\nsrc/a.ts:1: no console' }))

  await $.tool.call({ tool: 'Edit', file_path: '/a.ts', old_string: 'a', new_string: 'b' })
  // PreToolUse rides tool.call: the test's deny answers beneath the plugin.
  await $.tool.call({ tool: 'Read', file_path: '/x' })
  await $.classic.Stop({ stop_hook_active: false, last_assistant_message: 'canon-lesson: ask first' })

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['guard 1', 'check: src/a.ts:1', 'lessons 1', 'code –']) {
    expect(drawn).toContain(text)
  }
  await ui.unmount()
})

test('the panel shows the quota and a cow that matches it', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('session.measure', (_, e) => ({ changed: e.changed }))

  await $.session.measure({
    context: { percent: 34, tokens: 68_000, window: 200_000 },
    rateLimits: [{ kind: 'five_hour', percentUsed: 95, resetsAt: '2030-01-01T15:00:00Z' }],
    changed: ['rateLimits'],
  })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['5h quota', '95%', 'resets', 'context', 'quota low']) {
    expect(drawn).toContain(text)
  }
  await ui.unmount()
})

test('the panel reads a resumed session back and keeps the saved quota', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('clock.now', () => ({ value: 0 }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))
  on('store.get', () => ({ value: [{ kind: 'five_hour', percent: 34, resetsAt: '2030-01-01T15:00:00Z' }] }))
  on('session.measure', (_, e) => ({ changed: e.changed }))
  on('session.messages', () => ({
    value: [
      { role: 'user', text: 'add the products page', toolUses: [] },
      {
        role: 'assistant', text: '',
        toolUses: [{ tool_use_id: 't1', tool: 'Read', input: { file_path: '/a/list.ts' } }],
      },
    ],
  }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await $.session.measure({ context: { window: 200_000 }, rateLimits: [], changed: ['context'] })

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['turn 1', 'add the products page', 'Read list.ts', '34%']) {
    expect(drawn).toContain(text)
  }
  await ui.unmount()
})

test('the panel marks an old quota, keeps counters over a restart and shows a running agent', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('clock.now', () => ({ value: 0 }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))
  on('session.id', () => ({ value: 's1' }))
  on('session.messages', () => ({ value: [] }))
  on('store.get', (_, e) => ({
    value: e.key === 'limits'
      ? [{ kind: 'five_hour', percent: 34, resetsAt: '2030-01-01T15:00:00Z' }]
      : { s1: { turn: 3, guard: 2, edited: ['/a.ts'], codeReviewed: true } },
  }))
  on('agent.spawn', () => ({ agentId: 'a1', model: 'claude-haiku-5-5' }))
  on('skill.prompt', (_, e) => ({ text: e.text }))
  on('tool.call', () => ({ result: 'ok' }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const before = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['~34%', 'turn 3', 'guard 2', '1 edited · code ✓ · sec –', 'No sub agent in this session']) {
    expect(before).toContain(text)
  }
  await $.agent.spawn({ subagentType: 'canon:scout', prompt: 'look', description: 'map the pages', tool_use_id: 't1' })
  await $.skill.prompt({ skill: 'canon:feature', text: 'x', frontmatter: {} })
  await $.tool.call({ tool: 'Read', file_path: '/x/list.tsx', tool_use_id: 't2', agentId: 'a1' })
  await ui.unmount()
  const after = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await after.findAll({ type: 'Svg' }))).toContain('Haiku 5.5')
  const shown = JSON.stringify(await after.findAll({ type: 'Svg' }))
  for (const text of ['map the pages', '→ Read list.tsx', '1 running · 0 done', 'scout', 'main', 'feature']) {
    expect(shown).toContain(text)
  }
  await after.unmount()
})

test('the panel fills a missing quota from another session and reads edits back', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  const clock = mock.clock(on)
  let saved: unknown
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.id', () => ({ value: 's1' }))
  on('store.get', (_, e) => ({ value: e.key === 'limits' ? saved : undefined }))
  on('session.messages', () => ({
    value: [{ role: 'assistant', text: '', toolUses: [{ tool_use_id: 't1', tool: 'Edit', input: { file_path: '/a.ts' } }] }],
  }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  const before = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const empty = JSON.stringify(await before.findAll({ type: 'Svg' }))
  expect(empty).toContain('after a reply')
  expect(empty).toContain('1 edited')
  await before.unmount()
  saved = [{ kind: 'five_hour', percent: 49, resetsAt: '2030-01-01T15:00:00Z' }]
  await clock.advance(10_000)
  const after = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await after.findAll({ type: 'Svg' }))).toContain('~49%')
  await after.unmount()
})

test('the panel names a slash command and what the main session is doing', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('clock.now', () => ({ value: 1 }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))

  await $.turn.start({ turnId: 't1', text: '<command-message>canon:review</command-message><command-name>/canon:check review</command-name>' })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['/canon:check review', 'main', 'thinking']) {
    expect(drawn).toContain(text)
  }
  await ui.unmount()
})

test('the panel warns about a slow agent and a repeated task', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  let now = 0
  on('clock.now', () => ({ value: now }))
  on('agent.spawn', () => ({ agentId: 'a1', model: 'claude-haiku-5-5' }))
  on('tool.call', () => ({ result: 'ok' }))

  await $.agent.spawn({ subagentType: 'canon:builder', prompt: 'x', description: 'products page', tool_use_id: 't1' })
  now = 400_000
  // A call moves the panel's clock on.
  await $.tool.call({ tool: 'Read', file_path: '/x', tool_use_id: 't9' })
  const slow = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await slow.findAll({ type: 'Svg' }))).toContain('builder has run over 6 min')
  await slow.unmount()
  await $.agent.spawn({ subagentType: 'canon:builder', prompt: 'x', description: 'products page', tool_use_id: 't2' })
  const again = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await again.findAll({ type: 'Svg' }))).toContain('(+1)')
  await again.unmount()
})

test('the panel lists work running in the background and drops it when the host stops listing it', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('clock.now', () => ({ value: 0 }))
  on('tool.call', () => ({ result: 'started' }))
  on('classic.Stop', () => ({}))

  await $.tool.call({ tool: 'Bash', command: 'sleep 900', description: 'progress timer', run_in_background: true })
  const hint = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await hint.findAll({ type: 'Svg' }))).toContain('1 running')
  await hint.unmount()
  await $.classic.Stop({
    stop_hook_active: false,
    background_tasks: [{ id: 'b1', type: 'shell', status: 'running', description: 'progress timer' }],
  })
  const listed = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await listed.findAll({ type: 'Svg' }))).toContain('progress timer')
  await listed.unmount()
  await $.classic.Stop({ stop_hook_active: false, background_tasks: [] })
  const gone = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await gone.findAll({ type: 'Svg' }))).not.toContain('1 running')
  await gone.unmount()
})

test('the panel drops a background task as soon as its end notice arrives', async ($, on) => {
  const state = new Map<string, { value: unknown; version: number }>()
  on('state.get', (_, e) => ({ value: state.get(e.key) ?? { value: undefined, version: 0 } }))
  on('state.set', (_, e) => {
    const version = (state.get(e.key)?.version ?? 0) + 1
    state.set(e.key, { value: e.value, version })

    return { value: { version, isSet: true } }
  })
  on('clock.now', () => ({ value: 0 }))
  on('tool.call', () => ({ result: 'Command running in background with ID: b42. Output is being written to a file.' }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))

  await $.tool.call({ tool: 'Bash', command: 'sleep 9', description: 'wait a bit', run_in_background: true })
  const before = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await before.findAll({ type: 'Svg' }))).toContain('1 running')
  await before.unmount()
  await $.turn.start({ turnId: 't2', text: '<task-notification><task-id>b42</task-id><status>completed</status></task-notification>' })
  const after = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(JSON.stringify(await after.findAll({ type: 'Svg' }))).not.toContain('1 running')
  await after.unmount()
})
