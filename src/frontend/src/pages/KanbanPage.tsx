import { useCallback, useMemo } from 'react'
import { usePolling } from '../hooks/usePolling'
import { fetchKanban } from '../api/client'
import { Panel } from '../components/Panel'
import { ClipboardList } from 'lucide-react'

interface KanbanTask {
  id: string
  name: string
  description?: string
  assignee?: string
  priority?: string
}

interface Column {
  id: 'backlog' | 'in_progress' | 'review' | 'done'
  label: string
  color: string
  borderColor: string
  headerColor: string
  badgeColor: string
}

const COLUMNS: Column[] = [
  {
    id: 'backlog',
    label: 'Backlog',
    color: 'border-slate-600',
    borderColor: 'border-l-slate-500',
    headerColor: 'text-slate-400',
    badgeColor: 'bg-slate-700 text-slate-300',
  },
  {
    id: 'in_progress',
    label: 'In Progress',
    color: 'border-indigo-600',
    borderColor: 'border-l-indigo-500',
    headerColor: 'text-indigo-400',
    badgeColor: 'bg-indigo-500/20 text-indigo-300',
  },
  {
    id: 'review',
    label: 'Review',
    color: 'border-yellow-600',
    borderColor: 'border-l-yellow-500',
    headerColor: 'text-yellow-400',
    badgeColor: 'bg-yellow-500/20 text-yellow-300',
  },
  {
    id: 'done',
    label: 'Done',
    color: 'border-emerald-600',
    borderColor: 'border-l-emerald-500',
    headerColor: 'text-emerald-400',
    badgeColor: 'bg-emerald-500/20 text-emerald-300',
  },
]

const PRIORITY_COLORS: Record<string, string> = {
  high: 'text-red-400',
  medium: 'text-yellow-400',
  low: 'text-slate-500',
}

export default function KanbanPage() {
  const kanbanF = useCallback(() => fetchKanban(), [])
  const { data: kanbanRaw, loading } = usePolling(kanbanF, 5000, {} as any)

  const columnData = useMemo(() => {
    const result: Record<string, KanbanTask[]> = {
      backlog: [],
      in_progress: [],
      review: [],
      done: [],
    }
    if (!kanbanRaw) return result

    // Support both array and object shapes
    if (Array.isArray(kanbanRaw)) {
      kanbanRaw.forEach((task: any) => {
        const col = task?.status?.toLowerCase().replace(' ', '_') ?? 'backlog'
        const key = col in result ? col : 'backlog'
        result[key].push({
          id: task?.id ?? task?.task_id ?? String(Math.random()),
          name: task?.name ?? task?.title ?? 'Untitled',
          description: task?.description,
          assignee: task?.assignee ?? task?.assigned_to,
          priority: task?.priority,
        })
      })
    } else {
      for (const [colKey, tasks] of Object.entries(kanbanRaw)) {
        const key = colKey.toLowerCase().replace(' ', '_')
        const arr: any[] = Array.isArray(tasks) ? tasks : []
        if (key in result) {
          result[key] = arr.map((task: any) => ({
            id: task?.id ?? task?.task_id ?? String(Math.random()),
            name: task?.name ?? task?.title ?? 'Untitled',
            description: task?.description,
            assignee: task?.assignee ?? task?.assigned_to,
            priority: task?.priority,
          }))
        }
      }
    }
    return result
  }, [kanbanRaw])

  if (loading && Object.values(columnData).every(c => c.length === 0)) {
    return (
      <div className="flex flex-1 items-center justify-center text-slate-500 text-sm">
        Loading kanban...
      </div>
    )
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* Full width — no secondary left, center+right span all */}
      <main className="flex-1 overflow-x-auto overflow-y-hidden p-4">
        <div className="flex gap-4 h-full min-w-[700px]">
          {COLUMNS.map(col => {
            const tasks = columnData[col.id] ?? []
            return (
              <div
                key={col.id}
                className={`flex-1 flex flex-col bg-slate-900/50 border ${col.color} rounded-lg overflow-hidden`}
              >
                {/* Column header */}
                <div className="flex items-center justify-between px-3 py-2.5 border-b border-slate-800 shrink-0">
                  <span className={`text-sm font-semibold ${col.headerColor}`}>{col.label}</span>
                  <span className={`text-[10px] font-medium px-1.5 py-0.5 rounded-full ${col.badgeColor}`}>
                    {tasks.length}
                  </span>
                </div>

                {/* Tasks */}
                <div className="flex-1 overflow-y-auto p-2 space-y-2">
                  {tasks.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-10 text-slate-700">
                      <ClipboardList size={20} className="mb-2 opacity-40" />
                      <span className="text-xs">No tasks</span>
                    </div>
                  ) : (
                    tasks.map(task => (
                      <Panel
                        key={task.id}
                        className={`border-l-2 ${col.borderColor} cursor-default hover:border-opacity-100 transition-all`}
                      >
                        <p className="text-xs font-medium text-slate-200 mb-1">{task.name}</p>
                        {task.description && (
                          <p className="text-[10px] text-slate-500 line-clamp-2 mb-1.5">
                            {task.description}
                          </p>
                        )}
                        <div className="flex items-center justify-between mt-1">
                          {task.assignee ? (
                            <span className="text-[9px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded font-mono">
                              {task.assignee}
                            </span>
                          ) : (
                            <span />
                          )}
                          {task.priority && (
                            <span className={`text-[9px] font-medium uppercase ${PRIORITY_COLORS[task.priority.toLowerCase()] ?? 'text-slate-500'}`}>
                              {task.priority}
                            </span>
                          )}
                        </div>
                      </Panel>
                    ))
                  )}
                </div>
              </div>
            )
          })}
        </div>
      </main>
    </div>
  )
}
