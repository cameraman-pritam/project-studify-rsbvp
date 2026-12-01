import React from "react"
import { Outlet } from "react-router-dom"
import { Navbar } from "./Navbar"
import { Footer } from "./Footer"
import { useApp } from "@/context/AppContext"
import { RefreshCw, X } from "lucide-react"

export function AppLayout() {
  const { recalibrationNotice, clearNotice } = useApp()

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-emerald-500/30 selection:text-emerald-300">
      <Navbar />

      {recalibrationNotice && (
        <div className="bg-emerald-950/80 border-b border-emerald-500/40 text-emerald-200 px-4 py-2.5 text-xs transition-all animate-in slide-in-from-top duration-300">
          <div className="max-w-7xl mx-auto flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <RefreshCw className="w-4 h-4 text-emerald-400 animate-spin shrink-0" />
              <span>
                <strong className="font-semibold text-emerald-300">
                  {recalibrationNotice.title}:
                </strong>{" "}
                {recalibrationNotice.message}
              </span>
            </div>
            <button
              onClick={clearNotice}
              className="text-emerald-400/80 hover:text-emerald-200 p-1"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      <main className="flex-1">
        <Outlet />
      </main>

      <Footer />
    </div>
  )
}
