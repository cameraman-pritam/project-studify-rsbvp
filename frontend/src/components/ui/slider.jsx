import React from "react"
import { cn } from "@/lib/utils"

export const Slider = React.forwardRef(({ className, min = 0, max = 100, step = 1, value, onChange, ...props }, ref) => {
  return (
    <input
      type="range"
      min={min}
      max={max}
      step={step}
      value={value}
      onChange={onChange}
      ref={ref}
      className={cn(
        "w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/50",
        className
      )}
      {...props}
    />
  )
})
Slider.displayName = "Slider"
