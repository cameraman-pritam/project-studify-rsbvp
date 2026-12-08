import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { API_ORIGIN, checkBackendHealth, getAnswerModelStatus } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import {
  Cpu,
  HardDrive,
  RefreshCw,
  Download,
  CheckCircle2,
  AlertCircle,
} from "lucide-react"

export default function SettingsPage() {
  const { backendStatus, annStatus, profile, schedule, knowledgeState, progressSummary, refreshAll } =
    useApp()
  const [testingConnection, setTestingConnection] = useState(false)
  const [testResult, setTestResult] = useState(null)

  const handleTestConnection = async () => {
    setTestingConnection(true)
    const [h, a] = await Promise.all([
      checkBackendHealth(),
      getAnswerModelStatus().catch(() => null),
    ])
    setTestingConnection(false)
    setTestResult({ health: h, ann: a })
    await refreshAll()
  }

  const handleExportData = () => {
    const backup = {
      profile,
      schedule,
      knowledgeState,
      progressSummary,
      exportedAt: new Date().toISOString(),
    }
    const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" })
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = `studify-export-${profile?.student_id || "student"}.json`
    a.click()
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            System & Backend Diagnostics
          </h1>
          <Badge variant="glow">Crow C++ + LibTorch + SQLite</Badge>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Inspect live C++ server connectivity, LibTorch ANN readiness, and export persisted telemetry.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-4">
          <CardHeader className="p-0">
            <div className="flex items-center gap-2">
              <Cpu className="w-5 h-5 text-emerald-400" />
              <CardTitle className="text-lg">Crow C++ Backend Connection</CardTitle>
            </div>
            <CardDescription>
              Configured via <code className="text-emerald-400">VITE_API_BASE_URL</code>
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0 space-y-3 text-xs">
            <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 space-y-1.5 font-mono">
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">API Origin:</span>
                <span className="text-slate-200 truncate">{API_ORIGIN}</span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Server Status:</span>
                <span className={backendStatus.connected ? "text-emerald-400" : "text-rose-400"}>
                  {backendStatus.connected ? "ONLINE" : "OFFLINE"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">ANN Readiness:</span>
                <span className={annStatus?.ready ? "text-emerald-400" : "text-amber-400"}>
                  {annStatus?.ready ? `READY (${annStatus.model_version})` : "NOT READY"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Scheduling Engine:</span>
                <span className={backendStatus.scheduling_engine_ready ? "text-emerald-400" : "text-amber-400"}>
                  {backendStatus.scheduling_engine_ready
                    ? `READY (${backendStatus.syllabi_loaded} syllabi)`
                    : "UNAVAILABLE"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">SQLite Schema:</span>
                <span className="text-slate-200">v{backendStatus.schema_version ?? "-"}</span>
              </div>
            </div>

            {testResult && (
              <div
                className={`p-3 rounded-lg border text-xs flex items-center gap-2 ${
                  testResult.health.connected
                    ? "bg-emerald-950/40 border-emerald-500/40 text-emerald-300"
                    : "bg-rose-950/40 border-rose-500/40 text-rose-300"
                }`}
              >
                {testResult.health.connected ? (
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 shrink-0" />
                )}
                <span>
                  {testResult.health.connected
                    ? `Backend replied in ${testResult.health.latencyMs}ms.`
                    : testResult.health.error || "Backend unreachable."}
                </span>
              </div>
            )}
          </CardContent>
          <CardFooter className="p-0 pt-2">
            <Button
              variant="outline"
              size="sm"
              disabled={testingConnection}
              onClick={handleTestConnection}
              className="w-full gap-2 border-slate-700 bg-slate-950 min-h-[40px]"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${testingConnection ? "animate-spin" : ""}`} />
              Check Health & Refresh State
            </Button>
          </CardFooter>
        </Card>

        <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-4">
          <CardHeader className="p-0">
            <div className="flex items-center gap-2">
              <HardDrive className="w-5 h-5 text-emerald-400" />
              <CardTitle className="text-lg">Persistence & Export</CardTitle>
            </div>
            <CardDescription>
              Authoritative student, assessment, knowledge state, and schedule records are stored in SQLite on the C++ backend.
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0 space-y-3 text-xs">
            <Button
              variant="outline"
              size="sm"
              onClick={handleExportData}
              className="w-full justify-center gap-2 border-slate-700 min-h-[40px]"
            >
              <Download className="w-3.5 h-3.5 text-emerald-400" />
              Export Backend Snapshot (JSON)
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
