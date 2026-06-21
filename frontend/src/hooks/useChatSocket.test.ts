import { describe, test, expect, beforeEach, afterEach, vi } from "vitest"
import { renderHook, act } from "@testing-library/react"
import { useChatSocket } from "./useChatSocket"
import { useChatStore } from "@/stores/chat"

// ============================================================
// Mock WebSocket 构造函数 — 用于模拟浏览器 WebSocket
// ============================================================

interface MockWebSocketCtor {
  new (url: string): MockWebSocket
  CONNECTING: 0
  OPEN: 1
  CLOSING: 2
  CLOSED: 3
}

class MockWebSocket {
  static instances: MockWebSocket[] = []
  static readonly CONNECTING = 0 as const
  static readonly OPEN = 1 as const
  static readonly CLOSING = 2 as const
  static readonly CLOSED = 3 as const

  // 实例常量（兼容 hook 内部对 WebSocket.CONNECTING 的引用）
  readonly CONNECTING = 0 as const
  readonly OPEN = 1 as const
  readonly CLOSING = 2 as const
  readonly CLOSED = 3 as const

  readyState: number = MockWebSocket.CONNECTING
  url: string
  onopen: ((ev: Event) => void) | null = null
  onmessage: ((ev: MessageEvent) => void) | null = null
  onclose: ((ev: CloseEvent) => void) | null = null
  onerror: ((ev: Event) => void) | null = null
  send = vi.fn<(data: string | ArrayBufferLike) => void>()
  close = vi.fn()

  constructor(url: string) {
    this.url = url
    MockWebSocket.instances.push(this)
  }
}

// 构造函数需要作为类自身属性被访问（WebSocket.CONNECTING 等）
const MockWebSocketCtor = MockWebSocket as unknown as MockWebSocketCtor & {
  instances: MockWebSocket[]
}

