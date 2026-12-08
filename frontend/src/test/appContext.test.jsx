import React from "react"
import { describe, it, expect, vi, beforeEach } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import { AppProvider, useApp, resolveSyllabusIdFromProfile } from "@/context/AppContext"

function TestConsumer() {
  const {
    firebaseUser,
    backendStatus,
    annStatus,
    syllabi,
    availableTests,
    configStatus,
    isLoading,
  } = useApp()
  return (
    <div>
      <span data-testid="loading">{isLoading ? "yes" : "no"}</span>
      <span data-testid="connected">{backendStatus.connected ? "yes" : "no"}</span>
      <span data-testid="ann-ready">{annStatus.ready ? "yes" : "no"}</span>
      <span data-testid="syllabi-count">{syllabi.length}</span>
      <span data-testid="available-tests">{availableTests.length}</span>
      <span data-testid="auth-user">{firebaseUser ? "signed-in" : "guest"}</span>
      <span data-testid="firebase-configured">{configStatus.firebase ? "yes" : "no"}</span>
    </div>
  )
}

describe("AppContext & Hybrid Architecture Integration", () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it("maps board_stream & grade_class to canonical syllabus ids", () => {
    expect(resolveSyllabusIdFromProfile({ board_stream: "JEE", grade_class: "12" })).toBe("jee")
    expect(resolveSyllabusIdFromProfile({ board_stream: "NEET", grade_class: "11" })).toBe("neet")
    expect(resolveSyllabusIdFromProfile({ board_stream: "CBSE", grade_class: "10" })).toBe("class-10")
  })

  it("initializes Crow C++ compute status and syllabi in guest mode cleanly", async () => {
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
            syllabi_loaded: 6,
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
          json: async () => ({
            syllabi: [
              { id: "jee", name: "JEE Main", concept_count: 18 },
              { id: "neet", name: "NEET UG", concept_count: 15 },
            ],
          }),
        })
      }
      return Promise.reject(new Error(`Unexpected fetch URL: ${u}`))
    })

    render(
      <AppProvider>
        <TestConsumer />
      </AppProvider>
    )

    await waitFor(() => {
      expect(screen.getByTestId("loading").textContent).toBe("no")
    })

    expect(screen.getByTestId("connected").textContent).toBe("yes")
    expect(screen.getByTestId("ann-ready").textContent).toBe("yes")
    expect(screen.getByTestId("syllabi-count").textContent).toBe("2")
    expect(screen.getByTestId("available-tests").textContent).toBe("0")
    expect(screen.getByTestId("auth-user").textContent).toBe("guest")
  })
})
