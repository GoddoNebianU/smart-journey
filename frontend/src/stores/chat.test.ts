import { describe, it, expect } from "vitest"
import { useChatStore } from "./chat"

describe("useChatStore", () => {
  it("starts with empty messages", () => {
    const s = useChatStore.getState()
    expect(s.messages).toEqual([])
    expect(s.isLoading).toBe(false)
    expect(s.wsConnected).toBe(false)
  })

  it("addMessage appends to messages", () => {
    useChatStore.getState().addMessage({ type: "user", content: "hello" })
    const msgs = useChatStore.getState().messages
    expect(msgs).toHaveLength(1)
    const [first] = msgs
    expect(first?.content).toBe("hello")
    expect(first?.type).toBe("user")
    expect(first?.id).toBeDefined()
  })

  it("setIsLoading updates isLoading", () => {
    useChatStore.getState().setIsLoading(true)
    expect(useChatStore.getState().isLoading).toBe(true)
    useChatStore.getState().setIsLoading(false)
    expect(useChatStore.getState().isLoading).toBe(false)
  })

  it("clearMessages resets messages", () => {
    useChatStore.getState().addMessage({ type: "user", content: "hi" })
    useChatStore.getState().clearMessages()
    expect(useChatStore.getState().messages).toEqual([])
  })

  it("setWsConnected tracks connection state", () => {
    useChatStore.getState().setWsConnected(true)
    expect(useChatStore.getState().wsConnected).toBe(true)
    useChatStore.getState().setWsConnected(false)
    expect(useChatStore.getState().wsConnected).toBe(false)
  })
})