describe("useChatSocket", () => {
  beforeEach(() => {
    MockWebSocket.instances = []
    vi.stubGlobal("WebSocket", MockWebSocketCtor)
    // 重置 chat store 到初始状态
    useChatStore.setState({
      messages: [],
      isLoading: false,
      isRecording: false,
      isPlaying: false,
      frameQueue: [],
      capabilities: { asr: false, tts: false, avatar: false },
      wsConnected: false,
      showHuman: false,
    })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    vi.useRealTimers()
  })

  /** 获取最近一次创建的 MockWebSocket 实例 */
  function lastWs(): MockWebSocket {
    return wsAt(-1)
  }

  function wsAt(idx: number): MockWebSocket {
    const list = MockWebSocket.instances
    const ws = list.at(idx)
    if (!ws) throw new Error(`No MockWebSocket instance at index ${idx}`)
    return ws
  }

  /** 构造一条 MessageEvent */
  function msgEvent(data: string): MessageEvent {
    return new MessageEvent("message", { data })
  }

  test("连接成功后收到 connected 消息更新 capabilities", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    // 模拟连接建立
    act(() => {
      ws.readyState = MockWebSocket.OPEN
      ws.onopen?.(new Event("open"))
    })
    expect(useChatStore.getState().wsConnected).toBe(true)

    // 模拟收到 connected 握手消息
    act(() => {
      ws.onmessage?.(
        msgEvent(
          JSON.stringify({
            type: "connected",
            capabilities: {
              asr_available: true,
              tts_available: false,
              avatar_active: true,
            },
          }),
        ),
      )
    })

    expect(useChatStore.getState().capabilities).toEqual({
      asr: true,
      tts: false,
      avatar: true,
    })
  })

  test("sendText 发送文本消息", () => {
    const { result } = renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    act(() => {
      result.current.sendText("你好灵山")
    })

    // WebSocket.send 被调用并携带 {type:"text", content:"..."}
    expect(ws.send).toHaveBeenCalledWith(
      JSON.stringify({ type: "text", content: "你好灵山" }),
    )

    // 同时 chat store 应该新增一条 user 消息并进入 loading
    const state = useChatStore.getState()
    expect(state.messages).toHaveLength(1)
    const [firstMsg] = state.messages
    expect(firstMsg?.type).toBe("user")
    expect(firstMsg?.content).toBe("你好灵山")
    expect(state.isLoading).toBe(true)
  })

  test("sendAudio 发送音频 ArrayBuffer", () => {
    const { result } = renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()
    const buffer = new ArrayBuffer(16)

    act(() => {
      result.current.sendAudio(buffer)
    })

    expect(ws.send).toHaveBeenCalledWith(buffer)
  })

  test("sendPing 发送心跳", () => {
    const { result } = renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    act(() => {
      result.current.sendPing()
    })

    expect(ws.send).toHaveBeenCalledWith(JSON.stringify({ type: "ping" }))
  })

  test("收到 message 类型更新消息列表", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()
    useChatStore.getState().setIsLoading(true)

    act(() => {
      ws.onmessage?.(
        msgEvent(
          JSON.stringify({
            type: "message",
            full_text: "欢迎来到灵山胜境",
            audio_url: "https://cdn.example.com/a.mp3",
          }),
        ),
      )
    })

    const msgs = useChatStore.getState().messages
    expect(msgs).toHaveLength(1)
    const [msg] = msgs
    expect(msg?.type).toBe("assistant")
    expect(msg?.content).toBe("欢迎来到灵山胜境")
    expect(msg?.audioUrl).toBe("https://cdn.example.com/a.mp3")
    // 收到消息后 loading 应被关闭
    expect(useChatStore.getState().isLoading).toBe(false)
  })

  test("收到 video_frame 类型将帧加入队列", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    act(() => {
      ws.onmessage?.(
        msgEvent(JSON.stringify({ type: "video_frame", data: "base64-frame-data" })),
      )
    })

    expect(useChatStore.getState().frameQueue).toContain("base64-frame-data")
  })

  test("收到 pong 心跳响应不崩溃", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    expect(() => {
      act(() => {
        ws.onmessage?.(msgEvent(JSON.stringify({ type: "pong" })))
      })
    }).not.toThrow()
  })

  test("收到 system 类型不崩溃", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    expect(() => {
      act(() => {
        ws.onmessage?.(msgEvent(JSON.stringify({ type: "system", content: "x" })))
      })
    }).not.toThrow()
  })

  test("连接断开后触发重连（指数退避首次 1s）", () => {
    vi.useFakeTimers()
    renderHook(() => useChatSocket("lingshan"))
    expect(MockWebSocket.instances).toHaveLength(1)
    const ws = wsAt(0)

    act(() => {
      ws.onclose?.(new CloseEvent("close"))
    })
    expect(useChatStore.getState().wsConnected).toBe(false)
    expect(MockWebSocket.instances).toHaveLength(1)

    act(() => {
      vi.advanceTimersByTime(1000)
    })
    expect(MockWebSocket.instances).toHaveLength(2)
    expect(wsAt(1).url).toBe(ws.url)
  })

  test("多次断开时退避时间指数增长", () => {
    vi.useFakeTimers()
    renderHook(() => useChatSocket("lingshan"))
    const ws = wsAt(0)

    act(() => ws.onclose?.(new CloseEvent("close")))
    act(() => vi.advanceTimersByTime(1000))
    expect(MockWebSocket.instances).toHaveLength(2)

    const ws2 = wsAt(1)
    act(() => {
      ws2.readyState = MockWebSocket.OPEN
    })
    act(() => ws2.onclose?.(new CloseEvent("close")))
    act(() => vi.advanceTimersByTime(1999))
    expect(MockWebSocket.instances).toHaveLength(2)
    act(() => vi.advanceTimersByTime(1))
    expect(MockWebSocket.instances).toHaveLength(3)

    const ws3 = wsAt(2)
    act(() => {
      ws3.readyState = MockWebSocket.OPEN
    })
    act(() => ws3.onclose?.(new CloseEvent("close")))
    act(() => vi.advanceTimersByTime(3999))
    expect(MockWebSocket.instances).toHaveLength(3)
    act(() => vi.advanceTimersByTime(1))
    expect(MockWebSocket.instances).toHaveLength(4)
  })

  test("连接成功后退避计数重置为 1s", () => {
    vi.useFakeTimers()
    renderHook(() => useChatSocket("lingshan"))
    const ws = wsAt(0)

    act(() => ws.onclose?.(new CloseEvent("close")))
    act(() => vi.advanceTimersByTime(1000))
    expect(MockWebSocket.instances).toHaveLength(2)

    const ws2 = wsAt(1)
    act(() => {
      ws2.readyState = MockWebSocket.OPEN
      ws2.onopen?.(new Event("open"))
    })

    act(() => ws2.onclose?.(new CloseEvent("close")))
    act(() => vi.advanceTimersByTime(1000))
    expect(MockWebSocket.instances).toHaveLength(3)
  })

  test("JSON.parse 解析失败时不抛错并忽略消息", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    expect(() => {
      act(() => {
        ws.onmessage?.(msgEvent("this is not valid json{"))
      })
    }).not.toThrow()

    expect(useChatStore.getState().messages).toHaveLength(0)
    expect(useChatStore.getState().capabilities).toEqual({
      asr: false,
      tts: false,
      avatar: false,
    })
  })

  test("onerror 触发 close 关闭连接", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    act(() => {
      ws.onerror?.(new Event("error"))
    })

    expect(ws.close).toHaveBeenCalled()
  })

  test("scenicAreaId 用于构造 WebSocket URL", () => {
    renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()
    expect(ws.url).toContain("/ws/chat")
    expect(ws.url).toContain("scenic_area_id=lingshan")
  })

  test("卸载时关闭 WebSocket 并清理重连定时器", () => {
    const { unmount } = renderHook(() => useChatSocket("lingshan"))
    const ws = lastWs()

    unmount()

    // 清理时应关闭 WebSocket
    expect(ws.close).toHaveBeenCalled()
    // instances 数量不应因为卸载而新增
    expect(MockWebSocket.instances).toHaveLength(1)
  })
})
