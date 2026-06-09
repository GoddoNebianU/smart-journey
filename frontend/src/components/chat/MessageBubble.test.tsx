import { render, screen } from "@testing-library/react"
import { MessageBubble } from "./MessageBubble"

describe("MessageBubble", () => {
  it("renders user message content", () => {
    render(<MessageBubble type="user" content="你好" />)
    expect(screen.getByText("你好")).toBeInTheDocument()
  })

  it("renders assistant message content", () => {
    render(<MessageBubble type="assistant" content="有什么可以帮助你的？" />)
    expect(screen.getByText("有什么可以帮助你的？")).toBeInTheDocument()
  })

  it("renders audio element when audioUrl is present", () => {
    const { container } = render(
      <MessageBubble type="assistant" content="回复" audioUrl="https://example.com/audio.mp3" />
    )
    const audio = container.querySelector("audio")
    expect(audio).toBeInTheDocument()
    expect(audio).toHaveAttribute("src", "https://example.com/audio.mp3")
  })

  it("does not render audio element when audioUrl is absent", () => {
    const { container } = render(<MessageBubble type="assistant" content="回复" />)
    expect(container.querySelector("audio")).toBeNull()
  })
})
