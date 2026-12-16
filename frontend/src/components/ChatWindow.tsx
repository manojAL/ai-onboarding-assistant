import { useEffect, useRef } from "react"
import { BookOpen, Calendar, CloudSun, Sparkles } from "lucide-react"
import type { Message } from "../types"
import TextBubble from "./TextBubble"
import TaskCard from "./TaskCard"

const QUICK_PROMPTS = [
  {
    label: "Security & Password Policy",
    prompt: "What are the company's password and security requirements?",
    icon: BookOpen,
  },
  {
    label: "30-60-90 Day Plan",
    prompt: "What should I focus on in my first 30, 60, and 90 days?",
    icon: BookOpen,
  },
  {
    label: "Schedule a Meeting",
    prompt: "Schedule a meeting called 'Onboarding Sync' on 2026-12-18 at 11:00 AM with Priya for 30 minutes.",
    icon: Calendar,
  },
  {
    label: "Check Public Holidays",
    prompt: "Check the public holidays for December in US.",
    icon: CloudSun,
  },
]

export default function ChatWindow({
  messages,
  isSending,
  onQuickPrompt,
  onTaskConfirm,
  onTaskCancel,
}: {
  messages: Message[]
  isSending: boolean
  onQuickPrompt: (text: string) => void
  onTaskConfirm: (messageId: string) => void
  onTaskCancel: (messageId: string) => void
}) {
  const bottomRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to the latest message or typing indicator.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages, isSending])

  return (
    <div className="flex-1 space-y-3 overflow-y-auto px-4 py-6 sm:px-6">
      {messages.length === 0 && !isSending ? (
        <div className="mx-auto flex max-w-2xl flex-col items-center justify-center py-10 text-center">
          <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <Sparkles size={24} />
          </div>
          <h2 className="text-lg font-semibold text-slate-800">
            Welcome to your Onboarding Assistant
          </h2>
          <p className="mt-1 max-w-md text-sm text-slate-500">
            Ask questions about company policies, payroll, benefits, or IT setup — or request tasks like scheduling meetings and checking holidays.
          </p>

          <div className="mt-6 grid w-full gap-2.5 sm:grid-cols-2">
            {QUICK_PROMPTS.map((item) => {
              const Icon = item.icon
              return (
                <button
                  key={item.label}
                  type="button"
                  onClick={() => onQuickPrompt(item.prompt)}
                  className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-3.5 text-left shadow-sm transition-colors hover:border-indigo-300 hover:bg-indigo-50/40"
                >
                  <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                    <Icon size={15} />
                  </span>
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-slate-800">{item.label}</div>
                    <div className="mt-0.5 line-clamp-2 text-xs text-slate-500">{item.prompt}</div>
                  </div>
                </button>
              )
            })}
          </div>
        </div>
      ) : (
        messages.map((message) => (
          <div key={message.id} className="space-y-3">
            {message.text && (
              <TextBubble
                role={message.role}
                text={message.text}
                sources={message.sources}
              />
            )}
            {message.task && (
              <TaskCard
                task={message.task}
                onConfirm={() => onTaskConfirm(message.id)}
                onCancel={() => onTaskCancel(message.id)}
              />
            )}
          </div>
        ))
      )}

      {isSending && (
        <div className="flex justify-start animate-message-in">
          <div className="flex items-center gap-2 rounded-2xl rounded-bl-md border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-500 shadow-sm">
            <span className="inline-flex gap-1">
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.3s]" />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.15s]" />
              <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400" />
            </span>
            <span>Thinking…</span>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
