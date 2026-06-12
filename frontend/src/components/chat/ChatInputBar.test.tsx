import { render, screen, fireEvent } from "@testing-library/react"
import { ChatInputBar } from "./ChatInputBar"
import "@testing-library/jest-dom"
import { vi } from "vitest"

describe("ChatInputBar", () => {
  it("renders input field and submit button", () => {
    const onSendText = vi.fn()
    render(<ChatInputBar onSendText={onSendText} onSendAudio={() => {}} />)
    
    const input = screen.getByPlaceholderText("输入您的问题...")
    const submitButton = screen.getByText("发送")
    
    expect(input).toBeInTheDocument()
    expect(submitButton).toBeInTheDocument()
  })

  it("test form submit calls onSendText with trimmed input value", () => {
    const onSendText = vi.fn()
    render(<ChatInputBar onSendText={onSendText} onSendAudio={() => {}} />)
    
    const input = screen.getByPlaceholderText("输入您的问题...")
    const submitButton = screen.getByText("发送")
    
    fireEvent.change(input, { target: { value: "  hello world  " } })
    fireEvent.submit(submitButton.parentElement!)
    
    expect(onSendText).toHaveBeenCalledWith("hello world")
  })

  it("test form submit clears input after sending", () => {
    const onSendText = vi.fn()
    render(<ChatInputBar onSendText={onSendText} onSendAudio={() => {}} />)
    
    const input = screen.getByPlaceholderText("输入您的问题...")
    const submitButton = screen.getByText("发送")
    
    fireEvent.change(input, { target: { value: "test message" } })
    fireEvent.submit(submitButton.parentElement!)
    
    expect(input).toHaveValue("")
  })

  it("test empty input does not call onSendText", () => {
    const onSendText = vi.fn()
    render(<ChatInputBar onSendText={onSendText} onSendAudio={() => {}} />)
    
    const submitButton = screen.getByText("发送")
    fireEvent.submit(submitButton.parentElement!)
    
    expect(onSendText).not.toHaveBeenCalled()
  })

  it("test whitespace-only input does not call onSendText", () => {
    const onSendText = vi.fn()
    render(<ChatInputBar onSendText={onSendText} onSendAudio={() => {}} />)
    
    const input = screen.getByPlaceholderText("输入您的问题...")
    const submitButton = screen.getByText("发送")
    
    fireEvent.change(input, { target: { value: "   " } })
    fireEvent.submit(submitButton.parentElement!)
    
    expect(onSendText).not.toHaveBeenCalled()
  })
})