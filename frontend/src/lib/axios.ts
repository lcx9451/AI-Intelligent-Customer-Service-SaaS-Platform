import axios, { type AxiosInstance, type InternalAxiosRequestConfig, type AxiosError } from "axios"
import type { ApiResponse } from "@/types/api"

const client: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api/v1",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
  withCredentials: true,
})

let isRefreshing = false
let refreshSubscribers: Array<(token: string) => void> = []

function subscribeTokenRefresh(cb: (token: string) => void) {
  refreshSubscribers.push(cb)
}

function onRefreshed() {
  refreshSubscribers.forEach((cb) => cb(""))
  refreshSubscribers = []
}

client.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = sessionStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiResponse>) => {
    const code = error.response?.data?.code
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    switch (code) {
      case 40101:
        if (!originalRequest._retry) {
          originalRequest._retry = true
          if (!isRefreshing) {
            isRefreshing = true
            try {
              await client.post("/auth/refresh")
              isRefreshing = false
              onRefreshed()
              return client(originalRequest)
            } catch {
              isRefreshing = false
              window.location.href = "/login"
              return Promise.reject(error)
            }
          }
          return new Promise((resolve) => {
            subscribeTokenRefresh(() => {
              resolve(client(originalRequest))
            })
          })
        }
        window.location.href = "/login"
        break
      case 40301:
        break
      case 42901:
        break
      default:
        break
    }
    return Promise.reject(error)
  }
)

export default client
