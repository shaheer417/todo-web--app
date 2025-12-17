/**
 * Next.js middleware for route protection
 */
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const token = request.cookies.get('access_token')?.value ||
                (request.headers.get('cookie')?.match(/access_token=([^;]+)/)?.[1])

  // Check localStorage token via cookie (client-side)
  const isAuthPage = request.nextUrl.pathname.startsWith('/auth')
  const isDashboard = request.nextUrl.pathname.startsWith('/dashboard')
  const isRoot = request.nextUrl.pathname === '/'

  // Redirect root to signin if not authenticated
  if (isRoot && !token) {
    return NextResponse.redirect(new URL('/auth/signin', request.url))
  }

  // Redirect root to dashboard if authenticated
  if (isRoot && token) {
    return NextResponse.redirect(new URL('/dashboard', request.url))
  }

  // Redirect to signin if accessing protected route without token
  if (isDashboard && !token) {
    return NextResponse.redirect(new URL('/auth/signin', request.url))
  }

  // Redirect to dashboard if accessing auth pages with valid token
  if (isAuthPage && token) {
    return NextResponse.redirect(new URL('/dashboard', request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: ['/', '/dashboard/:path*', '/auth/:path*'],
}
