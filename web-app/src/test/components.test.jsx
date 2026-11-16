import React from "react"
import { describe, it, expect } from "vitest"
import { render, screen } from "@testing-library/react"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"

describe("UI primitives (shadcn-compatible)", () => {
  it("renders Button with custom variants", () => {
    render(<Button variant="glow">Launch Studify</Button>)
    const button = screen.getByRole("button", { name: /launch studify/i })
    expect(button).toBeInTheDocument()
    expect(button.className).toContain("shadow-")
  })

  it("renders Badge with emerald tint", () => {
    render(<Badge variant="glow">RSBVP '26</Badge>)
    const badge = screen.getByText("RSBVP '26")
    expect(badge).toBeInTheDocument()
    expect(badge.className).toContain("emerald")
  })

  it("renders Card container with content", () => {
    render(
      <Card>
        <CardHeader>
          <CardTitle>Physics Module</CardTitle>
        </CardHeader>
        <CardContent>Kinematics & Dynamics</CardContent>
      </Card>
    )
    expect(screen.getByText("Physics Module")).toBeInTheDocument()
    expect(screen.getByText("Kinematics & Dynamics")).toBeInTheDocument()
  })

  it("renders Progress bar properly", () => {
    const { container } = render(<Progress value={65} />)
    const progressBar = container.querySelector(".bg-gradient-to-r")
    expect(progressBar).toBeInTheDocument()
  })
})
