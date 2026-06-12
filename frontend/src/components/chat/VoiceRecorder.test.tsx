import { render, screen, fireEvent } from "@testing-library/react"
import { VoiceRecorder } from "./VoiceRecorder"
import "@testing-library/jest-dom"
import { vi } from "vitest"

describe("VoiceRecorder", () => {
  let mockGetUserMedia: jest.Mock
  let mockMediaRecorder: jest.Mocked<MediaRecorder>
  let mockOnRecorded: jest.Mock

  beforeEach(() => {
    // Mock MediaRecorder
    mockMediaRecorder = {
      start: vi.fn(),
      stop: vi.fn(),
      ondataavailable: vi.fn(),
      onstop: vi.fn(),
      state: "inactive",
    } as unknown as jest.Mocked<MediaRecorder>

    // Mock navigator.mediaDevices.getUserMedia
    mockGetUserMedia = vi.fn()
    Object.defineProperty(navigator, "mediaDevices", {
      value: {
        getUserMedia: mockGetUserMedia,
      },
      writable: true,
    })

    // Mock global MediaRecorder
    global.MediaRecorder = vi.fn().mockImplementation(() => mockMediaRecorder)

    // Mock onRecorded callback
    mockOnRecorded = vi.fn()
  })

  it("renders record button", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)
    
    const recordButton = screen.getByRole("button")
    expect(recordButton).toBeInTheDocument()
  })

  it("test button shows '按住说话' when not recording", () => {
    render(<VoiceRecorder onRecorded={mockOnRecorded} />)
    
    const recordButton = screen.getByRole("button")
    expect(recordButton).toHaveTextContent("🎙️ 按住说话")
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