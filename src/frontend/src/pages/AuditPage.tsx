import { useCallback } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchAudit } from '../api/client'
import type { Audit } from '../comms/types'
import AuditView from '../comms/AuditView'

export default function AuditPage() {
  const auditF = useCallback(() => fetchAudit(), [])
  const { data } = usePolling<Audit | null>(auditF, 30000, null)
  return <AuditView audit={data} />
}
