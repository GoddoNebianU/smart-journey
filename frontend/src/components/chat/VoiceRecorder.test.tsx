import { render, screen, fireEvent } from "@testing-library/react"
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
      .mockImplementation(() => mockMediaRecorder)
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

  it("test getUserMedia called on mousedown", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)
    
    const recordButton = screen.getByRole("button")
    fireEvent.mouseDown(recordButton)
    
    expect(mockGetUserMedia).toHaveBeenCalledWith({ audio: true })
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