import React, { useState, useEffect } from "react"
import { useApp } from "@/context/AppContext"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { Badge } from "@/components/ui/badge"
import { RefreshCw, Zap, CheckCircle2, AlertCircle } from "lucide-react"

export function RecalibrateModal({ open, onOpenChange }) {
  const { profile, recalculateSchedule, isBusy } = useApp()
  const [fromDayIndex, setFromDayIndex] = useState(1)
  const [hoursPerDay, setHoursPerDay] = useState(profile?.availability?.default_daily_hours || 6)
  const [success, setSuccess] = useState(false)
  const [errMsg, setErrMsg] = useState(null)

  useEffect(() => {
    setHoursPerDay(profile?.availability?.default_daily_hours || 6)
  }, [profile])

  const handleRecalibrate = async () => {
    setErrMsg(null)
    try {
      await recalculateSchedule({
        current_day_index: fromDayIndex,
        daily_hours: hoursPerDay,
        triggering_event: "AVAILABILITY_AND_REALLOCATION",
      })
      setSuccess(true)
      setTimeout(() => {
        setSuccess(false)
        onOpenChange(false)
      }, 900)
    } catch (err) {
      setErrMsg(err.message || "Failed to recalculate schedule.")
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent onClose={() => onOpenChange(false)} className="max-w-md w-[95vw]">
        <DialogHeader>
          <div className="flex items-center gap-2 text-emerald-400 mb-1">
            <RefreshCw className={`w-5 h-5 ${isBusy ? "animate-spin" : ""}`} />
            <span className="text-xs uppercase font-mono tracking-wider font-semibold">
              C++ Event-Driven Recalibration
            </span>
          </div>
          <DialogTitle>Recalculate Future Schedule</DialogTitle>
          <DialogDescription>
            Updates future uncompleted sessions via the C++ two-stage optimizer while keeping all completed historical sessions immutable.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-5 py-2">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-300">Recalculate Starting From Day:</span>
              <Badge variant="warning">Day {fromDayIndex + 1}</Badge>
            </div>
            <Slider
              min={0}
              max={Math.max(1, (profile?.availability?.planning_days || 30) - 1)}
              step={1}
              value={fromDayIndex}
              onChange={(e) => setFromDayIndex(Number(e.target.value))}
            />
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-300">Revised Daily Capacity:</span>
              <Badge variant="default">{hoursPerDay} Hours / Day</Badge>
            </div>
            <Slider
              min={1}
              max={12}
              step={0.5}
              value={hoursPerDay}
              onChange={(e) => setHoursPerDay(Number(e.target.value))}
            />
          </div>

          {errMsg && (
            <div className="p-3 rounded-lg bg-rose-950/50 border border-rose-500/40 text-xs text-rose-300 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{errMsg}</span>
            </div>
          )}
        </div>

        <DialogFooter>
          {success ? (
            <div className="flex items-center gap-2 text-emerald-400 font-semibold text-sm w-full justify-center py-2">
              <CheckCircle2 className="w-5 h-5" />
              <span>Future Schedule Recalculated!</span>
            </div>
          ) : (
            <div className="flex gap-2 w-full justify-end">
              <Button variant="ghost" onClick={() => onOpenChange(false)}>
                Cancel
              </Button>
              <Button
                variant="glow"
                disabled={isBusy}
                onClick={handleRecalibrate}
                className="gap-2"
              >
                <Zap className="w-4 h-4 fill-slate-950" />
                {isBusy ? "Recalculating..." : "Recalculate Now"}
              </Button>
            </div>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
