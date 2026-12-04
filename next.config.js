/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: {
    // 조립도 작업 사진(약 2GB)은 개발 서버 전용(app/api/local-refs 는 Vercel 에서 항상 404, 홈페이지는 Supabase 스토리지를 쓴다).
    // 배포 함수에 딸려 들어가 Vercel Function Storage 10GB 를 채워서 배포 묶음에서만 뺀다(2026-12-03).
    outputFileTracingExcludes: { '/api/local-refs': ['./scripts/**/*'] },
  },
}
module.exports = nextConfig
