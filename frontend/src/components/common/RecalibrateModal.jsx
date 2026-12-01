import React, { useState } from "react"
import { useApp } from "@/context/AppContext"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import { RefreshCw, Zap, AlertTriangle, CheckCircle2 } from "lucide-react"

export function RecalibrateModal({ open, onOpenChange }) {
  const { timeline, simulateMissedDay, profile, updateProfile } = useApp()
  const [missedDaysCount, setMissedDaysCount] = useState(1)
  const [hoursPerDay, setHoursPerDay] = useState(profile.dailyHoursTarget || 6)
  const [isProcessing, setIsProcessing] = useState(false)
  const [success, setSuccess] = useState(false)

  const handleRecalibrate = () => {
    setIsProcessing(true)
    setTimeout(() => {
      simulateMissedDay(missedDaysCount)
      if (hoursPerDay !== profile.dailyHoursTarget) {
        updateProfile({ dailyHoursTarget: hoursPerDay })
      }
      setIsProcessing(false)
      setSuccess(true)
      setTimeout(() => {
        setSuccess(false)
        onOpenChange(false)
      }, 1200)
    }, 600)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent onClose={() => onOpenChange(false)} className="max-w-md">
        <DialogHeader>
          <div className="flex items-center gap-2 text-emerald-400 mb-1">
            <RefreshCw className={`w-5 h-5 ${isProcessing ? "animate-spin" : ""}`} />
            <span className="text-xs uppercase font-mono tracking-wider font-semibold">
              Genetic Schedule Remapper
            </span>
          </div>
          <DialogTitle>Recalibrate Study Timeline</DialogTitle>
          <DialogDescription>
            Fell behind, skipped study days, or need to adapt your pace? The local optimization engine redistributes incomplete micro-tasks without causing cognitive overload.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6 py-2">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-300">Uncompleted or Skipped Days:</span>
              <Badge variant="warning">{missedDaysCount} Day{missedDaysCount > 1 ? "s" : ""}</Badge>
            </div>
            <Slider
              min={1}
              max={14}
              step={1}
              value={missedDaysCount}
              onChange={(e) => setMissedDaysCount(Number(e.target.value))}
            />
            <p className="text-xs text-slate-500">
              Tasks from the last {missedDaysCount} day{missedDaysCount > 1 ? "s" : ""} will be dynamically blended into upcoming focus slots.
            </p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-300">Revised Target Hours/Day:</span>
              <Badge variant="default">{hoursPerDay} Hours/Day</Badge>
            </div>
            <Slider
              min={2}
              max={12}
              step={1}
              value={hoursPerDay}
              onChange={(e) => setHoursPerDay(Number(e.target.value))}
            />
            <div className="flex justify-between text-[11px] text-slate-500 font-mono">
              <span>Light (2h)</span>
              <span>Balanced (6h)</span>
              <span>Intensive (12h)</span>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 text-xs space-y-1.5">
            <div className="flex items-center gap-1.5 text-slate-300 font-semibold">
              <Zap className="w-3.5 h-3.5 text-emerald-400" />
              <span>Optimization Safeguards:</span>
            </div>
            <ul className="text-slate-400 space-y-1 pl-5 list-disc">
              <li>Prerequisite DAG topological ordering is strictly preserved.</li>
              <li>Cognitive rest days remain protected from task overcrowding.</li>
              <li>Estimated syllabus completion stays aligned with target year {profile.targetYear}.</li>
            </ul>
          </div>
        </div>

        <DialogFooter>
          {success ? (
            <div className="flex items-center gap-2 text-emerald-400 font-semibold text-sm w-full justify-center py-2">
              <CheckCircle2 className="w-5 h-5" />
              <span>Timeline Successfully Recalibrated!</span>
            </div>
          ) : (
            <div className="flex gap-2 w-full justify-end">
              <Button variant="ghost" onClick={() => onOpenChange(false)}>
                Cancel
              </Button>
              <Button
                variant="glow"
                disabled={isProcessing}
                onClick={handleRecalibrate}
                className="gap-2"
              >
                {isProcessing ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    Calculating Remap...
                  </>
                ) : (
                  <>
                    <Zap className="w-4 h-4 fill-slate-950" />
                    Apply Dynamic Recalibration
                  </>
                )}
              </Button>
            </div>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
