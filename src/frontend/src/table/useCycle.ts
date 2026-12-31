import { useCallback, useState } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchCycleState, runCycle } from '../api/client'
import type { CycleState } from './types'

// One view of the Orchestrator DAO cycle, shared by the Round Table, the Overview and the footer.
// Polls GET /api/cycle/state; `run` presses "Run cycle" (POST /api/cycle/run).
export function useCycle(intervalMs = 3000) {
  const fetcher = useCallback(() => fetchCycleState() as Promise<CycleState>, [])
  const { data, error, refresh } = usePolling<CycleState | null>(fetcher, intervalMs, null)
  const [busy, setBusy] = useState(false)
  const [runError, setRunError] = useState<string | null>(null)

  const run = useCallback(async () => {
    setBusy(true); setRunError(null)
    try {
      await runCycle()
    } catch (e: any) {
      setRunError(e?.response?.data?.error ?? e?.message ?? 'The cycle could not be started.')
    } finally {
      setBusy(false); refresh()
    }
  }, [refresh])

  return { cycle: data, offline: !!error, run, busy, runError, refresh }
}

// Why "Run cycle" cannot be pressed right now, in plain words; null when it can.
export function runBlocker(cycle: CycleState | null): string | null {
  if (!cycle) return 'Reading the cycle state.'
  if (cycle.running) return 'A cycle is running.'
  if (!cycle.can_run) return 'The console is running without an API key, so no seat can answer. In a terminal, in the project folder, run "make up": it restarts the stack with the key from your .env file.'
  if (!cycle.queue.open) return 'Nothing is waiting. A new message starts its own cycle when you send it.'
  return null
}
