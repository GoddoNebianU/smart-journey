import { Link } from "react-router-dom"

export function Sidebar() {
  return (
    <aside className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-foreground">智能导览系统</h2>
      </div>
      <nav className="px-4">
        <ul className="space-y-2">
          <li>
            <Link to="/" className="flex items-center px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground rounded-md">
              对话
            </Link>
          </li>
          <li>
            <Link to="/routes" className="flex items-center px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground rounded-md">
              路线推荐
            </Link>
          </li>
          <li>
            <div className="px-4 py-2 text-sm font-medium text-muted-foreground">
              管理端
            </div>
            <ul className="ml-4 space-y-1">
              <li>
                <Link to="/admin" className="flex items-center px-4 py-2 text-sm text-muted-foreground hover:text-foreground rounded-md">
                  数据大屏
                </Link>
              </li>
              <li>
                <Link to="/admin/knowledge" className="flex items-center px-4 py-2 text-sm text-muted-foreground hover:text-foreground rounded-md">
                  知识库管理
                </Link>
              </li>
              <li>
                <Link to="/admin/data" className="flex items-center px-4 py-2 text-sm text-muted-foreground hover:text-foreground rounded-md">
                  景区数据管理
                </Link>
              </li>
              <li>
                <Link to="/admin/reports" className="flex items-center px-4 py-2 text-sm text-muted-foreground hover:text-foreground rounded-md">
                  感受度报告
                </Link>
              </li>
              <li>
                <Link to="/admin/settings" className="flex items-center px-4 py-2 text-sm text-muted-foreground hover:text-foreground rounded-md">
                  设置
                </Link>
              </li>
            </ul>
          </li>
        </ul>
      </nav>
    </aside>
  )
}