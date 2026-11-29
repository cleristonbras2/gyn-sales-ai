import type { NextConfig } from 'next';
const config: NextConfig = {
  async rewrites() {
    const api = process.env.API_INTERNAL_URL ?? 'http://127.0.0.1:8002';
    return [{ source: '/api/v1/:path*', destination: `${api}/api/v1/:path*` }];
  },
};
export default config;
