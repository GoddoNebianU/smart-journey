import { Link } from "react-router-dom"

const TOURIST_NAV = [
  { to: "/chat", label: "对话" },
  { to: "/routes", label: "路线推荐" },
]

export function Sidebar() {
  return (
    <aside className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-foreground">智能导览</h2>
      </div>
      <nav className="px-4">
        <ul className="space-y-2">
          {TOURIST_NAV.map((item) => (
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
