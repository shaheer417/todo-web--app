/**
 * Authentication hook for managing user state
 */
'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { signIn as apiSignIn, signUp as apiSignUp, signOut as apiSignOut, getCurrentUser, isAuthenticated } from '@/lib/api/auth'
import { User } from '@/types/auth'

export function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const router = useRouter()

  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    try {
      if (isAuthenticated()) {
        const userData = await getCurrentUser()
        setUser(userData)
      } else {
        setUser(null)
      }
    } catch (error) {
      setUser(null)
    } finally {
      setIsLoading(false)
    }
  }

  const signUp = async (email: string, password: string) => {
    const response = await apiSignUp(email, password)
    setUser(response.user)
    router.push('/dashboard')
  }

  const signIn = async (email: string, password: string) => {
    const response = await apiSignIn(email, password)
    setUser(response.user)
    router.push('/dashboard')
  }

  const signOut = async () => {
    await apiSignOut()
    setUser(null)
    router.push('/auth/signin')
  }

  return {
    user,
    isLoading,
    isAuthenticated: !!user,
    signUp,
    signIn,
    signOut,
    refresh: checkAuth,
  }
}
