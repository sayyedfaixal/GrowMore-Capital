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
