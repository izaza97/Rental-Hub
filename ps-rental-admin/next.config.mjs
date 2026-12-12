/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: false,
  // `NEXT_OUTPUT=standalone` diaktifkan oleh build script wrapper desktop
  // (desktop/scripts/build-next.mjs) supaya hasil build berdiri sendiri:
  // .next/standalone/server.js + node_modules minimal, tanpa npm install.
  output: process.env.NEXT_OUTPUT === 'standalone' ? 'standalone' : undefined,
  experimental: {
    // `pg` (PostgreSQL Supabase) di-require runtime — jangan dibundel webpack
    serverComponentsExternalPackages: ['pg'],
  },
};

export default nextConfig;
