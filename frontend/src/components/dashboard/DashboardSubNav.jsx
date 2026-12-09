import React from "react"
import { Link, useLocation } from "react-router-dom"
import { LayoutDashboard, Trophy, BarChart3, CheckSquare } from "lucide-react"

const TABS = [
  { to: "/dashboard", label: "Overview", icon: LayoutDashboard, exact: true },
  { to: "/dashboard/leaderboards", label: "Leaderboards", icon: Trophy },
  { to: "/dashboard/stats", label: "Stats & Reports", icon: BarChart3 },
  { to: "/dashboard/checkpoints", label: "Checkpoints", icon: CheckSquare },
]

export function DashboardSubNav() {
  const { pathname } = useLocation()

  return (
    <div className="flex flex-wrap items-center gap-2 border-b border-slate-800 pb-3">
      {TABS.map((tab) => {
        const Icon = tab.icon
        const active = tab.exact ? pathname === tab.to : pathname.startsWith(tab.to)
        return (
          <Link
            key={tab.to}
            to={tab.to}
            className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs sm:text-sm font-medium transition-colors min-h-[38px] ${
              active
                ? "bg-emerald-500/15 text-emerald-400 border border-emerald-500/40 font-semibold"
                : "bg-slate-900/60 text-slate-400 border border-slate-800 hover:text-slate-100"
            }`}
          >
            <Icon className="w-4 h-4 shrink-0" />
            <span>{tab.label}</span>
          </Link>
        )
      })}
    </div>
  )
}
