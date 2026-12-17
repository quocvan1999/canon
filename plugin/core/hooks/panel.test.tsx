import { expect, test } from 'claude-code/testing'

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
  on('classic.PreToolUse', () => ({ deny: 'canon guard: a file may hold secrets.' }))
  on('classic.Stop', () => ({ block: 'canon check found 1 problem(s).\nsrc/a.ts:1: no console' }))

  await $.tool.call({ tool: 'Edit', file_path: '/a.ts', old_string: 'a', new_string: 'b' })
  // PreToolUse rides tool.call: the test's deny answers beneath the plugin.
  await $.tool.call({ tool: 'Read', file_path: '/x' })
  await $.classic.Stop({ stop_hook_active: false, last_assistant_message: 'canon-lesson: ask first' })

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const drawn = JSON.stringify(await ui.findAll({ type: 'Svg' }))
  for (const text of ['guard: a file may', 'check: src/a.ts:1', 'lesson: ask first', 'code review not run']) {
    expect(drawn).toContain(text)
  }
  await ui.unmount()
})
