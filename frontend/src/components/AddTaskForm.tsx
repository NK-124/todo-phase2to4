'use client';

import { useState } from 'react';
import { fetchApi } from '@/lib/api'; // Assuming @/lib/api for alias
import toast from 'react-hot-toast'; // Import toast

interface AddTaskFormProps {
  onTaskAdded: () => void; // Callback to refresh task list
  userId: string; // The authenticated user ID
}

export default function AddTaskForm({ onTaskAdded, userId }: AddTaskFormProps) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // userId is now received as a prop

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!title.trim()) {
      setError('Task title cannot be empty.');
      setLoading(false);
      return;
    }
    // userId check is now redundant here as it's a required prop
    // if (!userId) {
    //     setError('User not authenticated.');
    //     setLoading(false);
    //     return;
    // }

    try {
      const taskData = { title, description: description || null };
      await fetchApi(`/users/${userId}/tasks`, {
        method: 'POST',
        body: JSON.stringify(taskData),
      });
      setTitle('');
      setDescription('');
      onTaskAdded(); // Notify parent to refresh
      toast.success('Task added successfully!'); // Display success message
    } catch (err: any) {
      setError(err.message || 'Failed to add task.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4 p-4 bg-white shadow rounded-lg">
      {error && <p className="text-red-500 text-sm mb-4">{error}</p>}
      <div>
        <label htmlFor="title" className="block text-sm font-medium text-black">
          Task Title
        </label>
        <input
          type="text"
          id="title"
          className="mt-1 block w-full border text-black border-gray-500 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          disabled={loading}
          required
        />
      </div>
      <div>
        <label htmlFor="description" className="block text-sm font-medium text-black">
          Description (Optional)
        </label>
        <textarea
          id="description"
          rows={3}
          className="mt-1 block w-full border text-black border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          disabled={loading}
        ></textarea>
      </div>
      <button
        type="submit"
        className="inline-flex justify-center py-2 px-4 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
        disabled={loading}
      >
        {loading ? 'Adding Task...' : 'Add Task'}
      </button>
    </form>
  );
}
