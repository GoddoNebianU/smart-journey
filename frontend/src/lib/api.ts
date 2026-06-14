import { useAdminStore } from "@/stores/admin"
import { useScenicAreaStore } from "@/stores/scenicArea"

class ApiClient {
  private baseUrl: string = import.meta.env.VITE_API_BASE_URL || "/api"

  private injectScenicAreaId(endpoint: string): string {
    const isAdmin = endpoint.startsWith("/admin")
    const scenicAreaId = isAdmin
      ? useAdminStore.getState().scenicAreaId
      : useScenicAreaStore.getState().scenicAreaId
    if (!scenicAreaId) return endpoint
    const separator = endpoint.includes("?") ? "&" : "?"
    return `${endpoint}${separator}scenic_area_id=${encodeURIComponent(scenicAreaId)}`
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const { apiKey } = useAdminStore.getState()
    const headers = new Headers(options.headers || {})

    if (apiKey) {
      headers.set("Authorization", `Bearer ${apiKey}`)
    }

    headers.set("Content-Type", "application/json")

    const url = this.injectScenicAreaId(endpoint)
    const response = await fetch(`${this.baseUrl}${url}`, {
      ...options,
      headers,
    })

    const data = await response.json()

    if (!response.ok) {
      const errMsg =
        (typeof data.error === "object" && data.error?.message) ||
        data.error ||
        data.message ||
        "Request failed"
      throw new Error(errMsg)
    }

    return data as T
  }

  /**
   * Upload FormData (multipart/form-data). Browser auto-sets Content-Type
   * with the correct boundary, so we MUST NOT set it manually.
   */
  async upload<T>(
    endpoint: string,
    formData: FormData,
    options: RequestInit = {}
  ): Promise<T> {
    const { apiKey } = useAdminStore.getState()
    const headers = new Headers(options.headers || {})

    if (apiKey) {
      headers.set("Authorization", `Bearer ${apiKey}`)
    }

    const url = this.injectScenicAreaId(endpoint)
    const response = await fetch(`${this.baseUrl}${url}`, {
      ...options,
      method: "POST",
      headers,
      body: formData,
    })

    const data = await response.json()

    if (!response.ok) {
      const errMsg =
        (typeof data.error === "object" && data.error?.message) ||
        data.error ||
        data.message ||
        "Upload failed"
      throw new Error(errMsg)
    }

    return data as T
  }

  get<T>(endpoint: string, options?: RequestInit) {
    return this.request<T>(endpoint, { ...options, method: "GET" })
  }

  post<T>(endpoint: string, body?: any, options?: RequestInit) {
    return this.request<T>(endpoint, {
      ...options,
      method: "POST",
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  put<T>(endpoint: string, body?: any, options?: RequestInit) {
    return this.request<T>(endpoint, {
      ...options,
      method: "PUT",
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  delete<T>(endpoint: string, options?: RequestInit) {
    return this.request<T>(endpoint, { ...options, method: "DELETE" })
  }
}

export const api = new ApiClient()