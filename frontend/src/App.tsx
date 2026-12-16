import { useEffect, useState } from "react"
import { Menu } from "lucide-react"
import type { Message, Session, TaskStatus } from "./types"
import {
  ApiError,
  cancelTask,
  confirmTask,
  createSession,
  deleteSession,
  fetchSessions,
  sendMessage,
} from "./api"
import Sidebar from "./components/Sidebar"
import ChatWindow from "./components/ChatWindow"
import InputBar from "./components/InputBar"

export default function App() {
  const [sessions, setSessions] = useState<Session[]>([])
  const [activeId, setActiveId] = useState<string>("")
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [loading, setLoading] = useState(true)
  const [isSending, setIsSending] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [cooldownSeconds, setCooldownSeconds] = useState(0)

  // Countdown timer for rate-limit cooldowns.
  useEffect(() => {
    if (cooldownSeconds <= 0) return
    const timer = setInterval(() => {
      setCooldownSeconds((prev) => (prev <= 1 ? 0 : prev - 1))
    }, 1000)
    return () => clearInterval(timer)
  }, [cooldownSeconds])

  function handleApiError(err: unknown) {
    if (err instanceof ApiError) {
      if (err.status === 429 && err.retryAfter) {
        setCooldownSeconds(err.retryAfter)
      }
      setErrorMessage(err.message)
    } else {
      setErrorMessage("Something went wrong. Please try again.")
    }
  }

  // Load real sessions from the backend on first render.
  // If there are none yet, create a fresh one so the UI always has something to show.
  useEffect(() => {
    async function load() {
      try {
        let loaded = await fetchSessions()
        if (loaded.length === 0) {
          const fresh = await createSession()
          loaded = [fresh]
        }
        setSessions(loaded)
        setActiveId(loaded[0].id)
      } catch (err) {
        handleApiError(err)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const activeSession = sessions.find((s) => s.id === activeId)

  function updateSessionMessages(
    sessionId: string,
    fn: (messages: Message[]) => Message[],
    newTitle?: string,
  ) {
    setSessions((prev) =>
      prev.map((s) =>
        s.id === sessionId
          ? { ...s, title: newTitle ?? s.title, messages: fn(s.messages) }
          : s,
      ),
    )
  }

  async function handleSend(text: string) {
    if (!activeId || isSending || cooldownSeconds > 0) return

    const targetSessionId = activeId
    const optimisticId = crypto.randomUUID()
    const userMessage: Message = { id: optimisticId, role: "user", text }

    setErrorMessage(null)
    updateSessionMessages(targetSessionId, (messages) => [...messages, userMessage])
    setIsSending(true)

    try {
      const reply = await sendMessage(targetSessionId, text)
      updateSessionMessages(
        targetSessionId,
        (messages) => [...messages, reply],
        reply.session_title,
      )
    } catch (err) {
      // Remove optimistic user message if backend rejected/rate-limited the request
      updateSessionMessages(targetSessionId, (messages) =>
        messages.filter((m) => m.id !== optimisticId),
      )
      handleApiError(err)
    } finally {
      setIsSending(false)
    }
  }

  async function setTaskStatus(messageId: string, status: TaskStatus) {
    if (!activeId) return
    const targetSessionId = activeId

    setErrorMessage(null)
    updateSessionMessages(targetSessionId, (messages) =>
      messages.map((m) =>
        m.id === messageId && m.task ? { ...m, task: { ...m.task, status } } : m,
      ),
    )

    try {
      if (status === "confirmed") {
        const resultMessage = await confirmTask(messageId)
        if (resultMessage) {
          updateSessionMessages(targetSessionId, (messages) => [...messages, resultMessage])
        }
      } else {
        await cancelTask(messageId)
      }
    } catch (err) {
      // Revert task status to pending if action failed
      updateSessionMessages(targetSessionId, (messages) =>
        messages.map((m) =>
          m.id === messageId && m.task ? { ...m, task: { ...m.task, status: "pending" } } : m,
        ),
      )
      handleApiError(err)
    }
  }

  async function handleNewChat() {
    setErrorMessage(null)
    try {
      const session = await createSession()
      setSessions((prev) => [session, ...prev])
      setActiveId(session.id)
      setSidebarOpen(false)
    } catch (err) {
      handleApiError(err)
    }
  }

  async function handleDeleteChat(sessionId: string) {
    setErrorMessage(null)
    try {
      await deleteSession(sessionId)
      const remaining = sessions.filter((s) => s.id !== sessionId)
      if (remaining.length === 0) {
        const fresh = await createSession()
        setSessions([fresh])
        setActiveId(fresh.id)
      } else {
        setSessions(remaining)
        if (activeId === sessionId) {
          setActiveId(remaining[0].id)
        }
      }
    } catch (err) {
      handleApiError(err)
    }
  }

  function handleSelect(id: string) {
    setActiveId(id)
    setErrorMessage(null)
    setSidebarOpen(false)
  }

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center bg-slate-100 text-sm text-slate-400">
        Loading...
      </div>
    )
  }

  if (!activeSession) {
    return (
      <div className="flex h-full flex-col items-center justify-center gap-3 bg-slate-100 px-4 text-center text-sm text-slate-600">
        <p>{errorMessage || "Unable to load chat sessions."}</p>
        <button
          onClick={() => window.location.reload()}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-medium text-white hover:bg-indigo-700"
        >
          Retry
        </button>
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
        onDelete={handleDeleteChat}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center gap-3 border-b border-slate-200 bg-white px-4 py-3 sm:px-6">
          <button
            aria-label="Open sidebar"
            onClick={() => setSidebarOpen(true)}
            className="text-slate-500 hover:text-slate-700 md:hidden"
          >
            <Menu size={20} />
          </button>
          <h1 className="truncate text-sm font-semibold text-slate-800">{activeSession.title}</h1>
        </header>

        <ChatWindow
          messages={activeSession.messages}
          isSending={isSending}
          onQuickPrompt={handleSend}
          onTaskConfirm={(id) => setTaskStatus(id, "confirmed")}
          onTaskCancel={(id) => setTaskStatus(id, "cancelled")}
        />

        <InputBar
          onSend={handleSend}
          disabled={isSending}
          cooldownSeconds={cooldownSeconds}
          errorMessage={errorMessage}
          onClearError={() => setErrorMessage(null)}
        />
      </main>
    </div>
  )
}
