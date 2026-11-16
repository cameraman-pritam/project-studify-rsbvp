import React from "react"
import { ShieldCheck, Cpu, Code2, Award, ExternalLink } from "lucide-react"

export function Footer() {
  return (
    <footer className="border-t border-slate-800/80 bg-slate-950 text-slate-400 py-12 px-4 sm:px-6 lg:px-8 mt-20">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="space-y-3 md:col-span-1">
          <div className="flex items-center gap-2">
            <div className="h-7 w-7 rounded-lg bg-emerald-500 flex items-center justify-center text-slate-950 font-bold text-sm">
              S
            </div>
            <span className="font-bold text-slate-100 text-base">Project Studify</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Privacy-preserving, offline-first adaptive learning ecosystem engineered with a custom C++ Crow backend, DAG knowledge graphs, and dynamic Bayesian calibration.
          </p>
          <div className="flex items-center gap-2 text-xs text-emerald-400 font-mono">
            <Award className="w-4 h-4" />
            <span>RSBVP 2026–27 State Science Fair</span>
          </div>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-slate-200 mb-3 uppercase tracking-wider text-xs">Exhibition Core</h4>
          <ul className="space-y-2 text-xs">
            <li className="flex items-center gap-1.5 hover:text-emerald-400 cursor-pointer">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" /> 100% On-Device & Privacy First
            </li>
            <li className="flex items-center gap-1.5 hover:text-emerald-400 cursor-pointer">
              <Cpu className="w-3.5 h-3.5 text-emerald-400" /> C++ Crow Daemon & ANN Scoring
            </li>
            <li className="flex items-center gap-1.5 hover:text-emerald-400 cursor-pointer">
              <Code2 className="w-3.5 h-3.5 text-emerald-400" /> BKT & Genetic Remapper
            </li>
          </ul>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-slate-200 mb-3 uppercase tracking-wider text-xs">Study Tracks</h4>
          <ul className="space-y-2 text-xs">
            <li><span className="hover:text-emerald-400 transition-colors">JEE Main & Advanced Track</span></li>
            <li><span className="hover:text-emerald-400 transition-colors">NEET-UG Medical Track</span></li>
            <li><span className="hover:text-emerald-400 transition-colors">NDA & Naval Academy Track</span></li>
            <li><span className="hover:text-emerald-400 transition-colors">CBSE Class 10, 11 & 12 Boards</span></li>
          </ul>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-slate-200 mb-3 uppercase tracking-wider text-xs">RSBVP Theme</h4>
          <p className="text-xs text-slate-400 leading-relaxed mb-3">
            Sub-theme: <strong className="text-slate-200">AI for Better Life & Smart Education</strong>. Designed to alleviate student cognitive burnout, unequal internet access, and high-stakes exam anxiety.
          </p>
          <span className="text-[11px] font-mono text-slate-500">
            Local Core: Crow.cpp | React 19 | Tailwind CSS v4
          </span>
        </div>
      </div>

      <div className="max-w-7xl mx-auto border-t border-slate-800/60 mt-8 pt-6 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-4">
        <p>© 2026 Project Studify. Built for RSBVP / RBVP Science Exhibition.</p>
        <p className="font-mono text-[11px] text-slate-400">
          Atmanirbhar Bharat • Edge-Native Educational AI
        </p>
      </div>
    </footer>
  )
}
