import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { useState } from "react"
import { Link } from "react-router-dom"

export default function Home() {
  const [isHovered, setIsHovered] = useState(false)

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4">
      <div className="max-w-4xl w-full">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-foreground mb-4">
            欢迎来到灵山胜境智能导览
          </h1>
          <p className="text-xl text-muted-foreground mb-8">
            体验AI驱动的智能导览服务，让您的游览更加精彩
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-6 mb-12">
          <Card className="hover:shadow-lg transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">智能对话</CardTitle>
              <CardDescription>
                与数字人导游实时对话，获取景点信息
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-32 bg-muted rounded-lg flex items-center justify-center">
                <span className="text-4xl">💬</span>
              </div>
            </CardContent>
            <CardFooter>
              <Button asChild>
                <Link to="/chat">开始对话</Link>
              </Button>
            </CardFooter>
          </Card>

          <Card className="hover:shadow-lg transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">路线推荐</CardTitle>
              <CardDescription>
                根据您的兴趣推荐最佳游览路线
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-32 bg-muted rounded-lg flex items-center justify-center">
                <span className="text-4xl">🗺️</span>
              </div>
            </CardContent>
            <CardFooter>
              <Button asChild variant="outline">
                <Link to="/routes">查看路线</Link>
              </Button>
            </CardFooter>
          </Card>

          <Card className="hover:shadow-lg transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">知识库</CardTitle>
              <CardDescription>
                探索景区丰富的历史文化知识
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-32 bg-muted rounded-lg flex items-center justify-center">
                <span className="text-4xl">📚</span>
              </div>
            </CardContent>
            <CardFooter>
              <Button asChild variant="outline">
                <Link to="/routes">了解更多</Link>
              </Button>
            </CardFooter>
          </Card>
        </div>

        <div className="bg-card rounded-lg p-8 text-center">
          <h2 className="text-2xl font-semibold text-foreground mb-4">
            为什么选择我们？
          </h2>
          <div className="grid md:grid-cols-4 gap-6">
            <div>
              <div className="text-3xl mb-2">🤖</div>
              <h3 className="font-medium text-foreground">AI驱动</h3>
              <p className="text-sm text-muted-foreground">智能对话与推荐</p>
            </div>
            <div>
              <div className="text-3xl mb-2">🗺️</div>
              <h3 className="font-medium text-foreground">精准导航</h3>
              <p className="text-sm text-muted-foreground">个性化路线规划</p>
            </div>
            <div>
              <div className="text-3xl mb-2">🎭</div>
              <h3 className="font-medium text-foreground">数字人导览</h3>
              <p className="text-sm text-muted-foreground">沉浸式体验</p>
            </div>
            <div>
              <div className="text-3xl mb-2">📊</div>
              <h3 className="font-medium text-foreground">数据分析</h3>
              <p className="text-sm text-muted-foreground">游客行为洞察</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}