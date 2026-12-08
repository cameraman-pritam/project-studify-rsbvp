import React from "react"
import { cn } from "@/lib/utils"

export const Select = React.forwardRef(({ className, children, ...props }, ref) => {
  return (
    <select
      ref={ref}
      className={cn(
        "block h-10 w-full min-w-0 max-w-full truncate overflow-hidden text-ellipsis rounded-lg border border-slate-700 bg-slate-900/90 px-3 py-2 text-sm text-slate-100 shadow-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500 disabled:cursor-not-allowed disabled:opacity-50",
        className
      )}
      {...props}
    >
      {children}
    </select>
  )
})
Select.displayName = "Select"
