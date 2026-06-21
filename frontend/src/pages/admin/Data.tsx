import { useState } from "react"
import { Tabs, Typography } from "antd"
import { AttractionsTab } from "./AttractionsTab"
import { RoutesTab } from "./RoutesTab"

export default function Data() {
  const [tab, setTab] = useState("attractions")

  return (
    <div>
      <Typography.Title level={3} style={{ marginBottom: 16 }}>数据管理</Typography.Title>

      <Tabs
        activeKey={tab}
        onChange={setTab}
        items={[
          { key: "attractions", label: "景点管理" },
          { key: "routes", label: "路线管理" },
        ]}
      />

      {tab === "attractions" ? <AttractionsTab /> : <RoutesTab />}
    </div>
  )
}
