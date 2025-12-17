/**
 * Task creation form component
 */
'use client'

import { useState, FormEvent } from 'react'

interface TaskFormProps {
  onSubmit: (description: string) => Promise<void>
  isLoading?: boolean
}

export default function TaskForm({ onSubmit, isLoading = false }: TaskFormProps) {
  const [description, setDescription] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!description.trim()) {
      setError('Please enter a task description')
      return
    }

    if (description.length > 1000) {
      setError('Task description must be less than 1000 characters')
      return
    }

    try {
      await onSubmit(description.trim())
      setDescription('') // Clear form on success
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create task')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
          New Task
        </label>
        <div className="flex gap-2">
          <input
            id="description"
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="What do you need to do?"
            maxLength={1000}
            disabled={isLoading}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed"
          />
          <button
            type="submit"
            disabled={isLoading || !description.trim()}
            className="px-6 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isLoading ? 'Adding...' : 'Add Task'}
          </button>
        </div>
        {error && (
          <p className="mt-2 text-sm text-red-600">{error}</p>
        )}
      </div>
    </form>
  )
}
