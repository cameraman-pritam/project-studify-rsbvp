import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import {
  GitFork,
  BrainCircuit,
  BarChart3,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  ShieldCheck,
  Zap,
  Info
} from "lucide-react"

export default function AnalyticsPage() {
  const { bktSkills, profile } = useApp()
  const [selectedNode, setSelectedNode] = useState("rotation_torque")

  const dagNodes = [
    {
      id: "skill_vec_kin",
      label: "Vectors & Coordinate Geometry",
      subject: "Mathematics / Physics",
      mastery: 84,
      status: "mastered",
      prerequisites: [],
      dependencies: ["phy-kinematics", "phy-nlm"],
      desc: "Cartesian resolution, unit vectors, dot and cross products. Mastered foundational root.",
    },
    {
      id: "linear_motion",
      label: "1D Kinematics & Calculus",
      subject: "Physics",
      mastery: 91,
      status: "mastered",
      prerequisites: ["skill_vec_kin"],
      dependencies: ["phy-nlm", "phy-wpe"],
      desc: "Differential and integral forms of motion. Strong competency.",
    },
    {
      id: "phy-nlm",
      label: "Laws of Motion & Free Body Diagrams",
      subject: "Physics",
      mastery: 78,
      status: "in_progress",
      prerequisites: ["linear_motion", "skill_vec_kin"],
      dependencies: ["phy-wpe", "rotation_torque"],
      desc: "Inertial frames, friction models, and pulley constraints.",
    },
    {
      id: "phy-wpe",
      label: "Work, Energy & Conservative Fields",
      subject: "Physics",
      mastery: 72,
      status: "in_progress",
      prerequisites: ["phy-nlm"],
      dependencies: ["rotation_torque"],
      desc: "Work-energy theorem and potential wells.",
    },
    {
      id: "rotation_torque",
      label: "Rotational Dynamics & Torque",
      subject: "Physics",
      mastery: 42,
      status: "deficit",
      prerequisites: ["phy-wpe", "phy-nlm", "skill_vec_kin"],
      dependencies: [],
      desc: "Angular momentum, rolling constraints, and moment of inertia. Learning deficit detected.",
    },
  ]

  const activeNodeData = dagNodes.find((n) => n.id === selectedNode) || dagNodes[4]

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <div>
        <div className="flex items-center gap-2">
          <h1 className="text-3xl font-extrabold text-white tracking-tight">
            DAG Knowledge Space & Diagnostic Telemetry
          </h1>
          <Badge variant="glow">BKT + IRT Engine</Badge>
        </div>
        <p className="text-sm text-slate-400 mt-1">
          Unlike linear gradebooks, Studify maps concept dependencies in a Directed Acyclic Graph. Click any node to trace prerequisite chains backward.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <Card className="lg:col-span-2 border-slate-800 bg-slate-900/70 p-6 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <GitFork className="w-5 h-5 text-emerald-400" />
              <CardTitle className="text-lg">Interactive DAG Dependency Chain</CardTitle>
            </div>
            <div className="flex gap-2 text-xs">
              <span className="flex items-center gap-1 text-emerald-400">
                <span className="h-2 w-2 rounded-full bg-emerald-500"></span> Mastered (&gt;75%)
              </span>
              <span className="flex items-center gap-1 text-teal-300">
                <span className="h-2 w-2 rounded-full bg-teal-400"></span> In Progress
              </span>
              <span className="flex items-center gap-1 text-rose-400">
                <span className="h-2 w-2 rounded-full bg-rose-500"></span> Deficit (&lt;60%)
              </span>
            </div>
          </div>

          <div className="relative p-6 rounded-2xl bg-slate-950/80 border border-slate-800 min-h-[320px] flex flex-col justify-around gap-4">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {dagNodes.slice(0, 2).map((node) => (
                <button
                  key={node.id}
                  onClick={() => setSelectedNode(node.id)}
                  className={`p-3.5 rounded-xl border text-left transition-all cursor-pointer ${
                    selectedNode === node.id
                      ? "ring-2 ring-emerald-500 border-emerald-500 bg-slate-900"
                      : "border-slate-800 bg-slate-900/60 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <Badge variant="default" className="text-[10px] py-0">Root Prereq</Badge>
                    <span className="font-mono text-xs font-semibold text-emerald-400">{node.mastery}%</span>
                  </div>
                  <h4 className="text-xs font-bold text-white line-clamp-1">{node.label}</h4>
                  <p className="text-[10px] text-slate-400 mt-1">{node.subject}</p>
                </button>
              ))}
            </div>

            <div className="flex justify-center text-slate-600">
              <span className="font-mono text-xs text-emerald-500/80">↓ Topological Dependencies Flow ↓</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {dagNodes.slice(2, 4).map((node) => (
                <button
                  key={node.id}
                  onClick={() => setSelectedNode(node.id)}
                  className={`p-3.5 rounded-xl border text-left transition-all cursor-pointer ${
                    selectedNode === node.id
                      ? "ring-2 ring-emerald-500 border-emerald-500 bg-slate-900"
                      : "border-slate-800 bg-slate-900/60 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <Badge variant="secondary" className="text-[10px] py-0">Intermediate Node</Badge>
                    <span className="font-mono text-xs font-semibold text-teal-300">{node.mastery}%</span>
                  </div>
                  <h4 className="text-xs font-bold text-white line-clamp-1">{node.label}</h4>
                  <p className="text-[10px] text-slate-400 mt-1">{node.subject}</p>
                </button>
              ))}
            </div>

            <div className="flex justify-center text-slate-600">
              <span className="font-mono text-xs text-amber-500/80">↓ Deep Prerequisite Convergence ↓</span>
            </div>

            <div>
              {dagNodes.slice(4).map((node) => (
                <button
                  key={node.id}
                  onClick={() => setSelectedNode(node.id)}
                  className={`w-full p-4 rounded-xl border text-left transition-all cursor-pointer ${
                    selectedNode === node.id
                      ? "ring-2 ring-rose-500 border-rose-500 bg-slate-900"
                      : "border-rose-500/30 bg-rose-950/10 hover:border-rose-500/50"
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <div className="flex items-center gap-2">
                      <Badge variant="destructive" className="text-[10px] py-0">Deficit Flagged</Badge>
                      <span className="text-xs text-rose-300 font-medium">Auto-Triggered Prerequisite Backtrack</span>
                    </div>
                    <span className="font-mono text-xs font-bold text-rose-400">{node.mastery}%</span>
                  </div>
                  <h4 className="text-sm font-bold text-white">{node.label}</h4>
                  <p className="text-xs text-slate-400 mt-1">{node.desc}</p>
                </button>
              ))}
            </div>
          </div>
        </Card>

        <div className="space-y-6">
          <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-4">
            <CardHeader className="p-0">
              <div className="flex items-center justify-between">
                <Badge variant="glow">Node Telemetry</Badge>
                <span className="font-mono text-xs text-slate-400">{activeNodeData.id}</span>
              </div>
              <CardTitle className="text-lg mt-2 text-white">{activeNodeData.label}</CardTitle>
              <CardDescription>{activeNodeData.desc}</CardDescription>
            </CardHeader>
            <CardContent className="p-0 space-y-4 text-xs">
              <div className="space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-400">Mastery Probability P(L):</span>
                  <span className="font-mono font-bold text-emerald-400">{activeNodeData.mastery}%</span>
                </div>
                <Progress value={activeNodeData.mastery} />
              </div>

              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2 font-mono">
                <div className="flex justify-between text-slate-400">
                  <span>Initial Knowledge P(L₀):</span>
                  <span className="text-slate-200">0.50</span>
                </div>
                <div className="flex justify-between text-slate-400">
                  <span>Transit / Learn Rate P(T):</span>
                  <span className="text-slate-200">0.15</span>
                </div>
                <div className="flex justify-between text-slate-400">
                  <span>Pseudo-Guess P(G):</span>
                  <span className="text-slate-200">0.20</span>
                </div>
                <div className="flex justify-between text-slate-400">
                  <span>Careless Slip P(S):</span>
                  <span className="text-slate-200">0.10</span>
                </div>
              </div>

              <div className="pt-2">
                <span className="font-semibold text-slate-300 block mb-1">Prerequisite In-Edges:</span>
                {activeNodeData.prerequisites.length === 0 ? (
                  <span className="text-slate-500 italic">No prerequisites (Fundamental Root)</span>
                ) : (
                  <div className="flex flex-wrap gap-1">
                    {activeNodeData.prerequisites.map((p) => (
                      <Badge key={p} variant="outline" className="text-[10px] font-mono">
                        {p}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          <Card className="border-slate-800 bg-slate-900/80 p-5 space-y-3">
            <div className="flex items-center gap-2 text-emerald-400">
              <ShieldCheck className="w-4 h-4" />
              <CardTitle className="text-sm font-semibold">RSBVP Innovation Note</CardTitle>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              By separating diagnosis (DAG + BKT) from scheduling (Genetic Knapsack) and answer grading (ANN), the system guarantees deterministic, explainable results suitable for high-stakes exam preparation.
            </p>
          </Card>
        </div>
      </div>
    </div>
  )
}
