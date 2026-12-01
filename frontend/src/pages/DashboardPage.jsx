import React, { useState } from "react"
import { Link } from "react-router-dom"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { RecalibrateModal } from "@/components/common/RecalibrateModal"
import {
  Calendar,
  CheckCircle2,
  Clock,
  Flame,
  Layers,
  ArrowRight,
  RefreshCw,
  AlertTriangle,
  BrainCircuit,
  Compass,
  BookOpen,
  Sparkles,
  Zap
} from "lucide-react"

export default function DashboardPage() {
  const { profile, timeline, markTaskToggle, bktSkills } = useApp()
  const [isRecalibrateOpen, setIsRecalibrateOpen] = useState(false)

  const activeDay = timeline.timelineDays.find((d) => d.status === "active") || timeline.timelineDays[2]
  const todayTasks = activeDay?.tasks || []
  const completedCount = todayTasks.filter((t) => t.completed).length
  const todayProgress = todayTasks.length > 0 ? Math.round((completedCount / todayTasks.length) * 100) : 0

  const weakSkills = Object.entries(bktSkills).filter(([_, data]) => data.pL < 0.6)

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900/90 to-emerald-950/40 border border-slate-800 shadow-xl">
        <div className="space-y-1.5">
          <div className="flex items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Welcome back, {profile.name}
            </h1>
            <Badge variant="glow" className="font-mono text-[11px]">
              {profile.targetExam.toUpperCase()} {profile.targetYear}
            </Badge>
          </div>
          <p className="text-sm text-slate-400">
            Day {activeDay?.dayNumber || 3} of {timeline.totalDays} • Target: {profile.dailyHoursTarget}h/day • Local C++ Core Active
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsRecalibrateOpen(true)}
            className="gap-2 border-slate-700 bg-slate-900"
          >
            <RefreshCw className="w-4 h-4 text-emerald-400" />
            Recalibrate Schedule
          </Button>

          <Link to="/practice">
            <Button size="sm" variant="glow" className="gap-2">
              <Layers className="w-4 h-4 fill-slate-950" />
              Start Daily DPP
            </Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Study Streak</span>
              <Flame className="w-4 h-4 text-amber-400 fill-amber-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-white">
              {profile.streak} Days
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-xs text-emerald-400 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              Consistent pace maintained
            </p>
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Today's Focus Target</span>
              <Clock className="w-4 h-4 text-emerald-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-white">
              {profile.dailyHoursTarget} Hours
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between text-xs text-slate-400 mb-1.5">
              <span>Progress: {completedCount}/{todayTasks.length} tasks</span>
              <span className="font-semibold text-emerald-400">{todayProgress}%</span>
            </div>
            <Progress value={todayProgress} />
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Cognitive Fatigue Score</span>
              <BrainCircuit className="w-4 h-4 text-teal-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-teal-300">
              {profile.cognitiveFatigueScore} / 100
            </CardTitle>
          </CardHeader>
          <CardContent>
            <Badge variant="default" className="text-[10px] py-0 font-normal">
              Optimal Learning Window (Low Fatigue)
            </Badge>
          </CardContent>
        </Card>

        <Card className="border-slate-800 bg-slate-900/60">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">Schedule Adaptation</span>
              <Zap className="w-4 h-4 text-emerald-400" />
            </div>
            <CardTitle className="text-2xl font-bold font-mono text-white">
              v{timeline.calibrationVersion || 1}.0
            </CardTitle>
          </CardHeader>
          <CardContent>
            <span className="text-xs text-slate-400">
              {timeline.recalibrationReason || "Optimal DAG Sequence active"}
            </span>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Compass className="w-5 h-5 text-emerald-400" />
                    Today's Micro-Study Block
                  </CardTitle>
                  <CardDescription>
                    Day {activeDay?.dayNumber} • High Priority Learning Queue
                  </CardDescription>
                </div>
                <Badge variant={todayProgress === 100 ? "default" : "secondary"}>
                  {completedCount}/{todayTasks.length} Completed
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {todayTasks.length === 0 ? (
                <div className="p-6 text-center text-slate-400">
                  <p>Rest day or light review scheduled. Cognitive recovery active.</p>
                </div>
              ) : (
                todayTasks.map((task) => (
                  <div
                    key={task.id}
                    className={`flex items-start justify-between p-4 rounded-xl border transition-all ${
                      task.completed
                        ? "bg-emerald-950/20 border-emerald-500/30 text-slate-300"
                        : "bg-slate-950/70 border-slate-800 text-slate-200 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <button
                        onClick={() => markTaskToggle(activeDay.dayNumber, task.id)}
                        className={`mt-0.5 h-5 w-5 rounded-md border flex items-center justify-center transition-colors cursor-pointer ${
                          task.completed
                            ? "bg-emerald-500 border-emerald-500 text-slate-950"
                            : "border-slate-600 hover:border-emerald-400 bg-slate-900"
                        }`}
                      >
                        {task.completed && <CheckCircle2 className="w-4 h-4 stroke-[3]" />}
                      </button>

                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span
                            className={`text-sm font-semibold ${
                              task.completed ? "line-through text-slate-400" : "text-white"
                            }`}
                          >
                            {task.chapterName}
                          </span>
                          <Badge variant="outline" className="text-[10px] py-0">
                            {task.subjectName}
                          </Badge>
                          {task.isDiagnosticBooster && (
                            <Badge variant="glow" className="text-[10px] py-0">
                              Diagnostic Booster
                            </Badge>
                          )}
                          {task.recalibrated && (
                            <Badge variant="warning" className="text-[10px] py-0">
                              Genetic Remapped
                            </Badge>
                          )}
                        </div>
                        <p className="text-xs text-slate-400">
                          Focus: <span className="text-emerald-300">{task.concept}</span>
                        </p>
                      </div>
                    </div>

                    <div className="text-right shrink-0">
                      <span className="text-xs font-mono font-semibold text-slate-300">
                        {task.allocatedHours}h
                      </span>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
            <CardFooter className="flex items-center justify-between border-t border-slate-800/80 pt-4">
              <span className="text-xs text-slate-400">
                Tick blocks as you finish them to keep your local timeline synced.
              </span>
              <Link to="/timeline">
                <Button variant="ghost" size="sm" className="gap-1 text-emerald-400">
                  Full Timeline <ArrowRight className="w-3.5 h-3.5" />
                </Button>
              </Link>
            </CardFooter>
          </Card>

          {weakSkills.length > 0 && (
            <Card className="border-amber-500/30 bg-amber-950/10">
              <CardHeader className="pb-3">
                <div className="flex items-center gap-2 text-amber-400">
                  <AlertTriangle className="w-4 h-4" />
                  <CardTitle className="text-base text-amber-300">
                    BKT Foundational Deficit Flagged
                  </CardTitle>
                </div>
                <CardDescription className="text-slate-400">
                  The Bayesian diagnostic module identified sub-60% mastery on prerequisite concepts.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                {weakSkills.map(([skillKey, skill]) => (
                  <div
                    key={skillKey}
                    className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900/80 border border-slate-800 text-xs"
                  >
                    <div>
                      <span className="font-semibold text-slate-200">{skill.label}</span>
                      <p className="text-[11px] text-slate-400">
                        Skill ID: <span className="font-mono">{skillKey}</span>
                      </p>
                    </div>
                    <div className="text-right">
                      <span className="font-mono font-semibold text-amber-400">
                        {Math.round(skill.pL * 100)}% Mastery
                      </span>
                    </div>
                  </div>
                ))}
              </CardContent>
              <CardFooter className="pt-2">
                <Link to="/analytics" className="w-full">
                  <Button variant="outline" size="sm" className="w-full border-amber-500/30 text-amber-300 hover:bg-amber-950/30 gap-1.5">
                    <BrainCircuit className="w-4 h-4" />
                    Inspect In DAG Knowledge Graph
                  </Button>
                </Link>
              </CardFooter>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Layers className="w-4 h-4 text-emerald-400" />
                Daily Practice Test (DPP)
              </CardTitle>
              <CardDescription>
                Micro-assessments generated on-the-fly to validate your conceptual understanding.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 text-xs space-y-2">
                <div className="flex justify-between">
                  <span className="text-slate-400">Today's Topic:</span>
                  <span className="font-semibold text-slate-200">
                    {todayTasks[0]?.chapterName || "Kinematics & Vectors"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Format:</span>
                  <span className="text-emerald-400">Parameterized Questions</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Scoring Engine:</span>
                  <span className="font-mono text-slate-300">Item Response Theory</span>
                </div>
              </div>

              <Link to="/practice" className="block">
                <Button className="w-full gap-2" variant="glow">
                  <Sparkles className="w-4 h-4 fill-slate-950" />
                  Launch Daily Diagnostic
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="border-slate-800 bg-slate-900/70">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-emerald-400" />
                Quick Actions
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <Button
                variant="outline"
                className="w-full justify-between border-slate-800 hover:border-slate-700 text-xs"
                onClick={() => setIsRecalibrateOpen(true)}
              >
                <span className="flex items-center gap-2">
                  <RefreshCw className="w-3.5 h-3.5 text-emerald-400" />
                  Simulate Missed Day
                </span>
                <span className="text-slate-500 font-mono">Genetic Remap</span>
              </Button>

              <Link to="/syllabus" className="block">
                <Button
                  variant="outline"
                  className="w-full justify-between border-slate-800 hover:border-slate-700 text-xs"
                >
                  <span className="flex items-center gap-2">
                    <BookOpen className="w-3.5 h-3.5 text-emerald-400" />
                    Browse Syllabus Modules
                  </span>
                  <span className="text-slate-500 font-mono">68 Chapters</span>
                </Button>
              </Link>

              <Link to="/auth" className="block">
                <Button
                  variant="outline"
                  className="w-full justify-between border-slate-800 hover:border-slate-700 text-xs"
                >
                  <span className="flex items-center gap-2">
                    <Compass className="w-3.5 h-3.5 text-emerald-400" />
                    Switch Target Exam / Hours
                  </span>
                  <span className="text-slate-500 font-mono">Profile</span>
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>

      <RecalibrateModal
        open={isRecalibrateOpen}
        onOpenChange={setIsRecalibrateOpen}
      />
    </div>
  )
}
