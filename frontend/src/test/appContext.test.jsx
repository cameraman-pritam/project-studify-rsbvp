import React from "react"
import { describe, it, expect } from "vitest"
import { render, screen, act } from "@testing-library/react"
import { AppProvider, useApp } from "@/context/AppContext"

function TestConsumer() {
  const { profile, timeline, markTaskToggle, simulateMissedDay } = useApp()
  const firstDay = timeline.timelineDays[0]
  const firstTask = firstDay.tasks[0]

  return (
    <div>
      <span data-testid="student-name">{profile.name}</span>
      <span data-testid="target-exam">{profile.targetExam}</span>
      <span data-testid="task-status">
        {firstTask ? (firstTask.completed ? "done" : "pending") : "no-tasks"}
      </span>
      <button
        data-testid="toggle-task-btn"
        onClick={() => firstTask && markTaskToggle(firstDay.dayNumber, firstTask.id)}
      >
        Toggle
      </button>
      <button
        data-testid="simulate-missed-btn"
        onClick={() => simulateMissedDay(1)}
      >
        Miss Day
      </button>
      <span data-testid="calibration-version">{timeline.calibrationVersion || 1}</span>
    </div>
  )
}

describe("AppContext State Machine", () => {
  it("provides student profile and allows task completion toggle", async () => {
    render(
      <AppProvider>
        <TestConsumer />
      </AppProvider>
    )

    expect(screen.getByTestId("student-name")).toHaveTextContent("Aarav Sharma")
    expect(screen.getByTestId("target-exam")).toHaveTextContent("jee")

    const toggleBtn = screen.getByTestId("toggle-task-btn")
    const initialStatus = screen.getByTestId("task-status").textContent

    act(() => {
      toggleBtn.click()
    })

    const newStatus = screen.getByTestId("task-status").textContent
    expect(newStatus).not.toBe(initialStatus)
  })

  it("increments calibration version on simulate missed day", () => {
    render(
      <AppProvider>
        <TestConsumer />
      </AppProvider>
    )

    const initialVersion = Number(screen.getByTestId("calibration-version").textContent)
    const missBtn = screen.getByTestId("simulate-missed-btn")

    act(() => {
      missBtn.click()
    })

    const newVersion = Number(screen.getByTestId("calibration-version").textContent)
    expect(newVersion).toBeGreaterThan(initialVersion)
  })
})
