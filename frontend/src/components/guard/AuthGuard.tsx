import { useState, useEffect } from "react"
import { Navigate, useLocation } from "react-router-dom"
import { useAuthStore } from "@/stores/authStore"
import { authApi } from "@/api/auth"

export function AuthGuard({ children }: { children: React.ReactNode }) {
    const { isAuthenticated, setUser, clearUser } = useAuthStore()
    const location = useLocation()
    const [loading, setLoading] = useState(!isAuthenticated)

    useEffect(() => {
        if (!isAuthenticated) {
            authApi.me()
                .then((res) => {
                    setUser(res.data)
                    setLoading(false)
                })
                .catch(() => {
                    clearUser()
                    setLoading(false)
                })
        }
    }, [])

    if (loading) return null

    if (!isAuthenticated) {
        return <Navigate to="/login" state={{ from: location }} replace />
    }

    return <>{children}</>
}
