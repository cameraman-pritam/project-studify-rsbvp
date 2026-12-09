import React, { useState } from "react"
import { Link } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import {
  Calendar,
  Layers,
  Sparkles,
  GitFork,
  Cpu,
  ShieldCheck,
  Zap,
  ArrowRight,
  CheckCircle2,
  Brain,
  Target,
  BarChart,
  RefreshCw,
  Clock,
  Compass,
  FileCheck
} from "lucide-react"
import { allSyllabi } from "@/data/syllabi"

export default function LandingPage() {
  const [selectedRoute, setSelectedRoute] = useState("jee")
  const activeSyllabus = allSyllabi.find((s) => s.id === selectedRoute) || allSyllabi[0]

  return (
    <div className="space-y-24 pb-16">
      <section className="relative pt-20 pb-16 overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-emerald-950/30 via-slate-950/80 to-slate-950 -z-10" />
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none -z-10" />

        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-8">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-medium tracking-wide">
            <Sparkles className="w-3.5 h-3.5" />
            <span>RSBVP 2026–27 Official Exhibition Prototype • AI For Smart Education</span>
          </div>

          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold text-white tracking-tight leading-[1.1]">
            Master Any Exam with <br />
            <span className="bg-gradient-to-r from-emerald-400 via-teal-300 to-emerald-500 bg-clip-text text-transparent">
              Self-Recalibrating
            </span>{" "}
            Timelines
          </h1>

          <p className="max-w-3xl mx-auto text-lg sm:text-xl text-slate-300 leading-relaxed font-light">
            Traditional timetables break the moment you fall behind. <strong>Project Studify</strong> builds a weightage-aware study roadmap from your syllabus or school blueprint, tests your understanding after each study day, and automatically reshapes tomorrow&apos;s plan around what you need most.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Link to="/dashboard">
              <Button size="lg" variant="glow" className="gap-2.5 text-base px-8 h-13">
                <Compass className="w-5 h-5 fill-slate-950" />
                Launch Student Dashboard
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
            <Link to="/materials/dpp">
              <Button size="lg" variant="outline" className="gap-2 text-base px-6 h-13 border-slate-700">
                <Layers className="w-5 h-5 text-emerald-400" />
                Practice AI DPP Sets
              </Button>
            </Link>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 max-w-4xl mx-auto pt-10">
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-left">
              <div className="flex items-center gap-2 text-emerald-400 text-sm font-semibold mb-1">
                <ShieldCheck className="w-4 h-4" />
                Weightage-First
              </div>
              <p className="text-xs text-slate-400">Prioritizes high-impact chapters and school blueprints.</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-left">
              <div className="flex items-center gap-2 text-emerald-400 text-sm font-semibold mb-1">
                <GitFork className="w-4 h-4" />
                Topic Dependencies
              </div>
              <p className="text-xs text-slate-400">Identifies prerequisite gaps when a concept feels hard.</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-left">
              <div className="flex items-center gap-2 text-emerald-400 text-sm font-semibold mb-1">
                <RefreshCw className="w-4 h-4" />
                Auto-Recalibration
              </div>
              <p className="text-xs text-slate-400">Rebalances Priority &amp; Importance after every test.</p>
            </div>
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-left">
              <div className="flex items-center gap-2 text-emerald-400 text-sm font-semibold mb-1">
                <Cpu className="w-4 h-4" />
                Smart Grading
              </div>
              <p className="text-xs text-slate-400">Evaluates conceptual short answers instantly.</p>
            </div>
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center space-y-4 mb-12">
          <Badge variant="glow">Syllabus Ingestion Engine</Badge>
          <h2 className="text-3xl sm:text-4xl font-bold text-white tracking-tight">
            Pre-loaded Academic Tracks & Syllabi
          </h2>
          <p className="text-slate-400 max-w-2xl mx-auto text-sm sm:text-base">
            Every chapter is broken into micro-concepts, mapped with prerequisites, estimated completion hours, and examination weightages.
          </p>
        </div>

        <div className="flex flex-wrap justify-center gap-2 mb-8">
          {allSyllabi.map((syllabus) => (
            <button
              key={syllabus.id}
              onClick={() => setSelectedRoute(syllabus.id)}
              className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
                selectedRoute === syllabus.id
                  ? "bg-emerald-600 text-white shadow-lg shadow-emerald-500/20 font-semibold"
                  : "bg-slate-900/80 text-slate-400 hover:text-white hover:bg-slate-800 border border-slate-800"
              }`}
            >
              {syllabus.name}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="lg:col-span-1 border-slate-800 bg-slate-900/80">
            <CardHeader>
              <div className="flex items-center justify-between">
                <Badge variant="secondary">{activeSyllabus.category}</Badge>
                <span className="text-xs font-mono text-emerald-400">{activeSyllabus.recommendedPace}</span>
              </div>
              <CardTitle className="text-2xl mt-2">{activeSyllabus.name}</CardTitle>
              <CardDescription>{activeSyllabus.description}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 text-sm">
              <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80 space-y-2">
                <div className="flex justify-between text-xs">
                  <span className="text-slate-400">Total Micro-Chapters:</span>
                  <span className="font-semibold text-slate-200">{activeSyllabus.totalChapters}</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-slate-400">Estimated Total Hours:</span>
                  <span className="font-semibold text-emerald-400">{activeSyllabus.estimatedHours} Hours</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-slate-400">Target Score Goal:</span>
                  <span className="font-semibold text-teal-300">{activeSyllabus.targetScore}</span>
                </div>
              </div>

              <Link to="/timeline" className="block pt-2">
                <Button className="w-full gap-2" variant="glow">
                  <Calendar className="w-4 h-4" />
                  Generate {activeSyllabus.id.toUpperCase()} Timeline
                </Button>
              </Link>
            </CardContent>
          </Card>

          <div className="lg:col-span-2 grid grid-cols-1 sm:grid-cols-2 gap-4">
            {activeSyllabus.subjects.map((sub) => (
              <Card key={sub.id} className="border-slate-800/70 bg-slate-900/50 hover:border-slate-700 transition-colors">
                <CardHeader className="pb-3">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-lg text-emerald-400">{sub.name}</CardTitle>
                    <span className="text-xs text-slate-500 font-mono">{sub.chapters.length} Core Modules</span>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  {sub.chapters.slice(0, 3).map((ch) => (
                    <div key={ch.id} className="p-2.5 rounded-lg bg-slate-950/50 border border-slate-800 text-xs">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-semibold text-slate-200">{ch.name}</span>
                        <Badge variant="outline" className="text-[10px] py-0">{ch.weightage}</Badge>
                      </div>
                      <p className="text-[11px] text-slate-400 line-clamp-1">
                        {ch.concepts.slice(0, 2).join(" • ")}
                      </p>
                    </div>
                  ))}
                  {sub.chapters.length > 3 && (
                    <p className="text-[11px] text-slate-500 text-center font-mono">
                      + {sub.chapters.length - 3} additional chapters in syllabus database
                    </p>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="p-8 sm:p-12 rounded-3xl bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 shadow-2xl relative overflow-hidden">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div className="space-y-6">
              <Badge variant="glow">How Studify Works</Badge>
              <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
                Study Smarter. <br />
                <span className="text-emerald-400">Zero Burnout.</span>
              </h2>
              <p className="text-slate-300 text-sm sm:text-base leading-relaxed">
                When you struggle with Rotational Dynamics, static timetables keep pushing ahead. Studify spots the weak foundation (like Vectors or Work-Energy), gives you targeted practice, and reorders your upcoming days automatically.
              </p>

              <div className="space-y-3 pt-2">
                <div className="flex items-start gap-3">
                  <div className="h-6 w-6 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs font-bold mt-0.5">
                    1
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-slate-200">Syllabus &amp; Blueprint Mapping</h4>
                    <p className="text-xs text-slate-400">Chapters and school blueprints are organized by exam weightage and prerequisites.</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="h-6 w-6 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs font-bold mt-0.5">
                    2
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-slate-200">Daily Practice &amp; Check-In Tests</h4>
                    <p className="text-xs text-slate-400">Finish a day&apos;s plan to unlock custom conceptual tests and DPP problem sets.</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="h-6 w-6 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs font-bold mt-0.5">
                    3
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-slate-200">Mastery &amp; Retention Tracking</h4>
                    <p className="text-xs text-slate-400">Continuously updates how strong you are in every topic and when to revise.</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="h-6 w-6 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-xs font-bold mt-0.5">
                    4
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-slate-200">Importance × Priority Scheduling</h4>
                    <p className="text-xs text-slate-400">Balances exam importance with what you still need to learn, keeping daily hours realistic.</p>
                  </div>
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-6 space-y-4 shadow-xl">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-emerald-400" />
                  <span className="text-xs font-mono text-slate-200 font-semibold">Live Adaptation Preview</span>
                </div>
                <Badge variant="glow">Example</Badge>
              </div>

              <div className="space-y-3 font-mono text-xs">
                <div className="p-3 rounded-lg bg-slate-900 border border-slate-800/80">
                  <span className="text-slate-500">// Weak Prerequisite Detected</span>
                  <p className="text-rose-400 mt-1">Topic: Rotational Dynamics (Mastery: 42%)</p>
                  <p className="text-emerald-400">→ Boosted Priority: Vectors &amp; Work-Energy</p>
                </div>

                <div className="p-3 rounded-lg bg-slate-900 border border-slate-800/80">
                  <span className="text-slate-500">// Next-Day Schedule Adjustment</span>
                  <p className="text-slate-300 mt-1">Original Day 4 Plan: 3h Modern Physics</p>
                  <p className="text-teal-300">Adapted Day 4 Plan: 1.5h Vector Foundation + 2h Modern Physics</p>
                  <p className="text-slate-400 text-[11px] mt-1">Daily Budget Respected • Completed Days Preserved</p>
                </div>

                <div className="flex items-center justify-between pt-2 text-[11px] text-slate-400">
                  <span>Recalculated automatically after test</span>
                  <span className="text-emerald-400">Updated in real time</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center space-y-3 mb-8">
          <Badge variant="purple">Under the Hood</Badge>
          <h2 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            Architecture &amp; Technology Stack
          </h2>
          <p className="text-slate-400 max-w-2xl mx-auto text-xs sm:text-sm">
            Engineered by combining high-speed native C++ compute with modern cloud persistence and AI question generation.
          </p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/60 space-y-1.5">
            <div className="text-sm font-semibold text-emerald-400">Crow C++ &amp; Custom Scheduler</div>
            <p className="text-xs text-slate-400">
              C++20 HTTP backend running Beta mastery estimation, forgetting-curve retention, and Importance × Priority optimization.
            </p>
          </div>
          <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/60 space-y-1.5">
            <div className="text-sm font-semibold text-emerald-400">LibTorch C++ Neural Network (ANN)</div>
            <p className="text-xs text-slate-400">
              Locally trained 16-feature MLP trained on MohlerASAG to grade student short answers against reference answers without LLM calls.
            </p>
          </div>
          <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/60 space-y-1.5">
            <div className="text-sm font-semibold text-emerald-400">Firebase, Supabase &amp; Gemini AI</div>
            <p className="text-xs text-slate-400">
              Firebase Authentication &amp; Hosting, Supabase Postgres + Storage for profiles, blueprints, schedules, and leaderboards, plus Gemini AI for DPP &amp; test generation.
            </p>
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-8">
        <div className="p-10 rounded-3xl bg-slate-900/60 border border-slate-800 space-y-6">
          <h2 className="text-3xl font-bold text-white tracking-tight">
            Ready to Build Your Perfect Adaptive Schedule?
          </h2>
          <p className="text-slate-400 max-w-xl mx-auto text-sm">
            Set your target hours, select your course, and watch the offline intelligence construct your customized daily syllabus roadmap.
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            <Link to="/auth/create-acc">
              <Button size="lg" variant="glow" className="gap-2">
                <Brain className="w-5 h-5 fill-slate-950" />
                Create Student Profile
              </Button>
            </Link>
            <Link to="/timeline">
              <Button size="lg" variant="outline" className="gap-2">
                <Calendar className="w-5 h-5 text-emerald-400" />
                View Schedule Timeline
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}
