import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { authApi } from "@/api/auth"
import type { LoginRequest, User } from "@/types/auth"
import { useAuthStore } from "@/stores/authStore"

export const authKeys = {
  all: ["auth"] as const,
  me: () => [...authKeys.all, "me"] as const,
}

export function useCurrentUser() {
  return useQuery({
    queryKey: authKeys.me(),
    queryFn: async () => {
      const res = await authApi.me()
      return res.data
    },
    retry: false,
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: false,
    enabled: !!sessionStorage.getItem("access_token"),
  })
}

export function useLogin() {
  const { setUser } = useAuthStore()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: async (data: LoginRequest) => {
      const res = await authApi.login(data)
      return res
    },
    onSuccess: (res) => {
      const apiRes = res.data as unknown as { code: number; data: { user: User; access_token?: string }; message?: string }

      if (apiRes?.code !== 0) {
        console.error("Login failed:", apiRes?.message)
        throw new Error(apiRes?.message || "Login failed")
      }

      const loginData = apiRes?.data
      setUser(loginData?.user ?? null)
      if (loginData?.access_token) {
        sessionStorage.setItem("access_token", loginData.access_token)
        console.log("Token stored in sessionStorage")
      }
    },
  })
}

export function useLogout() {
  const { clearUser } = useAuthStore()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: () => authApi.logout(),
    onSuccess: () => {
      clearUser()
      queryClient.clear()
    },
  })
}
