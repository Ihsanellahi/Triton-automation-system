import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  serverExternalPackages: ["tesseract.js"],
  allowedDevOrigins: ['127.0.0.1', 'localhost'],
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://127.0.0.1:8005/api/:path*", // Proxy to Backend
      },
      {
        source: "/outputs/:path*",
        destination: "http://127.0.0.1:8005/outputs/:path*", // Proxy for generated files
      },
      {
        source: "/uploads/:path*",
        destination: "http://127.0.0.1:8005/uploads/:path*", // Proxy for uploaded images
      },
    ];
  },
};

export default nextConfig;