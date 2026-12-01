import React from "react"
import { Link } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { ArrowLeft, Compass } from "lucide-react"

export default function NotFoundPage() {
  return (
    <div className="min-h-[70vh] flex flex-col items-center justify-center p-8 text-center space-y-6">
      <div className="h-16 w-16 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
        <Compass className="w-8 h-8" />
      </div>
      <div className="space-y-2">
        <h1 className="text-4xl font-extrabold text-white">404 - Page Not Found</h1>
        <p className="text-slate-400 text-sm max-w-md mx-auto">
          The requested syllabus pathway or route does not exist in the Studify index.
        </p>
      </div>
      <Link to="/">
        <Button variant="glow" className="gap-2">
          <ArrowLeft className="w-4 h-4" />
          Back to Studify Home
        </Button>
      </Link>
    </div>
  )
}
