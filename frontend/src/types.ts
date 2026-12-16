// Every task type the assistant can produce. Read-only tasks (get_weather,
// check_holiday_calendar, check_task_status) render without Confirm/Cancel.
export type TaskType =
  | "schedule_meeting"
  | "log_task"
  | "request_leave"
  | "set_reminder"
  | "submit_it_request"
  | "get_weather"
  | "check_holiday_calendar"
  | "book_onboarding_session"
  | "check_task_status"
  | "escalate_issue"

// A task's fields are an ordered list of label/value pairs so TaskCard can
// stay generic and render whatever the backend hands it.
export interface TaskField {
  label: string
  value: string
}

export type TaskStatus = "pending" | "confirmed" | "cancelled"

export interface Task {
  type: TaskType
  title: string
  fields: TaskField[]
  readOnly?: boolean
  status?: TaskStatus
}

export type Role = "user" | "assistant"

// A message can carry text, a task card, or both (text + task).
export interface Message {
  id: string
  role: Role
  text?: string
  task?: Task
  sources?: string[]
  session_title?: string
}

export interface Session {
  id: string
  title: string
  messages: Message[]
}
