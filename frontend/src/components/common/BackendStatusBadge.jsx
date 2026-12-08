import React from "react"
import { useApp } from "@/context/AppContext"
import { Cpu, AlertTriangle } from "lucide-react"

export function BackendStatusBadge() {
  const { backendStatus } = useApp()
  const isCrowOnline = Boolean(backendStatus?.connected)

  return (
    <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900/90 border border-slate-800 text-xs text-slate-300">
      <span className="relative flex h-2 w-2 shrink-0">
        {isCrowOnline && (
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 bg-emerald-400" />
        )}
        <span
          className={`relative inline-flex rounded-full h-2 w-2 ${
            isCrowOnline ? "bg-emerald-500" : "bg-rose-500"
          }`}
        />
      </span>
      {isCrowOnline ? (
        <span className="flex items-center gap-1.5 text-emerald-400 font-mono whitespace-nowrap">
          <Cpu className="w-3.5 h-3.5 shrink-0" />
          <span>Crow C++ (8080)</span>
          {!backendStatus.ann_ready && (
            <span className="text-amber-300 text-[10px]">• ANN Off</span>
          )}
        </span>
      ) : (
        <span className="flex items-center gap-1.5 text-rose-400 font-mono whitespace-nowrap">
          <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
          <span>Backend Offline</span>
        </span>
      )}
    </div>
  )
}
