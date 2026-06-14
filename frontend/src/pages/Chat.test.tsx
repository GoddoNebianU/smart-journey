import { describe, it, expect, beforeEach, vi } from "vitest"
import { render, screen, fireEvent } from "@testing-library/react"
import "@testing-library/jest-dom"
import { MemoryRouter } from "react-router-dom"
import { useScenicAreaStore } from "@/stores/scenicArea"
import { useChatStore } from "@/stores/chat"

// useChatSocket 会建立真实 WebSocket，必须 mock 出可控的 send* 函数
const sendTextMock = vi.fn()
const sendAudioMock = vi.fn()
const sendPingMock = vi.fn()

vi.mock("@/hooks/useChatSocket", () => ({
  useChatSocket: () => ({
    sendText: sendTextMock,
    sendAudio: sendAudioMock,
    sendPing: sendPingMock,
  }),
}))

describe("Chat page", () => {
  beforeEach(async () => {
    sendTextMock.mockReset()
    sendAudioMock.mockReset()
    sendPingMock.mockReset()
    useScenicAreaStore.setState({
      scenicAreaId: "lingshan",
      scenicAreas: [
        { id: "lingshan", name: "灵山胜境", description: "", attraction_count: 0 },
      ],
    })
    useChatStore.setState({
      messages: [],
      isLoading: false,
      showHuman: false,
    })
  })

  async function renderChat() {
    const Chat = (await import("./Chat")).default
    return render(
      <MemoryRouter>
        <Chat />
      </MemoryRouter>
    )
  }

  it("renders loading message when no scenic area selected", async () => {
    useScenicAreaStore.setState({ scenicAreaId: null, scenicAreas: [] })
    await renderChat()
    expect(screen.getByText("正在加载景区信息...")).toBeInTheDocument()
  })

  it("renders welcome empty state with area name when no messages", async () => {
    await renderChat()
    expect(
      screen.getByText("你好！我是灵山胜境的AI导览助手，请问有什么可以帮您的？")
    ).toBeInTheDocument()
  })

  it("renders existing messages from chat store as bubbles", async () => {
    useChatStore.setState({
      messages: [
        { id: "m1", type: "user", content: "你好", timestamp: 1 },
        { id: "m2", type: "assistant", content: "您好", timestamp: 2 },
      ],
      isLoading: false,
      showHuman: false,
    })
    await renderChat()
    expect(screen.getByText("你好")).toBeInTheDocument()
    expect(screen.getByText("您好")).toBeInTheDocument()
  })

  it("renders chat input bar with placeholder and submit button", async () => {
    await renderChat()
    expect(screen.getByPlaceholderText("输入您的问题...")).toBeInTheDocument()
    expect(screen.getByText("发送")).toBeInTheDocument()
  })

  it("renders DigitalHuman background placeholder text", async () => {
    await renderChat()
    expect(screen.getByText("数字人")).toBeInTheDocument()
  })

  it("sends text through ChatInputBar via useChatSocket.sendText", async () => {
    await renderChat()
    const input = screen.getByPlaceholderText("输入您的问题...")
    const form = screen.getByText("发送").closest("form")!
    fireEvent.change(input, { target: { value: "推荐路线" } })
    fireEvent.submit(form)
    expect(sendTextMock).toHaveBeenCalledTimes(1)
    expect(sendTextMock).toHaveBeenCalledWith("推荐路线")
  })

  it("hides MessageList and shows immersion placeholder area when showHuman is true", async () => {
    useChatStore.setState({ showHuman: true, messages: [], isLoading: false })
    await renderChat()
    // MessageList 不渲染 → 欢迎语不存在
    expect(
      screen.queryByText("你好！我是灵山胜境的AI导览助手，请问有什么可以帮您的？")
    ).toBeNull()
    // DigitalHuman 仍然渲染（仅透明度变化）
    expect(screen.getByText("数字人")).toBeInTheDocument()
    // 输入栏始终渲染
    expect(screen.getByPlaceholderText("输入您的问题...")).toBeInTheDocument()
  })

  it("toggles MessageList visibility when showHuman changes between renders", async () => {
    const { rerender } = await renderChat()
    expect(
      screen.getByText("你好！我是灵山胜境的AI导览助手，请问有什么可以帮您的？")
    ).toBeInTheDocument()

    useChatStore.setState({ showHuman: true })
    const Chat = (await import("./Chat")).default
    rerender(
      <MemoryRouter>
        <Chat />
      </MemoryRouter>
    )
    expect(
      screen.queryByText("你好！我是灵山胜境的AI导览助手，请问有什么可以帮您的？")
    ).toBeNull()
  })
})
