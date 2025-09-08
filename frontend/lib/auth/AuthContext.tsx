'use client'

import React, { createContext, useContext, useEffect, useState } from 'react'
import { getCookie, setCookie, deleteCookie } from 'js-cookie'
import { apiClient } from '@/lib/api'
import { User, LoginRequest, LoginResponse } from '@/types'

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (credentials: LoginRequest) => Promise<void>
  logout: () => void
  isAuthenticated: boolean
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  const isAuthenticated = !!user

  useEffect(() => {
    const token = getCookie('access_token')
    if (token) {
      fetchUser()
    } else {
      setLoading(false)
    }
  }, [])

  const fetchUser = async () => {
    try {
      const userData = await apiClient.get<User>('/api/v1/auth/me')
      setUser(userData)
    } catch (error) {
      deleteCookie('access_token')
    } finally {
      setLoading(false)
    }
  }

  const login = async (credentials: LoginRequest) => {
    const formData = new FormData()
    formData.append('username', credentials.username)
    formData.append('password', credentials.password)

    const response = await apiClient.postForm<LoginResponse>('/api/v1/auth/login', formData)
    
    setCookie('access_token', response.access_token, { expires: 1 }) // 1 day
    setUser(response.user)
  }

  const logout = () => {
    deleteCookie('access_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, isAuthenticated }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}