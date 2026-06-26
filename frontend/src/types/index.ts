// ============================================================
// 集中类型定义 — 对应后端 API 实际响应
// ============================================================

// ============ 景区 ============
export interface ScenicArea {
  id: string
  name: string
  description: string
  attraction_count: number
}
export interface ScenicAreaListResponse {
  areas: ScenicArea[]
}

// ============ 景点（管理端完整字段） ============
export interface Attraction {
  id: string
  name: string
  position: string | null
  parameters: string | null
  function: string | null
  culture: string | null
  description: string | null
  highlights: string | null
  show_info: string | null
  remarks: string | null
  tags: string[] // 后端返回数组（已 json.loads）
  sort_order: number
  is_active: boolean
}
export interface AttractionListResponse {
  attractions: Attraction[]
}

// ============ 景点简略（路线列表内嵌） ============
export interface AttractionBrief {
  id: string
  name: string
  position: string | null
  highlights: string | null
}

// ============ 景点详情（路线详情内嵌） ============
export interface AttractionDetail {
  id: string
  name: string
  position: string | null
  parameters: string | null
  function: string | null
  culture: string | null
  description: string | null
  highlights: string | null
  show_info: string | null
  remarks: string | null
  tags: string[]
}

// ============ 路线（游客端列表项） ============
export interface RouteItem {
  route_id: string // 游客端用 route_id
  name: string
  tags: string[]
  duration_hours: number | null
  description: string | null
  match_score?: number | null
  attractions?: AttractionBrief[]
}
export interface RouteListResponse {
  routes: RouteItem[]
}

// ============ 路线详情（游客端） ============
export interface RouteDetail {
  route_id: string
  name: string
  tags: string[]
  duration_hours: number | null
  description: string | null
  match_score?: number | null
  key_points: string | null
  attractions: AttractionDetail[]
}

// ============ 路线（管理端列表项） ============
export interface RouteAdminItem {
  id: string // 管理端用 id
  name: string
  tags: string[] // 后端返回数组（已 json.loads）
  duration_hours: number
  description: string | null
  key_points: string | null
  attraction_ids: string[]
  sort_order: number
  is_active: boolean
}
export interface RouteAdminListResponse {
  routes: RouteAdminItem[]
}

// ============ 通用响应 ============
export interface CreateResponse {
  id: string
  name: string
}
export interface StatusResponse {
  status: string
}
export interface ImportResponse {
  created: number
  skipped: number
}

// ============ 知识库 ============
export interface KnowledgeDoc {
  id: string
  filename: string
  file_type: string
  chunk_count: number
  status: string
  uploaded_at: string
}
export interface KnowledgeListResponse {
  docs: KnowledgeDoc[]
}

// ============ Dashboard ============
export interface KeywordItem {
  word: string
  count: number
}
export interface DashboardToday {
  sessions: number
  online_visitors: number
  satisfaction: number
  top_keywords: KeywordItem[]
}
export interface TrendItem {
  date: string
  satisfaction: number
  sessions: number
}
export interface DashboardData {
  today: DashboardToday
  trend: TrendItem[]
}

// ============ 情感报表 ============
export interface SentimentTrendItem {
  date: string
  positive: number
  neutral: number
  negative: number
}
export interface SentimentResponse {
  trend: SentimentTrendItem[]
}
export interface KeywordsResponse {
  keywords: KeywordItem[]
}
export interface GenerateReportResponse {
  report: string
}

// ============ 数字人配置 ============
export interface AvatarConfig {
  id?: string
  name: string
  avatar_id?: string
  voice_id: string
  voice_speed: number
  is_active: boolean
}

export interface AvatarInfo {
  avatar_id: string
  name: string
}
export interface AvatarListResponse {
  avatars: AvatarInfo[]
}

// ============ 对话（前端内部状态） ============
export interface ChatMessage {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: number
  audioUrl?: string
  videoUrl?: string
}

// ============ WebSocket 能力握手 ============
export interface Capabilities {
  asr_available: boolean
  tts_available: boolean
  avatar_active: boolean
}
export interface ConnectedPayload {
  capabilities: Capabilities
}
