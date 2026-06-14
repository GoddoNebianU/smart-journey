import { describe, it, expect, vi, beforeEach, afterEach } from "vitest"

// Mock Zustand stores at module level (hoisted before imports).
// Must use the same specifier that api.ts uses so the mock applies.
vi.mock("@/stores/admin", () => ({
  useAdminStore: {
    getState: vi.fn(),
  },
}))

vi.mock("@/stores/scenicArea", () => ({
  useScenicAreaStore: {
    getState: vi.fn(),
  },
}))

import { api } from "./api"
import { useAdminStore } from "../stores/admin"
import { useScenicAreaStore } from "../stores/scenicArea"

function setupFetchResponse(overrides: Partial<Response> = {}) {
  return {
    ok: true,
    json: vi.fn().mockResolvedValue({ data: "test" }),
    ...overrides,
  } as unknown as Response
}

/** Stub the admin store's getState with only the fields api.ts reads. */
function mockAdminState(opts: { apiKey?: string | null; scenicAreaId?: string | null }) {
  vi.mocked(useAdminStore.getState).mockReturnValue({
    apiKey: null,
    scenicAreaId: null,
    ...opts,
  } as ReturnType<typeof useAdminStore.getState>)
}

/** Stub the scenic-area store's getState with only the fields api.ts reads. */
function mockScenicAreaState(scenicAreaId: string | null) {
  vi.mocked(useScenicAreaStore.getState).mockReturnValue({
    scenicAreaId,
  } as ReturnType<typeof useScenicAreaStore.getState>)
}

