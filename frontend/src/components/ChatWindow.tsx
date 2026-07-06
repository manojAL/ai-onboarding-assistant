import { useEffect, useRef } from "react"
import type { Message } from "../types"
import TextBubble from "./TextBubble"
import TaskCard from "./TaskCard"

export default function ChatWindow({
  messages,
  onTaskConfirm,
  onTaskCancel,
}: {
  messages: Message[]
  onTaskConfirm: (messageId: string) => void
  onTaskCancel: (messageId: string) => void
}) {
  const bottomRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to the latest message whenever the list changes.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  return (
    <div className="flex-1 space-y-3 overflow-y-auto px-4 py-6 sm:px-6">
      {messages.map((message) => (
        <div key={message.id} className="space-y-3">
          {message.text && <TextBubble role={message.role} text={message.text} />}
          {message.task && (
            <TaskCard
              task={message.task}
              onConfirm={() => onTaskConfirm(message.id)}
              onCancel={() => onTaskCancel(message.id)}
            />
          )}
        </div>
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
