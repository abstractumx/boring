// Hash routing: #/section/tab/arg. Enough for a console with no server-side routes.
import { useEffect, useState } from 'react'

export const go = (path: string) => { window.location.hash = `/${path}` }

export function useHashPath(): string[] {
  const read = () => window.location.hash.replace(/^#\/?/, '').split('/').filter(Boolean).map(decodeURIComponent)
  const [path, setPath] = useState(read)
  useEffect(() => {
    const on = () => setPath(read())
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  return path
}
