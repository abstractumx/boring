import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchJournal } from '../api/client'
import type { PizzaJournal } from '../comms/types'
import JournalView from '../comms/JournalView'

export default function JournalPage() {
  const journalF = useCallback(() => fetchJournal(), [])
  const { data } = usePolling<PizzaJournal[]>(journalF, 15000, [])
  return <JournalView pizzas={data} />
}
