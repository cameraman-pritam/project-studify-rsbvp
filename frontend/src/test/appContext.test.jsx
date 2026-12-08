import React from "react"
import { describe, it, expect, vi, beforeEach } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import { AppProvider, useApp } from "@/context/AppContext"

function TestConsumer() {
  const { profile, backendStatus, schedule, isLoading } = useApp()
  return (
    <div>
      <span data-testid="loading">{isLoading ? "yes" : "no"}</span>
      <span data-testid="connected">{backendStatus.connected ? "yes" : "no"}</span>
      <span data-testid="student-name">{profile.name}</span>
      <span data-testid="schedule-version">{schedule?.version ?? "none"}</span>
    </div>
  )
}

describe("AppContext Backend Integration", () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it("loads profile and schedule from mocked Crow backend", async () => {
    globalThis.fetch = vi.fn((url) => {
      const u = String(url)
      if (u.endsWith("/health")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({
            status: "healthy",
            server_ready: true,
            ann_ready: true,
            scheduling_engine_ready: true,
            database_ready: true,
            syllabi_loaded: 64,
          }),
        })
      }
      if (u.endsWith("/answers/status")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ ready: true, model_version: "studify-asag-ann-v2.0" }),
        })
      }
      if (u.endsWith("/syllabi")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ syllabi: [{ id: "jee", name: "JEE", concept_count: 10 }] }),
        })
      }
      if (u.includes("/knowledge-state")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ concepts: [] }),
        })
      }
      if (u.includes("/progress")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ overall_mastery: 0.5, subjects: [] }),
        })
      }
      if (u.includes("/schedules/history")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ versions: [] }),
        })
      }
      if (u.includes("/schedules/current")) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({
            schedule_id: "sched-1",
            version: 3,
            days: [],
            feasibility: { is_feasible: true, feasibility_ratio: 1, shortfall_hours: 0 },
          }),
        })
      }
      return Promise.resolve({
        ok: true,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({
          student_id: "student-default",
          name: "Aarav Sharma",
          target_syllabus_id: "jee",
          availability: { planning_days: 30, default_daily_hours: 6 },
        }),
      })
    })

    render(
      <AppProvider>
        <TestConsumer />
      </AppProvider>
    )

    await waitFor(() => {
      expect(screen.getByTestId("loading")).toHaveTextContent("no")
    })
    expect(screen.getByTestId("connected")).toHaveTextContent("yes")
    expect(screen.getByTestId("student-name")).toHaveTextContent("Aarav Sharma")
    expect(screen.getByTestId("schedule-version")).toHaveTextContent("3")
  })
})
