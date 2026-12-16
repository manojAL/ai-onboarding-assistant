import { useEffect, useRef, useState } from "react"
import { AlertCircle, Clock, SendHorizontal } from "lucide-react"
import { MAX_MESSAGE_LENGTH } from "../api"

export default function InputBar({
  onSend,
  disabled = false,
  cooldownSeconds = 0,
  errorMessage = null,
  onClearError,
}: {
  onSend: (text: string) => void
  disabled?: boolean
  cooldownSeconds?: number
  errorMessage?: string | null
  onClearError?: () => void
}) {
  const [value, setValue] = useState("")
  const [localError, setLocalError] = useState<string | null>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const trimmedLength = value.trim().length
  const isTooLong = value.length > MAX_MESSAGE_LENGTH
  const isRateLimited = cooldownSeconds > 0
  const isBlocked = disabled || isRateLimited

  useEffect(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = "auto"
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`
  }, [value])

  function submit() {
    if (isBlocked) return

    const trimmed = value.trim()
    if (!trimmed) {
      setLocalError("Please enter a message before sending.")
      return
    }
    if (trimmed.length > MAX_MESSAGE_LENGTH) {
      setLocalError(`Message exceeds the ${MAX_MESSAGE_LENGTH}-character limit.`)
      return
    }

    setLocalError(null)
    onClearError?.()
    onSend(trimmed)
    setValue("")
  }

  const displayedError = localError || errorMessage

  return (
    <div className="border-t border-slate-200 bg-white px-4 py-3 sm:px-6">
      {isRateLimited && (
        <div className="mb-2 flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs text-amber-800">
          <Clock size={14} className="shrink-0" />
          <span>
            Rate limit reached. You can send another message in{" "}
            <strong>{cooldownSeconds}s</strong>.
          </span>
        </div>
      )}

      {displayedError && !isRateLimited && (
        <div className="mb-2 flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs text-rose-700">
          <AlertCircle size={14} className="shrink-0" />
          <span>{displayedError}</span>
        </div>
      )}

      <div className="flex items-end gap-2">
        <textarea
          ref={textareaRef}
          rows={1}
          value={value}
          onChange={(e) => {
            setValue(e.target.value)
            if (localError) setLocalError(null)
            if (errorMessage) onClearError?.()
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing && e.keyCode !== 229) {
              e.preventDefault()
              submit()
            }
          }}
          placeholder={
            isRateLimited
              ? `Rate limited — wait ${cooldownSeconds}s...`
              : "Ask about onboarding or request a task... (Shift+Enter for new line)"
          }
          aria-label="Message"
          disabled={isRateLimited}
          className={`max-h-[120px] flex-1 resize-none rounded-xl border bg-slate-50 px-4 py-2.5 text-sm text-slate-800 outline-none transition-colors placeholder:text-slate-400 focus:bg-white disabled:cursor-not-allowed disabled:opacity-60 ${
            isTooLong
              ? "border-rose-400 focus:border-rose-500"
              : "border-slate-200 focus:border-indigo-400"
          }`}
        />
        <button
          type="button"
          onClick={submit}
          aria-label="Send message"
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white transition-colors hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-40"
          disabled={isBlocked || trimmedLength === 0 || isTooLong}
        >
          <SendHorizontal size={18} />
        </button>
      </div>

      {value.length > MAX_MESSAGE_LENGTH * 0.75 && (
        <div
          className={`mt-1 text-right text-[11px] ${
            isTooLong ? "font-medium text-rose-600" : "text-slate-400"
          }`}
        >
          {value.length} / {MAX_MESSAGE_LENGTH}
        </div>
      )}
    </div>
  )
}
