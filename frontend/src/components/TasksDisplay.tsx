'use client';

import { useState, useEffect } from 'react';
import { CheckSquare, Square, Clock, AlertCircle, Plus, RefreshCw, Loader2 } from 'lucide-react';

interface Task {
  id: string;
  content: string;
  status: 'pending' | 'in_progress' | 'completed' | 'cancelled';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  due_date?: string;
  created_at: string;
}

interface TasksDisplayProps {
  identityId: string;
  onTaskCreated?: () => void;
}

export default function TasksDisplay({ identityId, onTaskCreated }: TasksDisplayProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState<'all' | 'pending' | 'completed'>('all');

  // تحميل المهام
  const loadTasks = async () => {
    if (!identityId) return;
    
    setIsLoading(true);
    setError('');
    
    try {
      const response = await fetch(`http://127.0.0.1:8000/v1/tasks/${identityId}?status=${filter === 'all' ? '' : filter}`);
      if (response.ok) {
        const data = await response.json();
        setTasks(data.tasks || []);
      } else {
        setError('فشل في تحميل المهام');
      }
    } catch (err) {
      setError('خطأ في الاتصال بالخادم');
    } finally {
      setIsLoading(false);
    }
  };

  // تحديث حالة المهمة
  const updateTaskStatus = async (taskId: string, newStatus: string) => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/v1/tasks/${taskId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          status: newStatus,
          metadata: { updated_at: new Date().toISOString() }
        }),
      });

      if (response.ok) {
        // تحديث المهام محلياً
        setTasks(prev => prev.map(task => 
          task.id === taskId ? { ...task, status: newStatus as any } : task
        ));
      }
    } catch (err) {
      console.error('خطأ في تحديث المهمة:', err);
    }
  };

  // تحميل المهام عند تغيير الهوية أو الفلتر
  useEffect(() => {
    loadTasks();
  }, [identityId, filter]);

  // تحديث المهام عند إنشاء مهمة جديدة
  useEffect(() => {
    if (onTaskCreated) {
      loadTasks();
    }
  }, [onTaskCreated]);

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'urgent': return 'text-red-600 bg-red-100';
      case 'high': return 'text-orange-600 bg-orange-100';
      case 'medium': return 'text-blue-600 bg-blue-100';
      case 'low': return 'text-gray-600 bg-gray-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'urgent': return <AlertCircle className="h-3 w-3" />;
      case 'high': return <AlertCircle className="h-3 w-3" />;
      default: return null;
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('ar-SA', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const filteredTasks = tasks.filter(task => {
    if (filter === 'all') return true;
    return task.status === filter;
  });

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <CheckSquare className="h-6 w-6 text-green-600" />
          <h2 className="text-xl font-semibold text-gray-800">المهام الذكية</h2>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={loadTasks}
            disabled={isLoading}
            className="p-2 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
            title="تحديث المهام"
          >
            {isLoading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="h-4 w-4" />
            )}
          </button>
        </div>
      </div>

      {/* فلاتر المهام */}
      <div className="flex gap-2 mb-4">
        <button
          onClick={() => setFilter('all')}
          className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
            filter === 'all' 
              ? 'bg-blue-100 text-blue-700' 
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          الكل ({tasks.length})
        </button>
        <button
          onClick={() => setFilter('pending')}
          className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
            filter === 'pending' 
              ? 'bg-yellow-100 text-yellow-700' 
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          المعلقة ({tasks.filter(t => t.status === 'pending').length})
        </button>
        <button
          onClick={() => setFilter('completed')}
          className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
            filter === 'completed' 
              ? 'bg-green-100 text-green-700' 
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          المكتملة ({tasks.filter(t => t.status === 'completed').length})
        </button>
      </div>

      {/* عرض المهام */}
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {isLoading ? (
          <div className="text-center py-8">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-3 text-blue-600" />
            <p className="text-gray-600">جاري تحميل المهام...</p>
          </div>
        ) : error ? (
          <div className="text-center py-8">
            <AlertCircle className="h-8 w-8 mx-auto mb-3 text-red-600" />
            <p className="text-red-600">{error}</p>
            <button
              onClick={loadTasks}
              className="mt-2 px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors"
            >
              إعادة المحاولة
            </button>
          </div>
        ) : filteredTasks.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <CheckSquare className="h-12 w-12 mx-auto mb-3 text-gray-300" />
            <p className="text-sm">لا توجد مهام</p>
            <p className="text-xs text-gray-400 mt-1">
              اكتب "ذكرني ب..." لإنشاء مهمة جديدة
            </p>
          </div>
        ) : (
          filteredTasks.map((task) => (
            <div
              key={task.id}
              className={`p-4 rounded-lg border transition-all ${
                task.status === 'completed'
                  ? 'bg-green-50 border-green-200 opacity-75'
                  : 'bg-white border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="flex items-start gap-3">
                <button
                  onClick={() => updateTaskStatus(
                    task.id, 
                    task.status === 'completed' ? 'pending' : 'completed'
                  )}
                  className="mt-1 text-gray-400 hover:text-green-600 transition-colors"
                >
                  {task.status === 'completed' ? (
                    <CheckSquare className="h-5 w-5 text-green-600" />
                  ) : (
                    <Square className="h-5 w-5" />
                  )}
                </button>
                
                <div className="flex-1 min-w-0">
                  <p className={`text-sm leading-relaxed ${
                    task.status === 'completed' ? 'line-through text-gray-500' : 'text-gray-800'
                  }`}>
                    {task.content}
                  </p>
                  
                  <div className="flex items-center gap-2 mt-2">
                    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(task.priority)}`}>
                      {getPriorityIcon(task.priority)}
                      {task.priority === 'urgent' ? 'عاجل' :
                       task.priority === 'high' ? 'مهم' :
                       task.priority === 'medium' ? 'متوسط' : 'منخفض'}
                    </span>
                    
                    {task.due_date && (
                      <span className="inline-flex items-center gap-1 text-xs text-gray-500">
                        <Clock className="h-3 w-3" />
                        {formatDate(task.due_date)}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* معلومات إضافية */}
      {tasks.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>إجمالي المهام: {tasks.length}</span>
            <span>مكتملة: {tasks.filter(t => t.status === 'completed').length}</span>
          </div>
        </div>
      )}
    </div>
  );
}
