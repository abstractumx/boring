import axios from 'axios'
const api = axios.create({ baseURL: '', timeout: 8000 })
export const fetchPizzas = () => api.get('/api/pizzas').then(r => r.data)
export const fetchArchive = () => api.get('/api/archive').then(r => r.data)
export const fetchMessages = () => api.get('/api/messages').then(r => r.data)
export const fetchKanban = () => api.get('/api/kanban').then(r => r.data)
export const fetchConfig = () => api.get('/api/config').then(r => r.data)
export const fetchStatusBar = () => api.get('/api/status-bar').then(r => r.data)
export const fetchMachine = () => api.get('/api/machine').then(r => r.data)

// Round table: the Founder's messaging scope (Orchestrator DAO + C-level)
export const fetchTable = () => api.get('/api/table').then(r => r.data)
export const fetchSeat = (id: string) => api.get(`/api/table/seats/${id}`).then(r => r.data)
export const fetchTableDecisions = () => api.get('/api/table/decisions').then(r => r.data)

// Protocol audit, pizza journal, and the one send endpoint (ACP v1)
export const fetchAudit = () => api.get('/api/comms/audit').then(r => r.data)
export const fetchJournal = () => api.get('/api/journal').then(r => r.data)
// `receivers` must be 'orchestrator', 'council' or C-level seats; the API refuses anything below (D-021).
export const sendChat = (msg: {
  text: string; receivers: string[]; intent: string; priority: string
  thread_id?: string; in_reply_to?: string
}) => api.post('/api/comms/send', msg).then(r => r.data)

// The Orchestrator DAO cycle: what is waiting, what was spent, and "Run cycle" (D-024, D-026)
export const fetchCycleState = () => api.get('/api/cycle/state').then(r => r.data)
export const runCycle = () => api.post('/api/cycle/run').then(r => r.data)
