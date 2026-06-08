import { Link } from "react-router-dom"

export function Header() {
  return (
    <header className="bg-card border-b border-border px-6 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-foreground">西湖景区智能导览</h1>
          <p className="text-sm text-muted-foreground">欢迎来到智能导览系统</p>
        </div>
        <div className="flex items-center space-x-4">
          <Link to="/admin" className="text-sm text-muted-foreground hover:text-foreground">
            管理端
          </Link>
          <div className="flex items-center space-x-2">
            <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center">
              <span className="text-sm font-medium text-primary">U</span>
            </div>
            <div>
              <p className="text-sm font-medium text-foreground">管理员</p>
              <p className="text-xs text-muted-foreground">admin@smart-journey.com</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}