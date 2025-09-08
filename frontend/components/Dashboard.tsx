'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { 
  Button, 
  Input, 
  Card, 
  CardBody, 
  CardHeader,
  Table,
  TableHeader,
  TableColumn,
  TableBody,
  TableRow,
  TableCell,
  Chip,
  Tooltip
} from '@nextui-org/react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Copy, ExternalLink, BarChart, Settings, LogOut } from 'lucide-react'
import toast from 'react-hot-toast'

import { useAuth } from '@/lib/auth/AuthContext'
import { apiClient } from '@/lib/api'
import { Url, CreateUrlRequest } from '@/types'

const urlSchema = z.object({
  original_url: z.string().url('Please enter a valid URL'),
  title: z.string().optional(),
  custom_short_code: z.string().min(3).max(20).optional().or(z.literal('')),
})

type UrlForm = z.infer<typeof urlSchema>

export function Dashboard() {
  const { user, logout } = useAuth()
  const queryClient = useQueryClient()

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<UrlForm>({
    resolver: zodResolver(urlSchema),
  })

  // Fetch URLs
  const { data: urls, isLoading } = useQuery<Url[]>(
    'urls',
    () => apiClient.get('/api/v1/urls/'),
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  )

  // Create URL mutation
  const createUrlMutation = useMutation(
    (data: CreateUrlRequest) => apiClient.post<Url>('/api/v1/urls/', data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('urls')
        reset()
        toast.success('URL shortened successfully!')
      },
    }
  )

  const onSubmit = async (data: UrlForm) => {
    const payload: CreateUrlRequest = {
      original_url: data.original_url,
      title: data.title || undefined,
      custom_short_code: data.custom_short_code || undefined,
    }
    
    createUrlMutation.mutate(payload)
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    toast.success('Copied to clipboard!')
  }

  const openUrl = (url: string) => {
    window.open(url, '_blank')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">URL Shortener</h1>
              <p className="text-sm text-gray-600">Welcome back, {user?.full_name}</p>
            </div>
            <div className="flex items-center space-x-4">
              <Button size="sm" variant="ghost" startContent={<Settings size={16} />}>
                Settings
              </Button>
              <Button 
                size="sm" 
                variant="ghost" 
                startContent={<LogOut size={16} />}
                onClick={logout}
              >
                Logout
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Create URL Form */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <h2 className="text-lg font-semibold">Shorten a URL</h2>
              </CardHeader>
              <CardBody>
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                  <Input
                    type="url"
                    label="Original URL"
                    placeholder="https://example.com"
                    {...register('original_url')}
                    isInvalid={!!errors.original_url}
                    errorMessage={errors.original_url?.message}
                  />
                  <Input
                    label="Title (Optional)"
                    placeholder="Give your link a title"
                    {...register('title')}
                    isInvalid={!!errors.title}
                    errorMessage={errors.title?.message}
                  />
                  <Input
                    label="Custom Short Code (Optional)"
                    placeholder="my-custom-code"
                    {...register('custom_short_code')}
                    isInvalid={!!errors.custom_short_code}
                    errorMessage={errors.custom_short_code?.message}
                  />
                  <Button
                    type="submit"
                    color="primary"
                    className="w-full"
                    isLoading={isSubmitting}
                  >
                    Shorten URL
                  </Button>
                </form>
              </CardBody>
            </Card>
          </div>

          {/* URLs List */}
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <h2 className="text-lg font-semibold">Your URLs</h2>
              </CardHeader>
              <CardBody>
                {isLoading ? (
                  <div className="text-center py-8">Loading...</div>
                ) : urls && urls.length > 0 ? (
                  <Table aria-label="URLs table">
                    <TableHeader>
                      <TableColumn>TITLE/URL</TableColumn>
                      <TableColumn>SHORT URL</TableColumn>
                      <TableColumn>CLICKS</TableColumn>
                      <TableColumn>STATUS</TableColumn>
                      <TableColumn>ACTIONS</TableColumn>
                    </TableHeader>
                    <TableBody>
                      {urls.map((url) => (
                        <TableRow key={url.id}>
                          <TableCell>
                            <div>
                              <div className="font-medium">
                                {url.title || 'Untitled'}
                              </div>
                              <div className="text-sm text-gray-500 truncate max-w-xs">
                                {url.original_url}
                              </div>
                            </div>
                          </TableCell>
                          <TableCell>
                            <code className="bg-gray-100 px-2 py-1 rounded text-sm">
                              {url.short_url}
                            </code>
                          </TableCell>
                          <TableCell>
                            <div className="flex items-center">
                              <BarChart size={16} className="mr-1" />
                              {url.click_count}
                            </div>
                          </TableCell>
                          <TableCell>
                            <Chip
                              size="sm"
                              color={url.is_active ? 'success' : 'danger'}
                              variant="flat"
                            >
                              {url.is_active ? 'Active' : 'Inactive'}
                            </Chip>
                          </TableCell>
                          <TableCell>
                            <div className="flex space-x-2">
                              <Tooltip content="Copy short URL">
                                <Button
                                  size="sm"
                                  variant="ghost"
                                  isIconOnly
                                  onClick={() => copyToClipboard(url.short_url)}
                                >
                                  <Copy size={16} />
                                </Button>
                              </Tooltip>
                              <Tooltip content="Visit original URL">
                                <Button
                                  size="sm"
                                  variant="ghost"
                                  isIconOnly
                                  onClick={() => openUrl(url.original_url)}
                                >
                                  <ExternalLink size={16} />
                                </Button>
                              </Tooltip>
                            </div>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                ) : (
                  <div className="text-center py-8 text-gray-500">
                    No URLs yet. Create your first shortened URL!
                  </div>
                )}
              </CardBody>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}