describe("ApiClient", () => {
  let fetchMock: ReturnType<typeof vi.fn>

  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal("fetch", fetchMock)

    // Default: no auth, no scenic area
    mockAdminState({})
    mockScenicAreaState(null)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    vi.clearAllMocks()
  })

  it("get injects scenic_area_id from tourist store", async () => {
    mockScenicAreaState("sp-001")
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/attractions")

    const url = fetchMock.mock.calls[0][0] as string
    expect(url).toContain("/api/attractions")
    expect(url).toContain("scenic_area_id=sp-001")
    expect(url).not.toContain("&scenic_area_id")
  })

  it("admin endpoint uses admin store scenicAreaId", async () => {
    mockAdminState({ scenicAreaId: "admin-area-1" })
    mockScenicAreaState("tourist-area-1")
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/admin/dashboard")

    const url = fetchMock.mock.calls[0][0] as string
    expect(url).toContain("scenic_area_id=admin-area-1")
    expect(url).not.toContain("tourist-area-1")
  })

  it("does not set Authorization header when apiKey is null", async () => {
    mockAdminState({ apiKey: null })
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/test")

    const options = fetchMock.mock.calls[0][1] as RequestInit
    const headers = options.headers as Headers
    expect(headers.get("Authorization")).toBeNull()
  })

  it("sets Bearer token when apiKey is present", async () => {
    mockAdminState({ apiKey: "secret-token" })
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/test")

    const options = fetchMock.mock.calls[0][1] as RequestInit
    const headers = options.headers as Headers
    expect(headers.get("Authorization")).toBe("Bearer secret-token")
  })

  it("post sends JSON stringified body", async () => {
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.post("/test", { key: "val" })

    const options = fetchMock.mock.calls[0][1] as RequestInit
    expect(options.method).toBe("POST")
    expect(options.body).toBe('{"key":"val"}')
  })

  it("put sends JSON stringified body and correct method", async () => {
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.put("/test", { key: "val" })

    const options = fetchMock.mock.calls[0][1] as RequestInit
    expect(options.method).toBe("PUT")
    expect(options.body).toBe('{"key":"val"}')
  })

  it("delete has no body and correct method", async () => {
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.delete("/test")

    const options = fetchMock.mock.calls[0][1] as RequestInit
    expect(options.method).toBe("DELETE")
    expect(options.body).toBeUndefined()
  })

  it("throws Error on non-ok response", async () => {
    fetchMock.mockResolvedValue(
      setupFetchResponse({
        ok: false,
        json: vi.fn().mockResolvedValue({ error: "Something went wrong" }),
      })
    )

    await expect(api.get("/test")).rejects.toThrow("Something went wrong")
  })

  it("returns parsed JSON on success", async () => {
    fetchMock.mockResolvedValue(
      setupFetchResponse({
        json: vi.fn().mockResolvedValue({ result: "success" }),
      })
    )

    const data = await api.get("/test")

    expect(data).toEqual({ result: "success" })
  })

  it("does not inject scenic_area_id when both stores return null", async () => {
    mockAdminState({})
    mockScenicAreaState(null)
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/attractions")

    const url = fetchMock.mock.calls[0][0] as string
    expect(url).toBe("/api/attractions")
    expect(url).not.toContain("scenic_area_id")
  })

  it("appends with & when endpoint already has query params", async () => {
    mockScenicAreaState("sp-002")
    fetchMock.mockResolvedValue(setupFetchResponse())

    await api.get("/attractions?category=nature")

    const url = fetchMock.mock.calls[0][0] as string
    expect(url).toContain(
      "/api/attractions?category=nature&scenic_area_id=sp-002"
    )
  })

  describe("upload", () => {
    it("sends FormData as body with POST method", async () => {
      fetchMock.mockResolvedValue(setupFetchResponse())
      const formData = new FormData()
      formData.append("file", new Blob(["content"]), "test.txt")

      await api.upload("/admin/knowledge", formData)

      const [url, options] = fetchMock.mock.calls[0] as [string, RequestInit]
      expect(url).toContain("/api/admin/knowledge")
      expect(options.method).toBe("POST")
      expect(options.body).toBe(formData)
    })

    it("does not set Content-Type header manually", async () => {
      fetchMock.mockResolvedValue(setupFetchResponse())
      const formData = new FormData()

      await api.upload("/admin/knowledge", formData)

      const options = fetchMock.mock.calls[0][1] as RequestInit
      const headers = options.headers as Headers
      expect(headers.get("Content-Type")).toBeNull()
    })

    it("sets Bearer token when apiKey is present", async () => {
      mockAdminState({ apiKey: "upload-token" })
      fetchMock.mockResolvedValue(setupFetchResponse())

      await api.upload("/admin/knowledge", new FormData())

      const options = fetchMock.mock.calls[0][1] as RequestInit
      const headers = options.headers as Headers
      expect(headers.get("Authorization")).toBe("Bearer upload-token")
    })

    it("does not set Authorization when apiKey is null", async () => {
      mockAdminState({ apiKey: null })
      fetchMock.mockResolvedValue(setupFetchResponse())

      await api.upload("/admin/knowledge", new FormData())

      const options = fetchMock.mock.calls[0][1] as RequestInit
      const headers = options.headers as Headers
      expect(headers.get("Authorization")).toBeNull()
    })

    it("injects scenic_area_id from admin store for admin endpoint", async () => {
      mockAdminState({ scenicAreaId: "area-upload" })
      fetchMock.mockResolvedValue(setupFetchResponse())

      await api.upload("/admin/knowledge", new FormData())

      const url = fetchMock.mock.calls[0][0] as string
      expect(url).toContain("scenic_area_id=area-upload")
    })

    it("throws Error on non-ok response with nested error object", async () => {
      fetchMock.mockResolvedValue(
        setupFetchResponse({
          ok: false,
          json: vi
            .fn()
            .mockResolvedValue({ error: { code: 400, message: "Bad upload" } }),
        })
      )

      await expect(
        api.upload("/admin/knowledge", new FormData())
      ).rejects.toThrow("Bad upload")
    })

    it("throws Error on non-ok response with string error", async () => {
      fetchMock.mockResolvedValue(
        setupFetchResponse({
          ok: false,
          json: vi.fn().mockResolvedValue({ error: "Upload rejected" }),
        })
      )

      await expect(
        api.upload("/admin/knowledge", new FormData())
      ).rejects.toThrow("Upload rejected")
    })

    it("returns parsed JSON on success", async () => {
      fetchMock.mockResolvedValue(
        setupFetchResponse({
          json: vi
            .fn()
            .mockResolvedValue({ id: "doc1", filename: "test.pdf" }),
        })
      )

      const result = await api.upload<{ id: string; filename: string }>(
        "/admin/knowledge",
        new FormData()
      )

      expect(result).toEqual({ id: "doc1", filename: "test.pdf" })
    })
  })

  it("request throws nested error.message on non-ok response", async () => {
    fetchMock.mockResolvedValue(
      setupFetchResponse({
        ok: false,
        json: vi.fn().mockResolvedValue({
          error: { code: "ERR_1", message: "Deep error msg" },
        }),
      })
    )

    await expect(api.get("/test")).rejects.toThrow("Deep error msg")
  })
})
