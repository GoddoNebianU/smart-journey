import { Link } from "react-router-dom"

type SidebarVariant = "tourist" | "admin"

const TOURIST_NAV = [
  { to: "/chat", label: "对话" },
  { to: "/routes", label: "路线推荐" },
]

const ADMIN_NAV = [
  { to: "/admin", label: "数据大屏" },
  { to: "/admin/knowledge", label: "知识库管理" },
  { to: "/admin/data", label: "景区数据管理" },
  { to: "/admin/reports", label: "感受度报告" },
  { to: "/admin/settings", label: "系统设置" },
]

interface SidebarProps {
  variant: SidebarVariant
}

export function Sidebar({ variant }: SidebarProps) {
  const items = variant === "tourist" ? TOURIST_NAV : ADMIN_NAV

  return (
    <aside className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-foreground">
          {variant === "tourist" ? "智能导览" : "管理端"}
        </h2>
      </div>
      <nav className="px-4">
        <ul className="space-y-2">
          {items.map((item) => (
            <li key={item.to}>
              <Link
                to={item.to}
                className="flex items-center px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground rounded-md"
              >
                {item.label}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  )
}
