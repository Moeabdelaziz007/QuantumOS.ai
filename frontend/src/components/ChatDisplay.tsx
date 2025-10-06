'use client';

import { useState, useEffect } from 'react';
import { MessageSquare, User, Bot, Plus, History, Loader2 } from 'lucide-react';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
}

interface ChatDisplayProps {
  messages: Message[];
  conversationId: string | null;
  onLoadHistory: (conversationId: string) => void;
  onNewConversation: () => void;
  isNewConversation: boolean;
}

export default function ChatDisplay({ 
  messages, 
  conversationId, 
  onLoadHistory, 
  onNewConversation, 
  isNewConversation 
}: ChatDisplayProps) {
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);

  // تحميل تاريخ المحادثة عند تغيير معرف المحادثة
  useEffect(() => {
    if (conversationId && !isNewConversation) {
      setIsLoadingHistory(true);
      onLoadHistory(conversationId);
      setTimeout(() => setIsLoadingHistory(false), 1000);
    }
  }, [conversationId, isNewConversation, onLoadHistory]);

  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString('ar-SA', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <MessageSquare className="h-6 w-6 text-blue-600" />
          <h2 className="text-xl font-semibold text-gray-800">المحادثة الذكية</h2>
        </div>
        
        <div className="flex items-center gap-2">
          {conversationId && (
            <button
              onClick={() => onLoadHistory(conversationId)}
              disabled={isLoadingHistory}
              className="p-2 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
              title="تحديث المحادثة"
            >
              {isLoadingHistory ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <History className="h-4 w-4" />
              )}
            </button>
          )}
          
          <button
            onClick={onNewConversation}
            className="p-2 text-gray-500 hover:text-green-600 hover:bg-green-50 rounded-lg transition-colors"
            title="محادثة جديدة"
          >
            <Plus className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* حالة المحادثة */}
      <div className="mb-4">
        {isNewConversation ? (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
            <div className="flex items-center gap-2 text-yellow-800">
              <MessageSquare className="h-4 w-4" />
              <span className="text-sm font-medium">ابدأ محادثة جديدة</span>
            </div>
            <p className="text-xs text-yellow-700 mt-1">
              اكتب سؤالك في مربع الاستعلام لبدء محادثة ذكية
            </p>
          </div>
        ) : (
          <div className="bg-green-50 border border-green-200 rounded-lg p-3">
            <div className="flex items-center gap-2 text-green-800">
              <MessageSquare className="h-4 w-4" />
              <span className="text-sm font-medium">محادثة نشطة</span>
            </div>
            <p className="text-xs text-green-700 mt-1">
              المحادثة جارية - يمكنك طرح أسئلة المتابعة
            </p>
          </div>
        )}
      </div>

      {/* عرض الرسائل */}
      <div className="space-y-4 max-h-96 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <MessageSquare className="h-12 w-12 mx-auto mb-3 text-gray-300" />
            <p className="text-sm">لا توجد رسائل في هذه المحادثة</p>
            <p className="text-xs text-gray-400 mt-1">
              ابدأ بطرح سؤال لبدء المحادثة
            </p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex gap-3 ${
                message.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              {message.role === 'assistant' && (
                <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <Bot className="h-4 w-4 text-blue-600" />
                </div>
              )}
              
              <div
                className={`max-w-xs lg:max-w-md px-4 py-3 rounded-lg ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                <p className="text-sm leading-relaxed">{message.content}</p>
                <p
                  className={`text-xs mt-2 ${
                    message.role === 'user' ? 'text-blue-100' : 'text-gray-500'
                  }`}
                >
                  {formatTime(message.created_at)}
                </p>
              </div>
              
              {message.role === 'user' && (
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <User className="h-4 w-4 text-green-600" />
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {/* معلومات المحادثة */}
      {conversationId && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>معرف المحادثة: {conversationId.slice(0, 8)}...</span>
            <span>{messages.length} رسالة</span>
          </div>
        </div>
      )}
    </div>
  );
}
