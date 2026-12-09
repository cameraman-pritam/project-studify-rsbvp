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
  BookOpen,
  Settings,
  Menu,
  X,
  User,
  GraduationCap,
  ClipboardCheck,
} from "lucide-react"

export function Navbar() {
  const location = useLocation()
  const { firebaseUser, profile, availableTests } = useApp()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const navLinks = [
    { to: "/landing", label: "Overview", icon: Sparkles },
    { to: "/dashboard", label: "Dashboard", icon: GraduationCap },
    { to: "/timeline", label: "Schedule", icon: Calendar },
    { to: "/materials/dpp", label: "DPP", icon: Layers },
    { to: "/materials/syllabus", label: "Syllabus", icon: BookOpen },
    ...(availableTests.length > 0
      ? [{ to: "/materials/test", label: `Test (${availableTests.length})`, icon: ClipboardCheck }]
      : []),
    { to: "/settings", label: "Settings", icon: Settings },
  ]

  const isActive = (path) => {
    if (path === "/landing") return location.pathname === "/" || location.pathname === "/landing"
    return location.pathname.startsWith(path)
  }

  const profileTarget = firebaseUser ? "/auth/profile" : "/auth/login"
  const firstName = (profile?.name || firebaseUser?.email || "Sign In").split(" ")[0]

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-800/80 bg-slate-950/85 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2">
        <div className="flex items-center gap-4 min-w-0">
          <Link to="/landing" className="flex items-center gap-2 group shrink-0">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-700 flex items-center justify-center text-slate-950 font-black shadow-lg shadow-emerald-500/20">
              S
            </div>
            <span className="font-bold text-slate-100 tracking-tight text-lg group-hover:text-emerald-400 transition-colors">
              Studify
            </span>
          </Link>

          <nav className="hidden lg:flex items-center gap-1">
            {navLinks.map((link) => {
              const Icon = link.icon
              const active = isActive(link.to)
              return (
                <Link
                  key={link.to}
                  to={link.to}
                  className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${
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

        <div className="hidden md:flex items-center gap-2.5 shrink-0">
          <BackendStatusBadge />
          <Link to={profileTarget}>
            <Button variant="outline" size="sm" className="gap-2 border-slate-700">
              <User className="w-3.5 h-3.5 text-emerald-400" />
              <span className="max-w-[96px] truncate">{firstName}</span>
              {profile?.board_stream && (
                <Badge variant="default" className="text-[10px] px-1.5 py-0 max-w-[70px] truncate">
                  {profile.board_stream}
                </Badge>
              )}
            </Button>
          </Link>
        </div>

        <div className="flex lg:hidden items-center gap-2 shrink-0">
          <div className="hidden sm:block md:hidden">
            <BackendStatusBadge />
          </div>
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle navigation menu"
            className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="lg:hidden border-b border-slate-800 bg-slate-950/95 px-4 pt-2 pb-5 space-y-2">
          <div className="py-2 border-b border-slate-800 mb-2">
            <BackendStatusBadge />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-1">
            {navLinks.map((link) => {
              const Icon = link.icon
              const active = isActive(link.to)
              return (
                <Link
                  key={link.to}
                  to={link.to}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-sm font-medium ${
                    active
                      ? "text-emerald-400 bg-emerald-500/10 font-semibold"
                      : "text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  {link.label}
                </Link>
              )
            })}
          </div>
          <div className="pt-2">
            <Link to={profileTarget} onClick={() => setMobileMenuOpen(false)}>
              <Button className="w-full justify-center gap-2">
                <User className="w-4 h-4" />
                {firebaseUser ? `Profile (${firstName})` : "Login / Create Account"}
              </Button>
            </Link>
          </div>
        </div>
      )}
    </header>
  )
}
