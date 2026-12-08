import React, { useState, useEffect } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { loginWithEmail, loginWithGoogle } from "@/services/firebaseClient"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { LogIn, AlertTriangle, ShieldCheck, ArrowRight } from "lucide-react"

export default function LoginPage() {
  const { firebaseUser, profile, configStatus, authReady } = useApp()
  const navigate = useNavigate()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (authReady && firebaseUser) {
      navigate(profile ? "/dashboard" : "/auth/create-acc", { replace: true })
    }
  }, [authReady, firebaseUser, profile, navigate])

  const handleLogin = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)
    try {
      await loginWithEmail(email, password)
    } catch (err) {
      setError(err.message || "Login failed.")
    } finally {
      setSubmitting(false)
    }
  }

  const handleGoogleLogin = async () => {
    setSubmitting(true)
    setError(null)
    try {
      await loginWithGoogle()
    } catch (err) {
      setError(err.message || "Google sign-in failed.")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-md mx-auto px-4 py-10 sm:py-16 space-y-6">
      <div className="text-center space-y-2">
        <Badge variant="glow" className="gap-1.5">
          <ShieldCheck className="w-3.5 h-3.5" />
          Student Account
        </Badge>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          Sign In to Studify
        </h1>
        <p className="text-xs sm:text-sm text-slate-400">
          Access your personalized study schedule, school blueprints, and progress reports.
        </p>
      </div>

      {(!configStatus.firebase || !configStatus.supabase) && (
        <div className="p-4 rounded-xl bg-amber-950/35 border border-amber-500/40 text-xs text-amber-200 space-y-1.5">
          <div className="flex items-center gap-2 font-semibold text-amber-300">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>Configuration Required</span>
          </div>
          <p>
            Set{" "}
            {!configStatus.firebase && <code className="text-amber-300">VITE_FIREBASE_* </code>}
            {!configStatus.supabase && <code className="text-amber-300">VITE_SUPABASE_* </code>}
            in <code className="text-amber-300">frontend/.env</code> to enable login & database persistence.
          </p>
        </div>
      )}

      <Card className="border-slate-800 bg-slate-900/80 shadow-2xl">
        <form onSubmit={handleLogin}>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <LogIn className="w-5 h-5 text-emerald-400" />
              Student Login
            </CardTitle>
            <CardDescription>Sign in with your registered email and password.</CardDescription>
          </CardHeader>

          <CardContent className="space-y-4">
            <div className="space-y-1.5">
              <label htmlFor="login-email" className="text-xs font-semibold text-slate-300">
                Email
              </label>
              <Input
                id="login-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@school.edu"
                required
              />
            </div>

            <div className="space-y-1.5">
              <label htmlFor="login-password" className="text-xs font-semibold text-slate-300">
                Password
              </label>
              <Input
                id="login-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                required
              />
            </div>

            {error && (
              <div className="p-3 rounded-lg bg-rose-950/40 border border-rose-500/40 text-xs text-rose-300">
                {error}
              </div>
            )}

            <Button
              type="submit"
              variant="glow"
              disabled={submitting}
              className="w-full min-h-[40px]"
            >
              {submitting ? "Signing in..." : "Login"}
            </Button>

            <Button
              type="button"
              variant="outline"
              disabled={submitting}
              onClick={handleGoogleLogin}
              className="w-full border-slate-700 min-h-[40px]"
            >
              Continue with Google
            </Button>
          </CardContent>

          <CardFooter className="border-t border-slate-800/80 pt-4 flex justify-between items-center text-xs">
            <span className="text-slate-400">New student?</span>
            <Link to="/auth/create-acc" className="text-emerald-400 hover:underline flex items-center gap-1 font-semibold">
              Create Account <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}
