/**
 * Individual task item component
 */
'use client'

import { Task } from '@/types/task'
import { useState } from 'react'
import Link from 'next/link'

interface TaskItemProps {
  task: Task
  onToggle: (taskId: number) => Promise<void>
  onDelete: (taskId: number) => Promise<void>
  onEdit?: (taskId: number, description: string) => Promise<void>
}

export default function TaskItem({ task, onToggle, onDelete, onEdit }: TaskItemProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [editedDescription, setEditedDescription] = useState(task.description)
  const [isLoading, setIsLoading] = useState(false)

  const handleToggle = async () => {
    setIsLoading(true)
    try {
      await onToggle(task.id)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDelete = async () => {
    if (confirm('Are you sure you want to delete this task?')) {
      setIsLoading(true)
      try {
        await onDelete(task.id)
      } finally {
        setIsLoading(false)
      }
    }
  }

  const handleEdit = async () => {
    if (!onEdit) return

    if (editedDescription.trim() === task.description) {
      setIsEditing(false)
      return
    }

    if (!editedDescription.trim()) {
      setEditedDescription(task.description)
      setIsEditing(false)
      return
    }

    setIsLoading(true)
    try {
      await onEdit(task.id, editedDescription.trim())
      setIsEditing(false)
    } catch (err) {
      setEditedDescription(task.description)
    } finally {
      setIsLoading(false)
    }
  }

  const handleCancelEdit = () => {
    setEditedDescription(task.description)
    setIsEditing(false)
  }

  return (
    <div className={`flex items-center gap-3 p-4 bg-white border border-gray-200 rounded-lg hover:shadow-md transition-shadow ${isLoading ? 'opacity-50' : ''}`}>
      <input
        type="checkbox"
        checked={task.completed}
        onChange={handleToggle}
        disabled={isLoading}
        className="w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500 cursor-pointer disabled:cursor-not-allowed"
      />

      {isEditing ? (
        <div className="flex-1 flex gap-2">
          <input
            type="text"
            value={editedDescription}
            onChange={(e) => setEditedDescription(e.target.value)}
            maxLength={1000}
            disabled={isLoading}
            className="flex-1 px-3 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            autoFocus
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleEdit()
              if (e.key === 'Escape') handleCancelEdit()
            }}
          />
          <button
            onClick={handleEdit}
            disabled={isLoading}
            className="px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700 disabled:opacity-50"
          >
            Save
          </button>
          <button
            onClick={handleCancelEdit}
            disabled={isLoading}
            className="px-3 py-1 bg-gray-600 text-white text-sm rounded hover:bg-gray-700 disabled:opacity-50"
          >
            Cancel
          </button>
        </div>
      ) : (
        <>
          <span className={`flex-1 ${task.completed ? 'line-through text-gray-500' : 'text-gray-900'}`}>
            {task.description}
          </span>

          <div className="flex gap-2">
            <Link
              href={`/tasks/${task.id}`}
              className="px-3 py-1 text-sm text-gray-600 hover:bg-gray-50 rounded"
            >
              View
            </Link>
            {onEdit && (
              <button
                onClick={() => setIsEditing(true)}
                disabled={isLoading}
                className="px-3 py-1 text-sm text-blue-600 hover:bg-blue-50 rounded disabled:opacity-50"
              >
                Edit
              </button>
            )}
            <button
              onClick={handleDelete}
              disabled={isLoading}
              className="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded disabled:opacity-50"
            >
              Delete
            </button>
          </div>
        </>
      )}
    </div>
  )
}
