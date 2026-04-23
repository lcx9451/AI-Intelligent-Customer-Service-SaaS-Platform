export interface User {
  id: string
  email: string
  full_name: string
  role: "super_admin" | "admin" | "supervisor" | "agent" | "viewer" | "api_user"
  is_active: boolean
  tenant_id: string
  created_at: string
  updated_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
  user: User
}

export interface LoginResponse {
  user: User
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}
