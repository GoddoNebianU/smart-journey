import { message } from "antd"

export function handleApiError(
  err: unknown,
  fallbackMessage = "操作失败，请重试",
): void {
  console.error("API error:", err)
  if (err instanceof Error && err.message) {
    message.error(err.message)
    return
  }
  message.error(fallbackMessage)
}
