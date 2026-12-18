function required(name: string, value: unknown): string {
  if (typeof value !== "string" || value.length === 0) {
    throw new Error(`Missing required environment variable: ${name}`)
  }
  return value
}

export const API_BASE_URL = required(
  "VITE_API_BASE_URL",
  import.meta.env.VITE_API_BASE_URL
)

export const SUPABASE_URL = required(
  "VITE_SUPABASE_URL",
  import.meta.env.VITE_SUPABASE_URL
)

export const SUPABASE_ANON_KEY = required(
  "VITE_SUPABASE_ANON_KEY",
  import.meta.env.VITE_SUPABASE_ANON_KEY
)
