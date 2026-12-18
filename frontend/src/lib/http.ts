import { API_BASE_URL } from "./env"
import { getAccessToken } from "./supabase"

const REQUEST_TIMEOUT_MS = 15_000

export class ApiError extends Error {
  status: number
  data: unknown
  isNetworkError: boolean

  constructor(
    status: number,
    data: unknown,
    message: string,
    isNetworkError: boolean = false
  ) {
    super(message)
    this.status = status
    this.data = data
    this.isNetworkError = isNetworkError
  }
}

async function parseBody(response: Response): Promise<unknown> {
  const text = await response.text()
  try {
    return JSON.parse(text)
  } catch {
    return text
  }
}

export interface StreamCallbacks {
  onText: (text: string) => void
  onFinish: () => void
  onError: (error: Error) => void
}

async function readSSEChunk(
  chunk: string,
  callbacks: StreamCallbacks
): Promise<void> {
  const lines = chunk.split("\n")
  for (const line of lines) {
    if (!line.startsWith("data: ")) continue
    const payload = line.slice(6)
    if (payload === "[DONE]") continue
    try {
      const parsed = JSON.parse(payload) as {
        type: string
        text?: string
      }
      if (parsed.type === "text" && typeof parsed.text === "string") {
        callbacks.onText(parsed.text)
      } else if (parsed.type === "finish") {
        callbacks.onFinish()
      }
    } catch {
      // Ignore malformed SSE payloads.
    }
  }
}

export async function stream(
  path: string,
  body: unknown,
  callbacks: StreamCallbacks,
  signal?: AbortSignal
): Promise<void> {
  const url = `${API_BASE_URL}${path}`
  const token = await getAccessToken()

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Accept: "text/event-stream",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }

  let response: Response
  try {
    response = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(body),
      signal,
    })
  } catch (error) {
    const message = error instanceof Error ? error.message : "Network error"
    throw new ApiError(0, null, message, true)
  }

  if (!response.ok) {
    const responseBody = await parseBody(response)
    const message =
      typeof responseBody === "object" &&
      responseBody !== null &&
      "detail" in responseBody
        ? String(responseBody.detail)
        : response.statusText
    throw new ApiError(response.status, responseBody, message)
  }

  const reader = response.body?.getReader()
  if (!reader) {
    throw new ApiError(0, null, "No response body")
  }

  const decoder = new TextDecoder()
  let buffer = ""

  try {
    while (!signal?.aborted) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })

      const events = buffer.split("\n\n")
      buffer = events.pop() || ""

      for (const event of events) {
        if (!event) continue
        await readSSEChunk(event, callbacks)
      }
    }
  } finally {
    reader.releaseLock()
  }
}

async function request<T>(
  method: string,
  path: string,
  body?: unknown,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${path}`
  const token = await getAccessToken()
  const controller = new AbortController()
  const timeoutId = window.setTimeout(
    () => controller.abort(),
    REQUEST_TIMEOUT_MS
  )

  const headers: Record<string, string> = {
    Accept: "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }

  if (body !== undefined) {
    headers["Content-Type"] = "application/json"
  }

  try {
    const response = await fetch(url, {
      ...options,
      method,
      headers: { ...headers, ...(options.headers as Record<string, string>) },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    })

    const responseBody = await parseBody(response)

    if (!response.ok) {
      const message =
        typeof responseBody === "object" &&
        responseBody !== null &&
        "detail" in responseBody
          ? String(responseBody.detail)
          : response.statusText
      throw new ApiError(response.status, responseBody, message)
    }

    return responseBody as T
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }

    const message = error instanceof Error ? error.message : "Network error"
    throw new ApiError(0, null, message, true)
  } finally {
    window.clearTimeout(timeoutId)
  }
}

export const http = {
  get: <T>(path: string, options?: RequestInit) => request<T>("GET", path, undefined, options),
  post: <T>(path: string, body?: unknown, options?: RequestInit) =>
    request<T>("POST", path, body, options),
  put: <T>(path: string, body?: unknown, options?: RequestInit) =>
    request<T>("PUT", path, body, options),
  patch: <T>(path: string, body?: unknown, options?: RequestInit) =>
    request<T>("PATCH", path, body, options),
  delete: <T>(path: string, options?: RequestInit) =>
    request<T>("DELETE", path, undefined, options),
}
