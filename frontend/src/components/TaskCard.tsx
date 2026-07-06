import {
  Calendar,
  CheckSquare,
  Plane,
  Bell,
  Laptop,
  CloudSun,
  CalendarDays,
  GraduationCap,
  Search,
  AlertTriangle,
  Check,
  X,
  type LucideIcon,
} from "lucide-react"
import type { Task, TaskType } from "../types"

// One icon per task type. TaskCard stays generic — only the icon lookup varies.
const ICONS: Record<TaskType, LucideIcon> = {
  schedule_meeting: Calendar,
  log_task: CheckSquare,
  request_leave: Plane,
  set_reminder: Bell,
  submit_it_request: Laptop,
  get_weather: CloudSun,
  check_holiday_calendar: CalendarDays,
  book_onboarding_session: GraduationCap,
  check_task_status: Search,
  escalate_issue: AlertTriangle,
}

export default function TaskCard({
  task,
  onConfirm,
  onCancel,
}: {
  task: Task
  onConfirm: () => void
  onCancel: () => void
}) {
  const Icon = ICONS[task.type]
  const showButtons = !task.readOnly && task.status === "pending"

  return (
    <div className="flex justify-start animate-message-in">
      <div className="w-full max-w-[80%] overflow-hidden rounded-2xl rounded-bl-md border border-slate-200 bg-white shadow-sm">
        {/* Header */}
        <div className="flex items-center gap-2.5 border-b border-slate-100 px-4 py-3">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
            <Icon size={18} />
          </span>
          <h3 className="text-sm font-semibold text-slate-800">{task.title}</h3>
          {task.status === "confirmed" && (
            <span className="ml-auto rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-600">
              Confirmed
            </span>
          )}
          {task.status === "cancelled" && (
            <span className="ml-auto rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-500">
              Cancelled
            </span>
          )}
        </div>

        {/* Fields */}
        <dl className="divide-y divide-slate-50 px-4 py-2">
          {task.fields.map((field) => (
            <div key={field.label} className="flex justify-between gap-4 py-1.5 text-sm">
              <dt className="text-slate-500">{field.label}</dt>
              <dd className="text-right font-medium text-slate-800">{field.value}</dd>
            </div>
          ))}
        </dl>

        {/* Actions */}
        {showButtons && (
          <div className="flex gap-2 border-t border-slate-100 px-4 py-3">
            <button
              onClick={onConfirm}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white transition-colors hover:bg-indigo-700"
            >
              <Check size={16} /> Confirm
            </button>
            <button
              onClick={onCancel}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition-colors hover:bg-slate-50"
            >
              <X size={16} /> Cancel
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
