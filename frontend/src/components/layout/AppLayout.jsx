import React from "react"
import { Outlet } from "react-router-dom"
import { Navbar } from "./Navbar"
import { Footer } from "./Footer"
import { useApp } from "@/context/AppContext"
import { RefreshCw, X, AlertTriangle } from "lucide-react"
import { Button } from "@/components/ui/button"

export function AppLayout() {
  const { recalibrationNotice, clearNotice, backendError, refreshAll, isLoading } = useApp()

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-emerald-500/30 selection:text-emerald-300 overflow-x-hidden">
      <Navbar />

      {backendError && (
        <div className="bg-rose-950/80 border-b border-rose-500/40 text-rose-200 px-4 py-2.5 text-xs">
          <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2 min-w-0">
              <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
              <span className="break-words">
                <strong className="font-semibold text-rose-300">Backend Notice:</strong>{" "}
                {backendError}
              </span>
            </div>
            <Button
              size="sm"
              variant="outline"
              disabled={isLoading}
              onClick={() => refreshAll()}
              className="h-7 px-2.5 text-xs border-rose-500/40 text-rose-200 hover:bg-rose-900/40 shrink-0"
            >
              <RefreshCw className={`w-3.5 h-3.5 mr-1 ${isLoading ? "animate-spin" : ""}`} />
              Retry
            </Button>
          </div>
        </div>
      )}

      {recalibrationNotice && (
        <div className="bg-emerald-950/80 border-b border-emerald-500/40 text-emerald-200 px-4 py-2.5 text-xs transition-all">
          <div className="max-w-7xl mx-auto flex items-center justify-between gap-3">
            <div className="flex items-center gap-2 min-w-0">
              <RefreshCw className="w-4 h-4 text-emerald-400 shrink-0" />
              <span className="break-words">
                <strong className="font-semibold text-emerald-300">
                  {recalibrationNotice.title}:
                </strong>{" "}
                {recalibrationNotice.message}
              </span>
            </div>
            <button
              onClick={clearNotice}
              aria-label="Dismiss notification"
              className="text-emerald-400/80 hover:text-emerald-200 p-1 shrink-0 cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      <main className="flex-1 w-full">
        <Outlet />
      </main>

      <Footer />
    </div>
  )
}
