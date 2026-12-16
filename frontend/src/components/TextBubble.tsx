import { useState } from "react"
import { Check, Copy, FileText } from "lucide-react"
import type { Role } from "../types"
import MarkdownContent from "./MarkdownContent"

function formatSourceName(filename: string): string {
  return filename
    .replace(/\.txt$/i, "")
    .replace(/_/g, " ")
    .replace(/\b\w/g, (ch) => ch.toUpperCase())
}

export default function TextBubble({
  role,
  text,
  sources,
}: {
  role: Role
  text: string
  sources?: string[]
}) {
  const isUser = role === "user"
  const [copied, setCopied] = useState(false)

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      // Clipboard API may be unavailable in restricted contexts
    }
  }

  if (isUser) {
    return (
      <div className="flex justify-end animate-message-in">
        <div className="max-w-[80%] whitespace-pre-wrap break-words rounded-2xl rounded-br-md bg-indigo-600 px-4 py-2.5 text-sm leading-relaxed text-white shadow-sm">
          {text}
        </div>
      </div>
    )
  }

  return (
    <div className="group flex justify-start animate-message-in">
      <div className="relative max-w-[88%] rounded-2xl rounded-bl-md border border-slate-200 bg-white px-4 py-3 text-sm leading-relaxed text-slate-700 shadow-sm sm:max-w-[82%]">
        <button
          type="button"
          onClick={handleCopy}
          aria-label="Copy response"
          title="Copy response"
          className="absolute right-2.5 top-2.5 rounded-md p-1 text-slate-400 opacity-0 transition-opacity hover:bg-slate-100 hover:text-slate-600 group-hover:opacity-100"
        >
          {copied ? <Check size={14} className="text-emerald-600" /> : <Copy size={14} />}
        </button>

        <div className="pr-5">
          <MarkdownContent text={text} />
        </div>

        {sources && sources.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-1.5 border-t border-slate-100 pt-2.5">
            <span className="text-[11px] font-medium uppercase tracking-wide text-slate-400">
              Sources:
            </span>
            {sources.map((src) => (
              <span
                key={src}
                title={src}
                className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2 py-0.5 text-xs text-slate-600"
              >
                <FileText size={11} className="text-indigo-500" />
                {formatSourceName(src)}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
