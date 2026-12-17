export type PanelCall = {
  id: string
  label: string
  startedAt: number
  ms?: number
  isBlocked?: boolean
  isAgent?: boolean
  tool: string
}

export type PanelAgent = { id: string; type: string; model: string; isDone: boolean }

export type PanelView = {
  head: string
  turn: number
  model: string
  percent?: number
  tokens?: number
  prompt: string
  turnStartedAt: number
  turnMs?: number
  now: number
  counts: Record<string, number>
  limits: { kind: string; percent: number }[]
  usd?: number
  guard: number
  checks: number
  lessons: number
  lastGuard: string
  lastCheck: string
  lastLesson: string
  big: number
  explore: number
  edited: string[]
  codeReviewed: boolean
  securityReviewed: boolean
  warns: { upgraded?: string; scoutLong?: string; leader?: string }
  calls: PanelCall[]
  agents: PanelAgent[]
}

declare module 'claude-code' {
  interface PluginState {
    canon: { panel: Shaped<PanelView> }
  }
}
