// frontend/src/components/TaskItem.tsx
'use client';

import React, { useState } from 'react'; // Added useState

interface TaskItemProps {
  task: {
    id: string;
    title: string;
    description: string | null;
    is_completed: boolean;
  };
  onToggleComplete: (taskId: string, isCompleted: boolean) => void;
  onDelete: (taskId: string) => void;
  onUpdate: (taskId: string, title: string, description: string | null) => void; // Added onUpdate
}

export default function TaskItem({ task, onToggleComplete, onDelete, onUpdate }: TaskItemProps) {
  const [isEditing, setIsEditing] = useState(false); // State for edit mode
  const [editedTitle, setEditedTitle] = useState(task.title);
  const [editedDescription, setEditedDescription] = useState(task.description);

  const handleUpdate = () => {
    if (editedTitle.trim()) {
      onUpdate(task.id, editedTitle, editedDescription);
      setIsEditing(false);
    }
  };

  return (
    <li className="bg-white p-4 shadow rounded-lg flex items-center justify-between">
      <div className="flex items-center flex-grow"> {/* Added flex-grow */}
        <input
          type="checkbox"
          checked={task.is_completed}
          onChange={() => onToggleComplete(task.id, !task.is_completed)}
          className="mr-3 h-5 w-5 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
        />
        {isEditing ? (
          <div className="flex flex-col flex-grow"> {/* Added flex-col flex-grow */}
            <input
              type="text"
              value={editedTitle}
              onChange={(e) => setEditedTitle(e.target.value)}
              className="text-lg font-medium border-b-2 border-indigo-500 focus:outline-none"
              autoFocus
            />
            <textarea
              value={editedDescription || ''}
              onChange={(e) => setEditedDescription(e.target.value)}
              className="text-sm text-gray-600 border-b-2 border-indigo-500 focus:outline-none mt-1"
              rows={1}
            />
          </div>
        ) : (
          <div className={task.is_completed ? 'line-through text-gray-500' : 'text-gray-900'}>
            <h3 className="text-lg font-medium">{task.title}</h3>
            {task.description && <p className="text-sm text-gray-600">{task.description}</p>}
          </div>
        )}
      </div>
      <div className="flex items-center ml-4"> {/* Added ml-4 */}
        {isEditing ? (
          <>
            <button
              onClick={handleUpdate}
              className="px-3 py-1 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 mr-2"
            >
              Save
            </button>
            <button
              onClick={() => setIsEditing(false)}
              className="px-3 py-1 border border-transparent text-sm font-medium rounded-md text-gray-700 bg-gray-200 hover:bg-gray-300 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500"
            >
              Cancel
            </button>
          </>
        ) : (
          <>
            <button
              onClick={() => setIsEditing(true)}
              className="px-3 py-1 border border-transparent text-sm font-medium rounded-md text-black bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 mr-2"
            >
              Edit
            </button>
            <button
              onClick={() => onDelete(task.id)}
              className="px-3 py-1 border border-transparent text-sm font-medium rounded-md text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
            >
              Delete
            </button>
          </>
        )}
      </div>
    </li>
  );
}
