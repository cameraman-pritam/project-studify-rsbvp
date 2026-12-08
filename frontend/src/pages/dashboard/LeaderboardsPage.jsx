import React, { useEffect, useState } from "react"
import { useApp } from "@/context/AppContext"
import { fetchLeaderboardEntries } from "@/services/supabaseClient"
import { DashboardSubNav } from "@/components/dashboard/DashboardSubNav"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Trophy, Award } from "lucide-react"

export default function LeaderboardsPage() {
  const { firebaseUser, configStatus } = useApp()
  const [entries, setEntries] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!configStatus.supabase) {
      setLoading(false)
      return
    }
    fetchLeaderboardEntries()
      .then(setEntries)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [configStatus.supabase])

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <DashboardSubNav />

      <div>
        <div className="flex items-center gap-2">
          <Trophy className="w-6 h-6 text-amber-400" />
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Student Leaderboards
          </h1>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Ranked by student mastery, completed checkpoints, and graded tests.
        </p>
      </div>

      <Card className="border-slate-800 bg-slate-900/70">
        <CardHeader>
          <CardTitle className="text-base">Top Performers</CardTitle>
          <CardDescription>Updated automatically whenever a test is completed</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2.5">
          {loading ? (
            <p className="text-xs text-slate-400">Loading leaderboard...</p>
          ) : error ? (
            <p className="text-xs text-rose-400">{error}</p>
          ) : entries.length === 0 ? (
            <p className="text-xs text-slate-400">
              No leaderboard entries yet. Create a profile and complete tests to appear here.
            </p>
          ) : (
            entries.map((row, idx) => {
              const isMe = firebaseUser?.uid === row.firebase_uid
              return (
                <div
                  key={row.firebase_uid}
                  className={`p-3.5 rounded-xl border flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs ${
                    isMe
                      ? "bg-emerald-950/30 border-emerald-500/40"
                      : "bg-slate-950/70 border-slate-800"
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span className="h-7 w-7 rounded-full bg-slate-800 text-amber-400 font-mono font-bold flex items-center justify-center shrink-0">
                      #{idx + 1}
                    </span>
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="font-semibold text-white truncate">
                          {row.student_name}
                        </span>
                        {isMe && <Badge variant="glow" className="text-[10px]">You</Badge>}
                        {row.is_repeater && (
                          <Badge variant="outline" className="text-[10px]">Repeater</Badge>
                        )}
                      </div>
                      <p className="text-[11px] text-slate-400 truncate">
                        {row.school_name || "Independent"} • {row.board_stream} Cl {row.grade_class}
                      </p>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-3 font-mono text-[11px] shrink-0">
                    <span className="text-slate-300">
                      Mastery: <strong className="text-emerald-400">{Math.round((row.average_mastery || 0) * 100)}%</strong>
                    </span>
                    <span className="text-slate-300">Tests: {row.tests_completed}</span>
                    <span className="text-slate-300">Checkpoints: {row.completed_checkpoints}</span>
                    <Badge variant="secondary" className="gap-1">
                      <Award className="w-3 h-3 text-amber-400" />
                      {row.score_points} pts
                    </Badge>
                  </div>
                </div>
              )
            })
          )}
        </CardContent>
      </Card>
    </div>
  )
}
