#!/usr/bin/env node
// Run UI cases in headless Chrome and save evidence. canon runs this, outside Codex's sandbox (Chrome cannot start in it).
//   node ui-runner.js <cases.js> --base <url> --out <dir> [--storage <file>] [--only id,id] [--headed]
// cases.js: module.exports = [{ id, name, run: async (page, t) => { ... } }]; `t.expect(cond, message)` records a failure,
// `t.note(text)` adds evidence. Each case gets a screenshot, the visible text, console errors and failed requests.
// --storage: JSON { cookies: [], origins: [{ origin, localStorage: [{name, value}] }], session: { key: value } }.
// Needs playwright-core in <canon data>/ui-test (setup ui) and Google Chrome.
const fs = require('fs')
const os = require('os')
const path = require('path')

const arg = (name, fallback) => { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : fallback }
const flag = name => process.argv.includes('--' + name)
const casesFile = process.argv[2]
const base = arg('base')
const out = arg('out')
if (!casesFile || !base || !out) { console.error('usage: node ui-runner.js <cases.js> --base <url> --out <dir> [--storage file] [--only ids] [--headed]'); process.exit(2) }

function load() {
  const data = process.env.CLAUDE_PLUGIN_DATA || path.join(os.homedir(), '.claude/plugins/data/canon-canon')
  for (const dir of [path.join(data, 'ui-test'), path.join(os.homedir(), '.claude/plugins/data/canon-inline/ui-test'), process.cwd()]) {
    try { return require(require.resolve('playwright-core', { paths: [dir] })) } catch (e) { /* next */ }
  }
  console.error('playwright-core not found: run /canon:setup ui'); process.exit(2)
}

;(async () => {
  const { chromium } = load()
  const storage = arg('storage') ? JSON.parse(fs.readFileSync(arg('storage'), 'utf8')) : { cookies: [], origins: [] }
  const only = (arg('only') || '').split(',').filter(Boolean)
  const cases = require(path.resolve(casesFile)).filter(c => !only.length || only.includes(c.id))
  fs.mkdirSync(path.join(out, 'screenshots'), { recursive: true })
  const browser = await chromium.launch({ channel: 'chrome', headless: !flag('headed') })
  const results = []
  for (const c of cases) {
    const context = await browser.newContext({ storageState: { cookies: storage.cookies || [], origins: storage.origins || [] }, viewport: { width: 1360, height: 860 } })
    if (storage.session) await context.addInitScript(s => { for (const k in s) sessionStorage.setItem(k, s[k]) }, storage.session)
    const page = await context.newPage()
    const errors = [], failed = [], notes = [], misses = []
    page.on('console', m => m.type() === 'error' && errors.push(m.text().slice(0, 200)))
    page.on('requestfailed', r => failed.push(r.method() + ' ' + r.url().slice(0, 120)))
    page.on('response', r => r.status() >= 400 && failed.push(r.status() + ' ' + r.request().method() + ' ' + r.url().slice(0, 120)))
    const t = { base, expect: (ok, msg) => { if (!ok) misses.push(msg) }, note: s => notes.push(String(s).slice(0, 600)) }
    const row = { id: c.id, name: c.name }
    const started = Date.now()
    try { await c.run(page, t); row.status = misses.length ? 'fail' : 'pass' } catch (e) { row.status = 'fail'; misses.push('error: ' + e.message.split('\n')[0]) }
    const shot = path.join(out, 'screenshots', c.id + '.png')
    await page.screenshot({ path: shot, fullPage: false }).catch(() => {})
    row.ms = Date.now() - started
    row.url = page.url()
    row.screenshot = fs.existsSync(shot) ? shot : ''
    row.text = (await page.evaluate(() => document.body.innerText).catch(() => '')).slice(0, 1500)
    Object.assign(row, { misses, notes, console_errors: errors.slice(0, 5), failed_requests: failed.slice(0, 8) })
    results.push(row)
    console.log(row.status.toUpperCase().padEnd(5), c.id, misses.join(' | '))
    await context.close()
  }
  await browser.close()
  fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify(results, null, 1))
  console.log('saved', path.join(out, 'results.json'), '-', results.filter(r => r.status === 'pass').length + '/' + results.length, 'pass')
})().catch(e => { console.error('runner error:', e.message); process.exit(1) })
