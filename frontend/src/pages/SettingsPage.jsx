import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { API_ORIGIN, checkBackendHealth, getAnswerModelStatus } from "@/services/crowApi"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import {
  Cpu,
  RefreshCw,
  Download,
  CheckCircle2,
  AlertCircle,
  Cloud,
} from "lucide-react"

export default function SettingsPage() {
  const {
    firebaseUser,
    backendStatus,
    annStatus,
    configStatus,
    profile,
    schedule,
    conceptStates,
    dppSets,
    studyTests,
    refreshAll,
    refreshBackendStatus,
  } = useApp()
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
    await refreshBackendStatus()
    if (firebaseUser) {
      await refreshAll()
    }
  }

  const handleExportData = () => {
    const backup = {
      profile,
      schedule,
      conceptStates,
      dppSets,
      studyTests,
      exportedAt: new Date().toISOString(),
    }
    const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" })
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = `studify-export-${profile?.firebase_uid || "guest"}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            System &amp; Service Diagnostics
          </h1>
          <Badge variant="glow">Live Health Check</Badge>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 mt-1">
          Inspect live compute engine connectivity, answer grader readiness, and cloud sync configuration.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-4">
          <CardHeader className="p-0">
            <div className="flex items-center gap-2">
              <Cpu className="w-5 h-5 text-emerald-400" />
              <CardTitle className="text-lg">Scheduling &amp; Grading Engine</CardTitle>
            </div>
            <CardDescription>
              Configured via <code className="text-emerald-400">VITE_API_BASE_URL</code>
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0 space-y-3 text-xs">
            <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 space-y-1.5 font-mono">
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Engine URL:</span>
                <span className="text-slate-200 truncate">{API_ORIGIN}</span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Server Status:</span>
                <span className={backendStatus.connected ? "text-emerald-400" : "text-rose-400"}>
                  {backendStatus.connected ? "ONLINE" : "OFFLINE"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Answer Grader:</span>
                <span className={annStatus?.ready ? "text-emerald-400" : "text-amber-400"}>
                  {annStatus?.ready ? `READY (${annStatus.model_version})` : "NOT READY"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Scheduling Engine:</span>
                <span
                  className={
                    backendStatus.scheduling_engine_ready ? "text-emerald-400" : "text-amber-400"
                  }
                >
                  {backendStatus.scheduling_engine_ready
                    ? `READY (${backendStatus.syllabi_loaded} syllabi)`
                    : "UNAVAILABLE"}
                </span>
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
              Check Health &amp; Refresh State
            </Button>
          </CardFooter>
        </Card>

        <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-4">
          <CardHeader className="p-0">
            <div className="flex items-center gap-2">
              <Cloud className="w-5 h-5 text-sky-400" />
              <CardTitle className="text-lg">Cloud &amp; AI Services</CardTitle>
            </div>
            <CardDescription>
              Account authentication, cloud progress sync, and AI question generation status.
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0 space-y-3 text-xs">
            <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 space-y-1.5 font-mono">
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Account Auth:</span>
                <span className={configStatus.firebase ? "text-emerald-400" : "text-amber-400"}>
                  {configStatus.firebase
                    ? firebaseUser
                      ? `SIGNED IN (${firebaseUser.email || firebaseUser.uid})`
                      : "CONFIGURED (SIGNED OUT)"
                    : "MISSING ENV KEYS"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Cloud Database &amp; Storage:</span>
                <span className={configStatus.supabase ? "text-emerald-400" : "text-amber-400"}>
                  {configStatus.supabase ? "CONFIGURED" : "MISSING ENV KEYS"}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">AI Question Generator:</span>
                <span className={configStatus.gemini ? "text-emerald-400" : "text-amber-400"}>
                  {configStatus.gemini ? "CONFIGURED" : "MISSING API KEY"}
                </span>
              </div>
            </div>
          </CardContent>
          <CardFooter className="p-0 pt-2">
            <Button
              variant="outline"
              size="sm"
              onClick={handleExportData}
              className="w-full justify-center gap-2 border-slate-700 min-h-[40px]"
            >
              <Download className="w-3.5 h-3.5 text-emerald-400" />
              Export Workspace Snapshot (JSON)
            </Button>
          </CardFooter>
        </Card>
      </div>
    </div>
  )
}
