export function DigitalHuman() {
  return (
    <div className="flex flex-col items-center gap-4">
      <h3 className="font-semibold">数字人</h3>
      <div className="w-64 h-64 bg-muted rounded-lg flex items-center justify-center">
        <span className="text-4xl">🤖</span>
      </div>
      <p className="text-sm text-muted-foreground">数字人形象将在此显示</p>
    </div>
  )
}
