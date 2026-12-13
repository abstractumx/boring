import axios from 'axios'
const api = axios.create({ baseURL: '', timeout: 8000 })
export const fetchCycle = () => api.get('/api/cycle').then(r => r.data)
export const fetchUtil = () => api.get('/api/utilization').then(r => r.data)
export const fetchOrch = () => api.get('/api/orchestrator-status').then(r => r.data)
export const fetchPizzas = () => api.get('/api/pizzas').then(r => r.data)
export const fetchPizza = (n: string) => api.get(`/api/pizzas/${n}`).then(r => r.data)
export const fetchArchive = () => api.get('/api/archive').then(r => r.data)
export const fetchMessages = () => api.get('/api/messages').then(r => r.data)
export const fetchKanban = () => api.get('/api/kanban').then(r => r.data)
export const fetchDecisions = () => api.get('/api/decisions').then(r => r.data)
export const fetchConfig = () => api.get('/api/config').then(r => r.data)
export const fetchStatusBar = () => api.get('/api/status-bar').then(r => r.data)
export const fetchMachine = () => api.get('/api/machine').then(r => r.data)
export const fetchAgents = () => api.get('/api/agents').then(r => r.data)
export const fetchGovernance = () => api.get('/api/governance').then(r => r.data)
export const sendMessage = (receiver: string, body: string) =>
  api.post('/api/messages', { receiver, body }).then(r => r.data)

// Comms Center (ACP v1)
export const fetchRoster = () => api.get('/api/comms/roster').then(r => r.data)
export const fetchThreads = () => api.get('/api/comms/threads').then(r => r.data)
export const fetchFlows = () => api.get('/api/comms/flows').then(r => r.data)
export const fetchAudit = () => api.get('/api/comms/audit').then(r => r.data)
export const fetchJournal = () => api.get('/api/journal').then(r => r.data)
export const sendChat = (msg: {
  text: string; receivers: string[]; intent: string; priority: string
  thread_id?: string; in_reply_to?: string; refs?: Record<string, string>
}) => api.post('/api/comms/send', msg).then(r => r.data)
