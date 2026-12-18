export type PanelCall = {
  id: string
  label: string
  startedAt: number
  ms?: number
  isBlocked?: boolean
  isAgent?: boolean
  tool: string
  agentId?: string
}

export type PanelAgent = { id: string; type: string; model: string; isDone: boolean; startedAt: number
  /** The task it was given, and how it ran. */
  task: string; ms?: number; calls: number; doing: string
  /** The size of its latest request and reply. */
  tokens?: number }

/** Work that keeps running after a turn: a shell command, a monitor, a workflow. */
export type PanelBackground = { id: string; type: string; label: string; startedAt: number }

export type PanelView = {
  head: string
  /** What canon put into this session's context, and the canon skills used in it. */
  applied: string[]
  skills: string[]
  /** The project folder and its git branch. */
  folder?: string
  branch?: string
  turn: number
  model: string
  percent?: number
  tokens?: number
  prompt: string
  turnStartedAt: number
  turnMs?: number
  doneAt?: number
  isAsking?: boolean
  now: number
  counts: Record<string, number>
  limits: { kind: string; percent: number; resetsAt?: string }[]
  /** The limits are what an earlier session saw: no reply has reported them yet. */
  isStale?: boolean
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
  warns: { scoutLong?: string; leader?: string }
  calls: PanelCall[]
  agents: PanelAgent[]
  background: PanelBackground[]
}

declare module 'claude-code' {
  interface PluginState {
    canon: { panel: Shaped<PanelView> }
  }
}
