import type { Message, Session } from "./types"

const BASE_URL = "http://localhost:5000/api"

export const MAX_MESSAGE_LENGTH = 2000

export class ApiError extends Error {
  status: number
  code?: string
  retryAfter?: number

  constructor(message: string, status: number, code?: string, retryAfter?: number) {
    super(message)
    this.name = "ApiError"
    this.status = status
    this.code = code
    this.retryAfter = retryAfter
  }
}

async function requestJson<T>(url: string, options?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(url, options)
  } catch {
    throw new ApiError("Cannot reach the backend server. Make sure Flask is running on port 5000.", 0, "NETWORK_ERROR")
  }

  let data: Record<string, unknown> = {}
  try {
    data = (await res.json()) as Record<string, unknown>
  } catch {
    // Non-JSON response
  }

  if (!res.ok) {
    const headerRetry = Number(res.headers.get("Retry-After"))
    const bodyRetry = typeof data.retry_after === "number" ? data.retry_after : undefined
    const retryAfter = Number.isFinite(headerRetry) && headerRetry > 0 ? headerRetry : bodyRetry
    const message =
      typeof data.error === "string"
        ? data.error
        : `Request failed with status ${res.status}`
    const code = typeof data.code === "string" ? data.code : undefined
    throw new ApiError(message, res.status, code, retryAfter)
  }

  return data as unknown as T
}

export async function fetchSessions(): Promise<Session[]> {
  return requestJson<Session[]>(`${BASE_URL}/sessions`)
}

export async function createSession(): Promise<Session> {
  return requestJson<Session>(`${BASE_URL}/sessions`, { method: "POST" })
}

export async function deleteSession(sessionId: string): Promise<void> {
  await requestJson<{ status: string }>(`${BASE_URL}/sessions/${sessionId}`, {
    method: "DELETE",
  })
}

export async function sendMessage(sessionId: string, text: string): Promise<Message> {
  return requestJson<Message>(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, text }),
  })
}

export async function confirmTask(messageId: string): Promise<Message | null> {
  const data = await requestJson<{ message?: Message }>(`${BASE_URL}/tasks/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id: messageId }),
  })
  return data.message ?? null
}

export async function cancelTask(messageId: string): Promise<void> {
  await requestJson<{ status: string }>(`${BASE_URL}/tasks/cancel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id: messageId }),
  })
}
