import { createClient } from "@supabase/supabase-js"

import { SUPABASE_ANON_KEY, SUPABASE_URL } from "./env"

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY)

export async function getAccessToken(): Promise<string | null> {
  const {
    data: { session },
  } = await supabase.auth.getSession()
  return session?.access_token ?? null
}
