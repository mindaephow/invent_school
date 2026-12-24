/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // 바로가기 전용 주소(/app/역할/학교/과목/…) — 파일은 원래 것을 그대로 쓴다. 학교마다 manifest scope 가 겹치지 않아야 따로 설치된다(app/api/app-manifest).
  async rewrites() {
    return [{ source: '/app/:role/:school/:subject/:path*', destination: '/:path*' }]
  },
  experimental: {
    // 조립도 작업 사진(약 2GB)은 개발 서버 전용(app/api/local-refs 는 Vercel 에서 항상 404, 홈페이지는 Supabase 스토리지를 쓴다).
    // 배포 함수에 딸려 들어가 Vercel Function Storage 10GB 를 채워서 배포 묶음에서만 뺀다(2026-12-03).
    outputFileTracingExcludes: { '/api/local-refs': ['./scripts/**/*'] },
    outputFileTracingIncludes: { '/youtube.html': ['./app/youtube.html/content.html'] },
  },
}
module.exports = nextConfig
