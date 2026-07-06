import type { Message, Session } from "./types"

const BASE_URL = "http://localhost:5000/api"

export async function fetchSessions(): Promise<Session[]> {
  const res = await fetch(`${BASE_URL}/sessions`)
  return res.json()
}

export async function createSession(): Promise<Session> {
  const res = await fetch(`${BASE_URL}/sessions`, { method: "POST" })
  return res.json()
}

export async function sendMessage(sessionId: string, text: string): Promise<Message> {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, text }),
  })
  return res.json()
}

export async function confirmTask(messageId: string): Promise<Message | null> {
  const res = await fetch(`${BASE_URL}/tasks/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id: messageId }),
  })
  const data = await res.json()
  return data.message ?? null
}

export async function cancelTask(messageId: string): Promise<void> {
  await fetch(`${BASE_URL}/tasks/cancel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id: messageId }),
  })
}