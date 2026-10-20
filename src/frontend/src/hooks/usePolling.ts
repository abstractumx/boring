import { useState, useEffect, useCallback } from 'react'
export function usePolling<T>(
  fetcher: () => Promise<T>,
  intervalMs = 5000,
  initial: T
): { data: T; loading: boolean; error: string | null; refresh: () => void } {
  const [data, setData] = useState<T>(initial)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const refresh = useCallback(() => {
    fetcher().then(d => { setData(d); setError(null) }).catch(e => setError(String(e))).finally(() => setLoading(false))
  }, [fetcher])
  useEffect(() => { refresh(); const id = setInterval(refresh, intervalMs); return () => clearInterval(id) }, [refresh, intervalMs])
  return { data, loading, error, refresh }
}
