import client from "@/lib/axios"
import type { LoginRequest, LoginResponse, User } from "@/types/auth"
import type { ApiResponse } from "@/types/api"

export const authApi = {
  login: (data: LoginRequest) =>
    client.post<unknown, ApiResponse<LoginResponse>>("/auth/login", data),

  logout: () =>
    client.post<unknown, ApiResponse<null>>("/auth/logout"),

  refresh: () =>
    client.post<unknown, ApiResponse<LoginResponse>>("/auth/refresh"),

  me: () =>
    client.get<unknown, ApiResponse<User>>("/auth/me"),
}
