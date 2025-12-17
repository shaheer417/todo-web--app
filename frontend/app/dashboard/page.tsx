/**
 * Dashboard page - main task management interface
 */
'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthContext } from '@/components/auth/AuthProvider'
import { Task } from '@/types/task'
import { getTasks, createTask, updateTask, toggleTaskCompletion, deleteTask } from '@/lib/api/tasks'
import TaskForm from '@/components/tasks/TaskForm'
import TaskList from '@/components/tasks/TaskList'

export default function DashboardPage() {
  const { user, isLoading: authLoading, isAuthenticated, signOut } = useAuthContext()
  const router = useRouter()

  const [tasks, setTasks] = useState<Task[]>([])
  const [isLoadingTasks, setIsLoadingTasks] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push('/auth/signin')
    } else if (!authLoading && isAuthenticated && user) {
      fetchTasks()
    }
  }, [authLoading, isAuthenticated, user, router])

  const fetchTasks = async () => {
    if (!user) return

    setIsLoadingTasks(true)
    setError(null)
    try {
      const data = await getTasks(user.id)
      setTasks(data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch tasks')
    } finally {
      setIsLoadingTasks(false)
    }
  }

  const handleCreateTask = async (description: string) => {
    if (!user) return

    const newTask = await createTask(user.id, { description })
    setTasks(prev => [newTask, ...prev])
  }

  const handleToggleTask = async (taskId: number) => {
    if (!user) return

    const updatedTask = await toggleTaskCompletion(user.id, taskId)
    setTasks(prev => prev.map(task => task.id === taskId ? updatedTask : task))
  }

  const handleEditTask = async (taskId: number, description: string) => {
    if (!user) return

    const updatedTask = await updateTask(user.id, taskId, { description })
    setTasks(prev => prev.map(task => task.id === taskId ? updatedTask : task))
  }

  const handleDeleteTask = async (taskId: number) => {
    if (!user) return

    await deleteTask(user.id, taskId)
    setTasks(prev => prev.filter(task => task.id !== taskId))
  }

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  if (!isAuthenticated) {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-gray-900">Todo App</h1>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-gray-700">{user?.email}</span>
              <button
                onClick={() => signOut()}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
              >
                Sign Out
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Create New Task</h2>
          <TaskForm onSubmit={handleCreateTask} />
        </div>

        <div className="bg-white rounded-lg shadow-sm p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">My Tasks</h2>

          {error && (
            <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          <TaskList
            tasks={tasks}
            isLoading={isLoadingTasks}
            onToggle={handleToggleTask}
            onEdit={handleEditTask}
            onDelete={handleDeleteTask}
          />
        </div>
      </main>
    </div>
  )
}
