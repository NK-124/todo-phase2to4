'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { isAuthenticated, getUserIdFromToken, removeClientSideUserId } from '@/lib/auth';
import { fetchApi } from '@/lib/api'; // Added import for fetchApi
import AddTaskForm from '@/components/AddTaskForm';
import TaskItem from '@/components/TaskItem'; // Added import for TaskItem
import toast from 'react-hot-toast'; // Import toast

interface Task {
  id: string;
  title: string;
  description: string | null;
  is_completed: boolean;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export default function DashboardPage() {
  const router = useRouter();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isPageLoading, setIsPageLoading] = useState(true); // New state for initial page loading
  const [error, setError] = useState('');
  const [currentUserId, setCurrentUserId] = useState<string | null>(null); // State to store the user ID

  // fetchTasks now uses currentUserId from state, but can also accept a direct userId
  const fetchTasks = useCallback(async (explicitUserId?: string) => {
    const idToUse = explicitUserId || currentUserId;
    if (!idToUse) { // Ensure idToUse is available
      // setIsPageLoading(false); // Stop page loading if no user ID
      return;
    }
    
    // setLoading is now only for internal fetch state, not full screen
    // setLoading(true); // Removed global loading for individual fetches
    setError('');
    try {
      const data = await fetchApi(`/users/${idToUse}/tasks/`); 
      setTasks(data);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch tasks.');
    } finally {
      // setLoading(false); // Removed global loading for individual fetches
    }
  }, [currentUserId]); // fetchTasks depends on currentUserId

  useEffect(() => {
    // Client-side check for user ID cookie
    const userId = getUserIdFromToken();
    if (!userId) {
      router.push('/login');
    } else {
      setCurrentUserId(userId);
      fetchTasks(userId);
      setIsPageLoading(false);
    }
  }, [router, fetchTasks]);

  const handleLogout = async () => {
    try {
      await fetchApi('/auth/logout', { method: 'POST' });
      removeClientSideUserId(); // Clear client-side user ID cookie
      router.push('/login');
    } catch (err: any) {
      console.error("Logout failed:", err);
      setError(err.message || 'Logout failed.');
    }
  };

  const handleTaskAdded = () => {
    fetchTasks(); // Refresh tasks after a new one is added, now without argument
  };

  const handleToggleComplete = async (taskId: string, isCompleted: boolean) => {
    if (!currentUserId) {
      setError("User ID not available.");
      return;
    }
    setError('');
    try {
      await fetchApi(`/users/${currentUserId}/tasks/${taskId}/complete`, {
        method: 'PATCH',
        body: JSON.stringify({ is_completed: isCompleted }),
      });
      fetchTasks(); // Refresh tasks after update, now without argument
      toast.success('Task completion updated!');
    } catch (err: any) {
      setError(err.message || 'Failed to update task completion status.');
    }
  };

  const handleDeleteTask = async (taskId: string) => {
    if (!currentUserId) {
      setError("User ID not available.");
      return;
    }
    setError('');
    try {
      await fetchApi(`/users/${currentUserId}/tasks/${taskId}`, {
        method: 'DELETE',
      });
      fetchTasks(); // Refresh tasks after deletion, now without argument
      toast.success('Task deleted successfully!');
    } catch (err: any) {
      setError(err.message || 'Failed to delete task.');
    }
  };

  const handleUpdateTask = async (taskId: string, title: string, description: string | null) => {
    if (!currentUserId) {
      setError("User ID not available.");
      return;
    }
    setError('');
    try {
      await fetchApi(`/users/${currentUserId}/tasks/${taskId}`, {
        method: 'PUT',
        body: JSON.stringify({ title, description }),
      });
      fetchTasks(); // Refresh tasks after update, now without argument
    } catch (err: any) {
      setError(err.message || 'Failed to update task.');
    }
  };


  if (isPageLoading) {
    return <div className="min-h-screen flex items-center justify-center">Loading tasks...</div>;
  }

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Your Dashboard</h1>
          <div className="flex space-x-4">
            <button
              onClick={() => router.push('/chat')}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              Go to Chat
            </button>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </div>

        {error && <p className="text-red-500 text-sm mb-4">{error}</p>}

        <div className="mb-8">
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">Add New Task</h2>
          {currentUserId && <AddTaskForm onTaskAdded={handleTaskAdded} userId={currentUserId} />}
        </div>

        <div>
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">Your Tasks</h2>

          {/* Incomplete Tasks Section */}
          <h3 className="text-xl font-semibold text-gray-700 mt-8 mb-3">Incomplete Tasks</h3>
          {tasks.filter(task => !task.is_completed).length === 0 ? (
            <p className="text-gray-600">No incomplete tasks.</p>
          ) : (
            <ul className="space-y-3">
              {tasks.filter(task => !task.is_completed).map((task) => (
                <TaskItem
                  key={task.id}
                  task={task}
                  onToggleComplete={handleToggleComplete}
                  onDelete={handleDeleteTask}
                  onUpdate={handleUpdateTask}
                />
              ))}
            </ul>
          )}

          {/* Completed Tasks Section */}
          <h3 className="text-xl font-semibold text-gray-700 mt-8 mb-3">Completed Tasks</h3>
          {tasks.filter(task => task.is_completed).length === 0 ? (
            <p className="text-gray-600">No completed tasks.</p>
          ) : (
            <ul className="space-y-3">
              {tasks.filter(task => task.is_completed).map((task) => (
                <TaskItem
                  key={task.id}
                  task={task}
                  onToggleComplete={handleToggleComplete}
                  onDelete={handleDeleteTask}
                  onUpdate={handleUpdateTask}
                />
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
