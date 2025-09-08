export interface User {
  id: string
  email: string
  full_name: string
  role: 'admin' | 'user'
  organization_id: string
  is_active: boolean
  created_at: string
  last_login?: string
}

export interface Organization {
  id: string
  name: string
  slug: string
  description?: string
  website?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Url {
  id: string
  original_url: string
  short_code: string
  short_url: string
  title?: string
  description?: string
  click_count: number
  is_active: boolean
  created_at: string
  expires_at?: string
}

export interface CreateUrlRequest {
  original_url: string
  title?: string
  description?: string
  custom_short_code?: string
  expires_at?: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export interface ApiError {
  detail: string
}