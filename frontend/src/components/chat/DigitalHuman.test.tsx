import { render } from "@testing-library/react"
import { DigitalHuman } from "./DigitalHuman"
import "@testing-library/jest-dom"

describe("DigitalHuman", () => {
  it("renders when visible=false, check opacity class opacity-[0.06] exists", () => {
    const { container } = render(<DigitalHuman visible={false} />)
    
    const digitalHuman = container.querySelector(".absolute.inset-0")
    expect(digitalHuman).toBeInTheDocument()
    
    const opacityDiv = digitalHuman?.querySelector(".transition-opacity")
    expect(opacityDiv).toBeInTheDocument()
    expect(opacityDiv).toHaveClass("opacity-[0.06]")
  })

  it("renders when visible=true, check opacity class opacity-100 exists", () => {
    const { container } = render(<DigitalHuman visible={true} />)
    
    const digitalHuman = container.querySelector(".absolute.inset-0")
    expect(digitalHuman).toBeInTheDocument()
    
    const opacityDiv = digitalHuman?.querySelector(".transition-opacity")
    expect(opacityDiv).toBeInTheDocument()
    expect(opacityDiv).toHaveClass("opacity-100")
  })

  it("always renders the '数字人' text", () => {
    const { container } = render(<DigitalHuman visible={false} />)
    
    const textElement = container.querySelector("p.text-2xl")
    expect(textElement).toBeInTheDocument()
    expect(textElement).toHaveTextContent("数字人")
  })
})