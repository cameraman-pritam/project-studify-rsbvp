import React from "react"
import { useApp } from "@/context/AppContext"
import { Cpu, HardDrive } from "lucide-react"

export function BackendStatusBadge() {
  const { backendStatus } = useApp()
  const isCrowOnline = backendStatus.connected

  return (
    <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900/90 border border-slate-800 text-xs text-slate-300">
      <span className="relative flex h-2 w-2">
        <span
          className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
            isCrowOnline ? "bg-emerald-400" : "bg-emerald-500"
          }`}
        ></span>
        <span
          className={`relative inline-flex rounded-full h-2 w-2 ${
            isCrowOnline ? "bg-emerald-500" : "bg-emerald-400"
          }`}
        ></span>
      </span>
      {isCrowOnline ? (
        <span className="flex items-center gap-1 text-emerald-400 font-mono">
          <Cpu className="w-3.5 h-3.5" />
          Crow C++ Core (8080)
        </span>
      ) : (
        <span className="flex items-center gap-1 text-slate-300 font-mono">
          <HardDrive className="w-3.5 h-3.5 text-emerald-400" />
          Offline-First DAG Engine
        </span>
      )}
    </div>
  )
}
