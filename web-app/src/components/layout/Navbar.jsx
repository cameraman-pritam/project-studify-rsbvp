import React, { useState } from "react"
import { Link, useLocation } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { BackendStatusBadge } from "@/components/common/BackendStatusBadge"
import {
  Calendar,
  Layers,
  Sparkles,
  BarChart3,
  BookOpen,
  Settings,
  Flame,
  Menu,
  X,
  User,
  GraduationCap
} from "lucide-react"

export function Navbar() {
  const location = useLocation()
  const { profile } = useApp()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const navLinks = [
    { to: "/", label: "Overview", icon: Sparkles },
    { to: "/dashboard", label: "Dashboard", icon: GraduationCap },
    { to: "/timeline", label: "Timeline", icon: Calendar },
    { to: "/practice", label: "Daily DPP", icon: Layers },
    { to: "/analytics", label: "Knowledge DAG", icon: BarChart3 },
    { to: "/syllabus", label: "Syllabus", icon: BookOpen },
    { to: "/settings", label: "Core Config", icon: Settings },
  ]

  const isActive = (path) => {
    if (path === "/") return location.pathname === "/"
    return location.pathname.startsWith(path)
  }

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-xl transition-all">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <Link to="/" className="flex items-center gap-2.5 group">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-700 flex items-center justify-center text-slate-950 font-black shadow-lg shadow-emerald-500/20 group-hover:scale-105 transition-transform">
              S
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-slate-100 tracking-tight text-lg group-hover:text-emerald-400 transition-colors">
                  Studify
                </span>
                <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                  RSBVP '26
                </span>
              </div>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {navLinks.map((link) => {
              const Icon = link.icon
              const active = isActive(link.to)
              return (
                <Link
                  key={link.to}
                  to={link.to}
                  className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                    active
                      ? "text-emerald-400 bg-emerald-500/10 font-semibold"
                      : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50"
                  }`}
                >
                  <Icon className={`w-4 h-4 ${active ? "text-emerald-400" : "text-slate-400"}`} />
                  {link.label}
                </Link>
              )
            })}
          </nav>
        </div>

        <div className="hidden sm:flex items-center gap-3">
          <BackendStatusBadge />

          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs text-amber-300 font-mono">
            <Flame className="w-3.5 h-3.5 fill-amber-400 text-amber-400 animate-pulse" />
            <span>{profile.streak} Days</span>
          </div>

          <Link to="/auth">
            <Button variant="outline" size="sm" className="gap-2 border-slate-700">
              <User className="w-3.5 h-3.5 text-emerald-400" />
              <span className="max-w-[100px] truncate">{profile.name.split(" ")[0]}</span>
              <Badge variant="default" className="text-[10px] px-1.5 py-0">
                {profile.targetExam.toUpperCase()}
              </Badge>
            </Button>
          </Link>
        </div>

        <div className="flex sm:hidden items-center gap-2">
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="sm:hidden border-b border-slate-800 bg-slate-950/95 px-4 pt-2 pb-6 space-y-2">
          <div className="py-2 border-b border-slate-800 mb-2">
            <BackendStatusBadge />
          </div>
          {navLinks.map((link) => {
            const Icon = link.icon
            const active = isActive(link.to)
            return (
              <Link
                key={link.to}
                to={link.to}
                onClick={() => setMobileMenuOpen(false)}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium ${
                  active
                    ? "text-emerald-400 bg-emerald-500/10 font-semibold"
                    : "text-slate-300 hover:bg-slate-800"
                }`}
              >
                <Icon className="w-4 h-4" />
                {link.label}
              </Link>
            )
          })}
          <div className="pt-2">
            <Link to="/auth" onClick={() => setMobileMenuOpen(false)}>
              <Button className="w-full justify-center gap-2">
                <User className="w-4 h-4" />
                Student Profile ({profile.name})
              </Button>
            </Link>
          </div>
        </div>
      )}
    </header>
  )
}
