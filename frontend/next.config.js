/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  async rewrites() {
    return [
      {
        source: '/:shortCode([a-zA-Z0-9_-]{3,20})',
        destination: '/redirect/:shortCode',
      },
    ];
  },
}

module.exports = nextConfig