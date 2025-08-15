/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    appDir: true,
  },
  env: {
    NEXT_PUBLIC_GRAPHQL_URL: process.env.NEXT_PUBLIC_GRAPHQL_URL || 'http://localhost:4000/graphql',
  },
  typescript: {
    // Temporarily ignore build errors during initial setup
    ignoreBuildErrors: false,
  },
  eslint: {
    // Temporarily ignore ESLint errors during initial setup
    ignoreDuringBuilds: false,
  },
}

module.exports = nextConfig
