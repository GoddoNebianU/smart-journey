import { render } from "@testing-library/react"
import { DigitalHuman } from "./DigitalHuman"
import { useChatStore } from "@/stores/chat"
import "@testing-library/jest-dom"

describe("DigitalHuman", () => {
  beforeEach(() => {
    useChatStore.setState({ isPlaying: false })
  })

  it("renders an img element with alt '数字人'", () => {
    const { getByAltText } = render(<DigitalHuman visible={true} />)
    const img = getByAltText("数字人")
    expect(img).toBeInTheDocument()
    expect(img.tagName).toBe("IMG")
  })

  it("applies opacity-100 when visible=true", () => {
    const { getByAltText } = render(<DigitalHuman visible={true} />)
    expect(getByAltText("数字人")).toHaveClass("opacity-100")
  })

  it("applies opacity-[0.06] when visible=false", () => {
    const { getByAltText } = render(<DigitalHuman visible={false} />)
    expect(getByAltText("数字人")).toHaveClass("opacity-[0.06]")
  })

  it("shows idle image when not playing", () => {
    useChatStore.setState({ isPlaying: false })
    const { getByAltText } = render(<DigitalHuman visible={true} />)
    const img = getByAltText("数字人") as HTMLImageElement
    expect(img.src).toContain("avatar-idle")
  })

  it("shows speaking image when playing", () => {
    useChatStore.setState({ isPlaying: true })
    const { getByAltText } = render(<DigitalHuman visible={true} />)
    const img = getByAltText("数字人") as HTMLImageElement
    expect(img.src).toContain("avatar-speaking")
  })
})
