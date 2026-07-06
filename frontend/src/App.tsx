import { useEffect, useState } from "react"
import { Menu } from "lucide-react"
import type { Message, Session, TaskStatus } from "./types"
import { fetchSessions, createSession, sendMessage, confirmTask, cancelTask } from "./api"
import Sidebar from "./components/Sidebar"
import ChatWindow from "./components/ChatWindow"
import InputBar from "./components/InputBar"

export default function App() {
  const [sessions, setSessions] = useState<Session[]>([])
  const [activeId, setActiveId] = useState<string>("")
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [loading, setLoading] = useState(true)

  // Load real sessions from the backend on first render.
  // If there are none yet, create a fresh one so the UI always has something to show.
  useEffect(() => {
    async function load() {
      let loaded = await fetchSessions()
      if (loaded.length === 0) {
        const fresh = await createSession()
        loaded = [fresh]
      }
      setSessions(loaded)
      setActiveId(loaded[0].id)
      setLoading(false)
    }
    load()
  }, [])

  const activeSession = sessions.find((s) => s.id === activeId)

  function updateActiveMessages(fn: (messages: Message[]) => Message[]) {
    setSessions((prev) =>
      prev.map((s) => (s.id === activeId ? { ...s, messages: fn(s.messages) } : s)),
    )
  }

  async function handleSend(text: string) {
    // Show the user's message immediately (optimistic update)
    const userMessage: Message = { id: crypto.randomUUID(), role: "user", text }
    updateActiveMessages((messages) => [...messages, userMessage])

    // Ask the backend — it runs RAG + LLM and may return text or a task
    const reply = await sendMessage(activeId, text)
    updateActiveMessages((messages) => [...messages, reply])
  }

  async function setTaskStatus(messageId: string, status: TaskStatus) {
    // Update the UI immediately, then tell the backend to actually run it
    updateActiveMessages((messages) =>
      messages.map((m) =>
        m.id === messageId && m.task ? { ...m, task: { ...m.task, status } } : m,
      ),
    )
    if (status === "confirmed") {
      const resultMessage = await confirmTask(messageId)
      if (resultMessage) {
        updateActiveMessages((messages) => [...messages, resultMessage])
      }
    } else {
      await cancelTask(messageId)
    }
  }

  async function handleNewChat() {
    const session = await createSession()
    setSessions((prev) => [session, ...prev])
    setActiveId(session.id)
    setSidebarOpen(false)
  }

  function handleSelect(id: string) {
    setActiveId(id)
    setSidebarOpen(false)
  }

  if (loading || !activeSession) {
    return (
      <div className="flex h-full items-center justify-center bg-slate-100 text-sm text-slate-400">
        Loading...
      </div>
    )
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