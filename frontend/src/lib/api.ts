import { http } from "./http"

export interface MeResponse {
  id: string
  email: string | null
}

export const api = {
  me: () => http.get<MeResponse>("/auth/me"),
}
