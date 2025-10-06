'use client';

import { useState } from 'react';
import { BookOpen, Plus, Loader2 } from 'lucide-react';

interface KnowledgeInputProps {
  identityId: string;
  onKnowledgeAdded: () => void;
}

export default function KnowledgeInput({ identityId, onKnowledgeAdded }: KnowledgeInputProps) {
  const [content, setContent] = useState('');
  const [metadata, setMetadata] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!content.trim() || !identityId) return;

    setIsLoading(true);
    setMessage('');

    try {
      const response = await fetch('http://127.0.0.1:8000/v1/knowledge/embed', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          identity_id: identityId,
          content: content.trim(),
          metadata: metadata.trim() ? JSON.parse(metadata) : {}
        }),
      });

      if (response.ok) {
        await response.json();
        setMessage('✓ تم حفظ المعرفة بنجاح');
        setContent('');
        setMetadata('');
        onKnowledgeAdded();
      } else {
        const error = await response.json();
        setMessage(`خطأ: ${error.detail || 'فشل في حفظ المعرفة'}`);
      }
    } catch {
      setMessage('خطأ في الاتصال بالخادم');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center gap-3 mb-4">
        <BookOpen className="h-6 w-6 text-green-600" />
        <h2 className="text-xl font-semibold text-gray-800">إضافة معرفة</h2>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="content" className="block text-sm font-medium text-gray-700 mb-2">
            المحتوى
          </label>
          <textarea
            id="content"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="أدخل المعرفة التي تريد حفظها..."
            rows={4}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 transition-colors resize-none"
            required
          />
        </div>
        
        <div>
          <label htmlFor="metadata" className="block text-sm font-medium text-gray-700 mb-2">
            البيانات الإضافية (JSON - اختياري)
          </label>
          <input
            id="metadata"
            type="text"
            value={metadata}
            onChange={(e) => setMetadata(e.target.value)}
            placeholder='{"source": "user_input", "category": "professional"}'
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 transition-colors"
          />
        </div>
        
        <button
          type="submit"
          disabled={!content.trim() || !identityId || isLoading}
          className="w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              جاري الحفظ...
            </>
          ) : (
            <>
              <Plus className="h-4 w-4" />
              حفظ المعرفة
            </>
          )}
        </button>
        
        {message && (
          <div className={`p-3 rounded-lg text-sm ${
            message.includes('✓') 
              ? 'bg-green-100 text-green-700 border border-green-200' 
              : 'bg-red-100 text-red-700 border border-red-200'
          }`}>
            {message}
          </div>
        )}
      </form>
    </div>
  );
}
