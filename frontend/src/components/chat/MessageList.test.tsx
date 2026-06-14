import { describe, it, expect, beforeEach } from "vitest"
import { render, screen } from "@testing-library/react"
import "@testing-library/jest-dom"
import { MessageList } from "./MessageList"
import { useScenicAreaStore } from "@/stores/scenicArea"
import type { ChatMessage } from "@/types"

describe("MessageList", () => {
  beforeEach(() => {
    useScenicAreaStore.setState({
      scenicAreaId: "lingshan",
      scenicAreas: [
        { id: "lingshan", name: "灵山胜境", description: "", attraction_count: 0 },
      ],
    })
  })

  it("renders welcome empty state with current scenic area name when no messages", () => {
    render(<MessageList messages={[]} isLoading={false} />)
    expect(
      screen.getByText("你好！我是灵山胜境的AI导览助手，请问有什么可以帮您的？")
    ).toBeInTheDocument()
  })

  it("falls back to default '景区' name when current area is not found", () => {
    useScenicAreaStore.setState({ scenicAreaId: "unknown", scenicAreas: [] })
    render(<MessageList messages={[]} isLoading={false} />)
    expect(
      screen.getByText("你好！我是景区的AI导览助手，请问有什么可以帮您的？")
    ).toBeInTheDocument()
  })

  it("renders multiple user/assistant messages as bubbles", () => {
    const messages: ChatMessage[] = [
      { id: "m1", type: "user", content: "你好", timestamp: 1 },
      { id: "m2", type: "assistant", content: "您好，请问需要什么帮助？", timestamp: 2 },
      { id: "m3", type: "user", content: "求路线推荐", timestamp: 3 },
    ]
    render(<MessageList messages={messages} isLoading={false} />)
    expect(screen.getByText("你好")).toBeInTheDocument()
    expect(screen.getByText("您好，请问需要什么帮助？")).toBeInTheDocument()
    expect(screen.getByText("求路线推荐")).toBeInTheDocument()
  })

  it("does not render any MessageBubble when messages is empty and not loading", () => {
    const { container } = render(<MessageList messages={[]} isLoading={false} />)
    // MessageBubble user 容器使用 .bg-primary；assistant 容器使用 .bg-muted
    expect(container.querySelector(".bg-primary")).toBeNull()
    expect(container.querySelector(".bg-muted")).toBeNull()
  })

  it("renders typing loading indicator when isLoading is true", () => {
    const { container } = render(<MessageList messages={[]} isLoading={true} />)
    expect(container.querySelector(".animate-pulse")).toBeInTheDocument()
  })

  it("does not render loading indicator when isLoading is false", () => {
    const { container } = render(<MessageList messages={[]} isLoading={false} />)
    expect(container.querySelector(".animate-pulse")).toBeNull()
  })

  it("renders both loading indicator and messages when loading alongside messages", () => {
    const messages: ChatMessage[] = [
      { id: "m1", type: "user", content: "你好", timestamp: 1 },
    ]
    const { container } = render(
      <MessageList messages={messages} isLoading={true} />
    )
    expect(screen.getByText("你好")).toBeInTheDocument()
    expect(container.querySelector(".animate-pulse")).toBeInTheDocument()
  })
})
