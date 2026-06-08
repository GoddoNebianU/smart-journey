import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export default function Reports() {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">数据报告</h1>
        <Button>生成报告</Button>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <Card className="p-6">
          <h3 className="font-semibold mb-4">情感分布</h3>
          <div className="flex gap-8 items-center justify-center h-48">
            <div className="text-center">
              <div className="w-16 h-16 rounded-full bg-green-100 flex items-center justify-center text-green-700 text-xl font-bold">85%</div>
              <p className="text-sm mt-1">正面</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center text-gray-700 text-xl font-bold">12%</div>
              <p className="text-sm mt-1">中性</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 rounded-full bg-red-100 flex items-center justify-center text-red-700 text-xl font-bold">3%</div>
              <p className="text-sm mt-1">负面</p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <h3 className="font-semibold mb-4">热门关键词</h3>
          <div className="flex flex-wrap gap-2">
            {["大佛", "梵宫", "九龙灌浴", "灵山", "拈花湾", "佛教", "文化", "表演", "禅意", "建筑"].map((w) => (
              <span key={w} className="px-3 py-1 bg-muted rounded-full text-sm">{w}</span>
            ))}
          </div>
        </Card>
      </div>

      <Card className="p-6">
        <h3 className="font-semibold mb-4">AI 建议</h3>
        <p className="text-muted-foreground">
          报告生成功能将基于情感分析和关键词统计，自动生成运营建议。请点击"生成报告"获取最新分析。
        </p>
      </Card>
    </div>
  )
}
