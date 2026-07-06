import { useState } from "react"
import { Menu } from "lucide-react"
import type { Message, Session, TaskStatus } from "./types"
import { mockSessions } from "./data/mockMessages"
import Sidebar from "./components/Sidebar"
import ChatWindow from "./components/ChatWindow"
import InputBar from "./components/InputBar"

export default function App() {
  const [sessions, setSessions] = useState<Session[]>(mockSessions)
  const [activeId, setActiveId] = useState(mockSessions[0].id)
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const activeSession = sessions.find((s) => s.id === activeId) ?? sessions[0]

  // Update the messages of the active session with a transform function.
  function updateActiveMessages(fn: (messages: Message[]) => Message[]) {
    setSessions((prev) =>
      prev.map((s) => (s.id === activeId ? { ...s, messages: fn(s.messages) } : s)),
    )
  }

  function handleSend(text: string) {
    const userMessage: Message = { id: crypto.randomUUID(), role: "user", text }
    // Mock assistant reply — no real backend.
    const reply: Message = {
      id: crypto.randomUUID(),
      role: "assistant",
      text: "Thanks! This is a demo, so I'm working with sample data — but in a live setup I'd answer your question or return a task card here.",
    }
    updateActiveMessages((messages) => [...messages, userMessage, reply])
  }

  // Set a task's status (confirmed/cancelled) on a given message.
  function setTaskStatus(messageId: string, status: TaskStatus) {
    updateActiveMessages((messages) =>
      messages.map((m) =>
        m.id === messageId && m.task ? { ...m, task: { ...m.task, status } } : m,
      ),
    )
  }

  function handleNewChat() {
    const session: Session = {
      id: crypto.randomUUID(),
      title: "New chat",
      messages: [
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: "Hi! I'm your onboarding assistant. Ask me anything about getting started, or ask me to schedule a meeting, request leave, set a reminder, and more.",
        },
      ],
    }
    setSessions((prev) => [session, ...prev])
    setActiveId(session.id)
    setSidebarOpen(false)
  }

  function handleSelect(id: string) {
    setActiveId(id)
    setSidebarOpen(false)
  }

  return (
    <div className="flex h-full bg-slate-100 text-slate-900">
      <Sidebar
        sessions={sessions}
        activeId={activeId}
        open={sidebarOpen}
        onSelect={handleSelect}
        onNew={handleNewChat}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        {/* Top bar */}
        <header className="flex items-center gap-3 border-b border-slate-200 bg-white px-4 py-3 sm:px-6">
          <button
            aria-label="Open sidebar"
            onClick={() => setSidebarOpen(true)}
            className="text-slate-500 hover:text-slate-700 md:hidden"
          >
            <Menu size={22} />
          </button>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold text-slate-800">{activeSession.title}</h1>
            <p className="text-xs text-slate-400">AI onboarding assistant</p>
          </div>
        </header>

        <ChatWindow
          messages={activeSession.messages}
          onTaskConfirm={(id) => setTaskStatus(id, "confirmed")}
          onTaskCancel={(id) => setTaskStatus(id, "cancelled")}
        />

        <InputBar onSend={handleSend} />
      </main>
    </div>
  )
}
