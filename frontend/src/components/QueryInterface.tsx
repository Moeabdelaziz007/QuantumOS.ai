'use client';

import { useState } from 'react';
import { Search, MessageSquare, Loader2, Brain } from 'lucide-react';

interface QueryInterfaceProps {
  identityId: string;
  conversationId: string | null;
  onNewConversation: () => void;
  onMessageAdded: (role: 'user' | 'assistant', content: string) => void;
  isNewConversation: boolean;
  onOrbStateChange: (thinking: boolean, response: boolean) => void;
}

interface QueryResult {
  id: string;
  content: string;
  similarity: number;
  metadata: Record<string, unknown>;
}

interface QueryResponse {
  results: QueryResult[];
  query_text: string;
  total_results: number;
}

export default function QueryInterface({ 
  identityId, 
  conversationId, 
  onNewConversation, 
  onMessageAdded, 
  isNewConversation,
  onOrbStateChange
}: QueryInterfaceProps) {
  const [query, setQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<QueryResponse | null>(null);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || !identityId) return;

    setIsLoading(true);
    setError('');
    setResults(null);
    
    // تحديث حالة الجرم السماوي - بدء التفكير
    onOrbStateChange(true, false);

    try {
      // إنشاء محادثة جديدة إذا لم تكن موجودة
      let currentConversationId = conversationId;
      if (isNewConversation) {
        await onNewConversation();
        // انتظار قليل لإنشاء المحادثة
        await new Promise(resolve => setTimeout(resolve, 500));
        currentConversationId = conversationId;
      }

      // إضافة رسالة المستخدم إلى المحادثة
      if (currentConversationId) {
        await onMessageAdded('user', query.trim());
      }

      // إرسال الاستعلام مع السياق
      const response = await fetch('http://127.0.0.1:8000/v1/knowledge/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          identity_id: identityId,
          query_text: query.trim(),
          conversation_id: currentConversationId,
          limit: 5,
          threshold: 0.7
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setResults(data);
        
        // تحديث حالة الجرم السماوي - تمت الإجابة
        onOrbStateChange(false, true);
        
        // إضافة إجابة المساعد إلى المحادثة
        if (currentConversationId && data.results.length > 0) {
          const assistantResponse = data.results.map((r: QueryResult) => r.content).join('\n\n');
          await onMessageAdded('assistant', assistantResponse);
        }
      } else {
        const errorData = await response.json();
        setError(`خطأ: ${errorData.detail || 'فشل في البحث'}`);
      }
    } catch (error) {
      console.error('خطأ في الاستعلام:', error);
      setError('خطأ في الاتصال بالخادم');
      // إعادة تعيين حالة الجرم السماوي عند الخطأ
      onOrbStateChange(false, false);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <Search className="h-6 w-6 text-purple-600" />
          <h2 className="text-xl font-semibold text-gray-800">الاستعلام الذكي</h2>
        </div>
        
        {conversationId && (
          <div className="flex items-center gap-2 text-sm text-gray-500">
            <MessageSquare className="h-4 w-4" />
            <span>محادثة نشطة</span>
          </div>
        )}
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
            السؤال
          </label>
          <input
            id="query"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="ما هي اهتماماتي المهنية؟"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-purple-500 transition-colors"
            required
          />
        </div>
        
        <button
          type="submit"
          disabled={!query.trim() || !identityId || isLoading}
          className="w-full bg-purple-600 text-white py-3 px-4 rounded-lg hover:bg-purple-700 focus:ring-2 focus:ring-purple-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              جاري البحث...
            </>
          ) : (
            <>
              <Search className="h-4 w-4" />
              اسأل QuantumOS.ai
            </>
          )}
        </button>
      </form>
      
      {error && (
        <div className="mt-4 p-3 bg-red-100 text-red-700 border border-red-200 rounded-lg text-sm">
          {error}
        </div>
      )}
      
      {results && (
        <div className="mt-6 space-y-4">
          <div className="flex items-center gap-2 text-sm text-gray-600">
            <Brain className="h-4 w-4" />
            <span>تم العثور على {results.total_results} نتيجة</span>
          </div>
          
          <div className="space-y-3">
            {results.results.map((result, index) => (
              <div key={result.id} className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <MessageSquare className="h-4 w-4 text-gray-500" />
                    <span className="text-sm font-medium text-gray-700">النتيجة {index + 1}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                    <span className="text-xs text-gray-500">
                      {Math.round(result.similarity * 100)}% تطابق
                    </span>
                  </div>
                </div>
                <p className="text-gray-800 leading-relaxed">{result.content}</p>
                {result.metadata && Object.keys(result.metadata).length > 0 && (
                  <div className="mt-2 pt-2 border-t border-gray-200">
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(result.metadata).map(([key, value]) => (
                        <span key={key} className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                          {key}: {String(value)}
                        </span>
                      ))}
                    </div>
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
