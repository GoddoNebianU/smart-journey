import { describe, it, expect, vi } from "vitest"
import { render, screen, fireEvent } from "@testing-library/react"
import "@testing-library/jest-dom"
import { ChatInput } from "./ChatInput"

describe("ChatInput", () => {
  it("renders input field with placeholder and submit button", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    expect(screen.getByPlaceholderText("输入您的问题...")).toBeInTheDocument()
    expect(screen.getByText("发送")).toBeInTheDocument()
  })

  it("calls onSendText with trimmed value on form submit", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    const input = screen.getByPlaceholderText("输入您的问题...")
    const form = screen.getByText("发送").closest("form")!
    fireEvent.change(input, { target: { value: "  hello world  " } })
    fireEvent.submit(form)
    expect(onSendText).toHaveBeenCalledTimes(1)
    expect(onSendText).toHaveBeenCalledWith("hello world")
  })

  it("clears the input field after successful submit", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    const input = screen.getByPlaceholderText("输入您的问题...")
    const form = screen.getByText("发送").closest("form")!
    fireEvent.change(input, { target: { value: "test message" } })
    fireEvent.submit(form)
    expect(input).toHaveValue("")
  })

  it("does not call onSendText when input is empty", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    const form = screen.getByText("发送").closest("form")!
    fireEvent.submit(form)
    expect(onSendText).not.toHaveBeenCalled()
  })

  it("does not call onSendText when input contains only whitespace", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    const input = screen.getByPlaceholderText("输入您的问题...")
    const form = screen.getByText("发送").closest("form")!
    fireEvent.change(input, { target: { value: "    " } })
    fireEvent.submit(form)
    expect(onSendText).not.toHaveBeenCalled()
  })

  it("does not clear input when submission is skipped (empty)", () => {
    const onSendText = vi.fn()
    render(<ChatInput onSendText={onSendText} onSendAudio={() => {}} />)
    const input = screen.getByPlaceholderText("输入您的问题...")
    const form = screen.getByText("发送").closest("form")!
    fireEvent.change(input, { target: { value: "   " } })
    fireEvent.submit(form)
    // 输入框保留原值（trim 后为空，不进入 reset 分支）
    expect(input).toHaveValue("   ")
  })
})
