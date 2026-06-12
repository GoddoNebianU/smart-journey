export function DigitalHuman({ visible = false }: { visible?: boolean }) {
  return (
    <div className="absolute inset-0 pointer-events-none flex items-center justify-center overflow-hidden">
      <div
        className={`flex flex-col items-center gap-4 select-none transition-opacity duration-500 ${
          visible ? "opacity-100" : "opacity-[0.06]"
        }`}
      >
        <span className="text-[6rem] leading-none text-muted-foreground select-none">●</span>
        <p className="text-2xl text-foreground">数字人</p>
      </div>
    </div>
  )
}
