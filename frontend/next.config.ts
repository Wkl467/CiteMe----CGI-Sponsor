import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    // In development, proxy /docs/* to the VitePress dev server
    if (process.env.NODE_ENV === "development") {
      return [
        {
          source: "/docs/:path*",
          destination: "http://localhost:5174/docs/:path*",
        },
      ];
    }
    // In production, Next.js serves VitePress static output from public/docs/
    return [];
  },
};

export default nextConfig;
