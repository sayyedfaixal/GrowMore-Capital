import { useState } from "react"
import { Navigate, useLocation, useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/hooks/useAuth"
import { supabase } from "@/lib/supabase"

interface AuthPageProps {
  mode: "login" | "signup"
}

export default function AuthPage({ mode }: AuthPageProps) {
  const { user, isLoading } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const from = (location.state as { from?: { pathname: string } } | null)?.from
    ?.pathname ?? "/"

  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [message, setMessage] = useState<string | null>(null)

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-muted-foreground">Loading…</p>
      </div>
    )
  }

  if (user) {
    return <Navigate to={from} replace />
  }

  const isLogin = mode === "login"
  const title = isLogin ? "Sign in" : "Create account"
  const description = isLogin
    ? "Enter your email and password to continue."
    : "Enter your email and password to create your account."
  const actionLabel = isLogin ? "Sign in" : "Sign up"
  const toggleText = isLogin
    ? "Don’t have an account?"
    : "Already have an account?"
  const toggleLabel = isLogin ? "Sign up" : "Sign in"
  const togglePath = isLogin ? "/signup" : "/login"

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setMessage(null)
    setIsSubmitting(true)

    try {
      if (isLogin) {
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password,
        })
        if (error) throw error
        navigate(from, { replace: true })
      } else {
        const { data, error } = await supabase.auth.signUp({ email, password })
        if (error) throw error
        if (data.session) {
          navigate(from, { replace: true })
        } else {
          setMessage(
            "Account created. Check your email to confirm your account, then sign in."
          )
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.")
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle>{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                autoComplete={isLogin ? "current-password" : "new-password"}
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
              />
            </div>

            {error && (
              <p className="rounded-md bg-destructive/10 p-2 text-sm text-destructive">
                {error}
              </p>
            )}
            {message && (
              <p className="rounded-md bg-muted p-2 text-sm text-muted-foreground">
                {message}
              </p>
            )}

            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Please wait…" : actionLabel}
            </Button>
          </form>

          <p className="mt-4 text-center text-sm text-muted-foreground">
            {toggleText}{" "}
            <Button
              variant="link"
              className="h-auto p-0"
              onClick={() => navigate(togglePath)}
            >
              {toggleLabel}
            </Button>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
