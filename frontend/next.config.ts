import type { NextConfig } from "next";

// Points at the local FastAPI dev server by default; set BACKEND_URL in the
// deployment environment (e.g. Vercel project settings) to the deployed
// backend's public URL (no trailing slash) to proxy there instead.
const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:8005";

const nextConfig: NextConfig = {
  serverExternalPackages: ["tesseract.js"],
  allowedDevOrigins: ['127.0.0.1', 'localhost'],
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${BACKEND_URL}/api/:path*`, // Proxy to Backend
      },
      {
        source: "/outputs/:path*",
        destination: `${BACKEND_URL}/outputs/:path*`, // Proxy for generated files
      },
      {
        source: "/uploads/:path*",
        destination: `${BACKEND_URL}/uploads/:path*`, // Proxy for uploaded images
      },
    ];
  },
};

export default nextConfig;