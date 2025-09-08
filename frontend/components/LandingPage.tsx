'use client'

import { useState } from 'react'
import { Button, Input, Card, CardBody, CardHeader } from '@nextui-org/react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useAuth } from '@/lib/auth/AuthContext'
import { LoginRequest } from '@/types'

const loginSchema = z.object({
  username: z.string().email('Please enter a valid email'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
})

type LoginForm = z.infer<typeof loginSchema>

export function LandingPage() {
  const [isLogin, setIsLogin] = useState(true)
  const { login } = useAuth()

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
  })

  const onSubmit = async (data: LoginForm) => {
    try {
      await login(data as LoginRequest)
    } catch (error) {
      // Error is handled by the API client
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
        {/* Hero Section */}
        <div className="text-center md:text-left">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            Shorten URLs with{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">
              Enterprise Security
            </span>
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Multi-tenant URL shortening service built for organizations. 
            Secure, scalable, and feature-rich.
          </p>
          <div className="space-y-4">
            <div className="flex items-center text-gray-700">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-3"></div>
              Organization-level isolation
            </div>
            <div className="flex items-center text-gray-700">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-3"></div>
              Click analytics and tracking
            </div>
            <div className="flex items-center text-gray-700">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-3"></div>
              Custom short codes
            </div>
          </div>
        </div>

        {/* Login/Register Form */}
        <Card className="w-full max-w-md mx-auto">
          <CardHeader className="flex flex-col gap-1 items-center">
            <h2 className="text-2xl font-bold">
              {isLogin ? 'Sign In' : 'Sign Up'}
            </h2>
            <p className="text-gray-600">
              {isLogin ? 'Welcome back!' : 'Join your organization'}
            </p>
          </CardHeader>
          <CardBody>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <Input
                type="email"
                label="Email"
                placeholder="your@email.com"
                {...register('username')}
                isInvalid={!!errors.username}
                errorMessage={errors.username?.message}
              />
              <Input
                type="password"
                label="Password"
                placeholder="Enter your password"
                {...register('password')}
                isInvalid={!!errors.password}
                errorMessage={errors.password?.message}
              />
              
              <Button
                type="submit"
                color="primary"
                size="lg"
                className="w-full"
                isLoading={isSubmitting}
              >
                {isLogin ? 'Sign In' : 'Sign Up'}
              </Button>
            </form>

            <div className="mt-6 text-center">
              <button
                type="button"
                className="text-blue-600 hover:text-blue-800 text-sm"
                onClick={() => setIsLogin(!isLogin)}
              >
                {isLogin 
                  ? "Don't have an account? Sign up" 
                  : "Already have an account? Sign in"
                }
              </button>
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  )
}