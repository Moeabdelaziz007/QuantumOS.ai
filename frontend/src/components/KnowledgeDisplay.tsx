'use client';

import { useState, useEffect } from 'react';
import { BookOpen, RefreshCw, Loader2 } from 'lucide-react';

interface KnowledgeDisplayProps {
  identityId: string;
  onRefresh: () => void;
}

interface KnowledgeItem {
  id: string;
  content: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

interface KnowledgeResponse {
  identity_id: string;
  knowledge: KnowledgeItem[];
  total_count: number;
}

export default function KnowledgeDisplay({ identityId, onRefresh }: KnowledgeDisplayProps) {
  const [knowledge, setKnowledge] = useState<KnowledgeItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchKnowledge = async () => {
      if (!identityId) return;

      setIsLoading(true);
      setError('');

      try {
        const response = await fetch(`http://127.0.0.1:8000/v1/knowledge/${identityId}`);
        
        if (response.ok) {
          const data: KnowledgeResponse = await response.json();
          setKnowledge(data.knowledge);
        } else {
          const errorData = await response.json();
          setError(`خطأ: ${errorData.detail || 'فشل في تحميل المعرفة'}`);
        }
      } catch {
        setError('خطأ في الاتصال بالخادم');
      } finally {
        setIsLoading(false);
      }
    };

    fetchKnowledge();
  }, [identityId]);

  const handleRefresh = () => {
    const fetchKnowledge = async () => {
      if (!identityId) return;

      setIsLoading(true);
      setError('');

      try {
        const response = await fetch(`http://127.0.0.1:8000/v1/knowledge/${identityId}`);
        
        if (response.ok) {
          const data: KnowledgeResponse = await response.json();
          setKnowledge(data.knowledge);
        } else {
          const errorData = await response.json();
          setError(`خطأ: ${errorData.detail || 'فشل في تحميل المعرفة'}`);
        }
      } catch {
        setError('خطأ في الاتصال بالخادم');
      } finally {
        setIsLoading(false);
      }
    };

    fetchKnowledge();
    onRefresh();
  };

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString('ar-SA', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return dateString;
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <BookOpen className="h-6 w-6 text-blue-600" />
          <h2 className="text-xl font-semibold text-gray-800">المعرفة المحفوظة</h2>
        </div>
        <button
          onClick={handleRefresh}
          disabled={isLoading}
          className="p-2 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
        </button>
      </div>
      
      {isLoading && (
        <div className="flex items-center justify-center py-8">
          <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
          <span className="ml-2 text-gray-600">جاري التحميل...</span>
        </div>
      )}
      
      {error && (
        <div className="p-3 bg-red-100 text-red-700 border border-red-200 rounded-lg text-sm">
          {error}
        </div>
      )}
      
      {!isLoading && !error && knowledge.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          <BookOpen className="h-12 w-12 mx-auto mb-4 text-gray-300" />
          <p>لا توجد معرفة محفوظة بعد</p>
          <p className="text-sm">أضف معرفة جديدة لتبدأ التفاعل مع QuantumOS.ai</p>
        </div>
      )}
      
      {!isLoading && !error && knowledge.length > 0 && (
        <div className="space-y-4">
          <div className="text-sm text-gray-600 mb-4">
            إجمالي المعرفة: {knowledge.length} عنصر
          </div>
          
          <div className="space-y-3">
            {knowledge.map((item, index) => (
              <div key={item.id} className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium">
                      {index + 1}
                    </div>
                    <span className="text-sm text-gray-500">
                      {formatDate(item.created_at)}
                    </span>
                  </div>
                </div>
                
                <p className="text-gray-800 leading-relaxed mb-3">{item.content}</p>
                
                {item.metadata && Object.keys(item.metadata).length > 0 && (
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(item.metadata).map(([key, value]) => (
                      <span key={key} className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                        {key}: {String(value)}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
