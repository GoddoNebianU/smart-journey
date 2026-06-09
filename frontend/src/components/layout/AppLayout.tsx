import type { ReactNode } from "react"
import { Header } from "./Header"
import { Sidebar } from "./Sidebar"

interface AppLayoutProps {
  children: ReactNode
}

export function HomeLayout({ children }: AppLayoutProps) {
  return (
    <div className="flex h-screen bg-background flex-col">
      <Header variant="home" />
      <main className="flex-1 overflow-auto p-6">
        {children}
      </main>
    </div>
  )
}

export function TouristLayout({ children }: AppLayoutProps) {
  return (
    <div className="flex h-screen bg-background">
      <Sidebar variant="tourist" />
      <div className="flex-1 flex flex-col">
        <Header variant="tourist" />
        <main className="flex-1 overflow-auto p-6">
          {children}
        </main>
      </div>
    </div>
  )
}

export function AdminLayout({ children }: AppLayoutProps) {
  return (
    <div className="flex h-screen bg-background">
      <Sidebar variant="admin" />
      <div className="flex-1 flex flex-col">
        <Header variant="admin" />
        <main className="flex-1 overflow-auto p-6">
          {children}
        </main>
      </div>
    </div>
  )
}
