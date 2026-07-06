import { MessageSquare, Plus, X, Sparkles } from "lucide-react"
import type { Session } from "../types"

export default function Sidebar({
  sessions,
  activeId,
  open,
  onSelect,
  onNew,
  onClose,
}: {
  sessions: Session[]
  activeId: string
  open: boolean
  onSelect: (id: string) => void
  onNew: () => void
  onClose: () => void
}) {
  return (
    <>
      {/* Mobile backdrop */}
      {open && (
        <button
          aria-label="Close sidebar"
          onClick={onClose}
          className="fixed inset-0 z-20 bg-slate-900/40 md:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-72 flex-col border-r border-slate-200 bg-white transition-transform md:static md:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        {/* Brand */}
        <div className="flex items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white">
              <Sparkles size={18} />
            </span>
            <span className="text-sm font-semibold text-slate-800">Onboarding Assistant</span>
          </div>
          <button
            aria-label="Close sidebar"
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 md:hidden"
          >
            <X size={20} />
          </button>
        </div>

        {/* New chat */}
        <div className="px-3">
          <button
            onClick={onNew}
            className="flex w-full items-center gap-2 rounded-xl bg-indigo-600 px-3 py-2.5 text-sm font-medium text-white transition-colors hover:bg-indigo-700"
          >
            <Plus size={16} /> New chat
          </button>
        </div>

        {/* History */}
        <nav className="mt-4 flex-1 space-y-1 overflow-y-auto px-3 pb-4">
          <p className="px-2 pb-1 text-xs font-medium uppercase tracking-wide text-slate-400">History</p>
          {sessions.map((session) => (
            <button
              key={session.id}
              onClick={() => onSelect(session.id)}
              className={`flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-left text-sm transition-colors ${
                session.id === activeId
                  ? "bg-indigo-50 font-medium text-indigo-700"
                  : "text-slate-600 hover:bg-slate-50"
              }`}
            >
              <MessageSquare size={16} className="shrink-0" />
              <span className="truncate">{session.title}</span>
            </button>
          ))}
        </nav>
      </aside>
    </>
  )
}
