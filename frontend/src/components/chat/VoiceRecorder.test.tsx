import { render, screen, fireEvent, waitFor, act } from "@testing-library/react"
import { VoiceRecorder } from "./VoiceRecorder"
import "@testing-library/jest-dom"
import { vi, type MockInstance } from "vitest"

type MockedMediaRecorder = Partial<MediaRecorder> &
  Pick<MediaRecorder, "start" | "stop">
type OnRecorded = (audioData: ArrayBuffer) => void
type MockFn<T extends (...args: never[]) => unknown> = ReturnType<typeof vi.fn<T>>

describe("VoiceRecorder", () => {
  let mockGetUserMedia: MockFn<(constraints: MediaStreamConstraints) => Promise<MediaStream>>
  let mockMediaRecorder: MockedMediaRecorder
  let mockOnRecorded: MockFn<OnRecorded>
  let mediaRecorderCtorMock: MockInstance

  beforeEach(() => {
    mockMediaRecorder = {
      start: vi.fn(),
      stop: vi.fn(),
      ondataavailable: vi.fn(),
      onstop: vi.fn(),
      state: "inactive",
    }

    mockGetUserMedia = vi.fn<(constraints: MediaStreamConstraints) => Promise<MediaStream>>()
    Object.defineProperty(navigator, "mediaDevices", {
      value: {
        getUserMedia: mockGetUserMedia,
      },
      writable: true,
    })

    mediaRecorderCtorMock = vi
      .fn<() => MockedMediaRecorder>()
      .mockImplementation(function () {
        return mockMediaRecorder
      })
    globalThis.MediaRecorder = mediaRecorderCtorMock as unknown as typeof MediaRecorder

    mockOnRecorded = vi.fn<OnRecorded>()
  })

  it("renders record button", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    expect(recordButton).toBeInTheDocument()
  })

  it("test button shows '按住说话' when not recording", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    expect(recordButton).toHaveTextContent("按住说话")
  })

  it("test button exposes aria-label describing press-to-talk behavior", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    expect(recordButton).toHaveAttribute("aria-label", "按住说话")
    expect(recordButton).toHaveAttribute("aria-pressed", "false")
  })

  it("test getUserMedia called on mousedown", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    fireEvent.mouseDown(recordButton)

    expect(mockGetUserMedia).toHaveBeenCalledWith({ audio: true })
  })

  it("test getUserMedia called on Space keydown (keyboard a11y)", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    fireEvent.keyDown(recordButton, { key: " " })

    expect(mockGetUserMedia).toHaveBeenCalledWith({ audio: true })
  })

  it("test getUserMedia called on Enter keydown (keyboard a11y)", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    fireEvent.keyDown(recordButton, { key: "Enter" })

    expect(mockGetUserMedia).toHaveBeenCalledWith({ audio: true })
  })

  it("test Space keyup stops recording", async () => {
    mockGetUserMedia.mockImplementation(() =>
      Promise.resolve({
        getTracks: () => [{ stop: vi.fn() }],
      } as unknown as MediaStream),
    )
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    await act(async () => {
      fireEvent.keyDown(recordButton, { key: " " })
    })
    await waitFor(() => expect(mockMediaRecorder.start).toHaveBeenCalled())

    await act(async () => {
      fireEvent.keyUp(recordButton, { key: " " })
    })

    expect(mockMediaRecorder.stop).toHaveBeenCalled()
  })

  it("test non-activation keys do not start recording", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)

    const recordButton = screen.getByRole("button")
    fireEvent.keyDown(recordButton, { key: "a" })
    fireEvent.keyDown(recordButton, { key: "Tab" })

    expect(mockGetUserMedia).not.toHaveBeenCalled()
  })

  it("test onRecorded NOT called before recording stops", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)
    
    const recordButton = screen.getByRole("button")
    fireEvent.mouseDown(recordButton)
    
    expect(mockOnRecorded).not.toHaveBeenCalled()
  })

  it("test handles getUserMedia rejection gracefully", () => {
    mockGetUserMedia.mockRejectedValueOnce(new Error("Microphone access denied"))
    
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)
    
    const recordButton = screen.getByRole("button")
    fireEvent.mouseDown(recordButton)
    
    expect(mockOnRecorded).not.toHaveBeenCalled()
  })
})