'use client';

import { useState } from 'react';
import IdentityInput from '@/components/IdentityInput';
import KnowledgeInput from '@/components/KnowledgeInput';
import QueryInterface from '@/components/QueryInterface';
import KnowledgeDisplay from '@/components/KnowledgeDisplay';
import ChatDisplay from '@/components/ChatDisplay';
import QuantumOrb from '@/components/QuantumOrb';
import TasksDisplay from '@/components/TasksDisplay';
import KnowledgeGraph from '@/components/KnowledgeGraph';
import { Brain, Sparkles } from 'lucide-react';
import ToastContainer, { useToast } from '@/components/Toast';
import LoadingSpinner from '@/components/LoadingSpinner';
import API_ENDPOINTS from '@/config/api';

// أنواع البيانات للمحادثات
export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
}

export interface Conversation {
  id: string;
  identity_id: string;
  title: string;
  created_at: string;
}

export default function Home() {
  const [identityId, setIdentityId] = useState('9a1d9522-16e7-4611-a2d9-f4e82bdd0573');
  const [refreshKey, setRefreshKey] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const { toasts, removeToast, showSuccess, showError, showWarning, showInfo } = useToast();
  
  // حالة المحادثات الجديدة
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isNewConversation, setIsNewConversation] = useState(true);
  
  // حالة الجرم السماوي الكمي
  const [isThinking, setIsThinking] = useState(false);
  const [hasResponse, setHasResponse] = useState(false);
  
  // حالة المهام
  const [taskCreated, setTaskCreated] = useState(0);
  
  // حالة الرسم البياني المعرفي
  const [selectedGraphNode, setSelectedGraphNode] = useState<any>(null);

  const handleIdentityChange = (newIdentityId: string) => {
    setIdentityId(newIdentityId);
    // إعادة تعيين المحادثة عند تغيير الهوية
    setConversationId(null);
    setMessages([]);
    setIsNewConversation(true);
  };

  const handleKnowledgeAdded = () => {
    setRefreshKey(prev => prev + 1);
  };

  // دالة إنشاء محادثة جديدة
  const createNewConversation = async (): Promise<string | null> => {
    setIsLoading(true);
    try {
      const response = await fetch(API_ENDPOINTS.CREATE_CONVERSATION, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          identity_id: identityId,
          title: 'محادثة جديدة'
        }),
      });

      if (response.ok) {
        const data = await response.json();
        showSuccess('تم إنشاء محادثة جديدة بنجاح!');
        return data.id;
      } else {
        throw new Error('فشل في إنشاء المحادثة');
      }
    } catch (error) {
      console.error('خطأ في إنشاء المحادثة:', error);
      showError('فشل في إنشاء المحادثة. يرجى المحاولة مرة أخرى.');
      return null;
    } finally {
      setIsLoading(false);
    }
  };

  // دالة إضافة رسالة إلى المحادثة
  const addMessageToConversation = async (role: 'user' | 'assistant', content: string) => {
    if (!conversationId) return;

    try {
      const response = await fetch(API_ENDPOINTS.ADD_MESSAGE(conversationId), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          role,
          content,
          metadata: {}
        }),
      });

      if (response.ok) {
        const data = await response.json();
        const newMessage: Message = {
          id: data.id,
          role: data.role,
          content: data.content,
          created_at: data.created_at
        };
        setMessages(prev => [...prev, newMessage]);
        showSuccess('تم إرسال الرسالة بنجاح!');
      } else {
        throw new Error('فشل في إرسال الرسالة');
      }
    } catch (error) {
      console.error('خطأ في إضافة الرسالة:', error);
      showError('فشل في إرسال الرسالة. يرجى المحاولة مرة أخرى.');
    }
  };

  // دالة استرجاع تاريخ المحادثة
  const loadConversationHistory = async (convId: string) => {
    try {
      const response = await fetch(API_ENDPOINTS.GET_CONVERSATION(convId));
      if (response.ok) {
        const data = await response.json();
        const conversationMessages: Message[] = data.messages.map((msg: { id: string; role: string; content: string; created_at: string }) => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
          created_at: msg.created_at
        }));
        setMessages(conversationMessages);
        showSuccess('تم تحميل تاريخ المحادثة بنجاح!');
      } else {
        throw new Error('فشل في تحميل تاريخ المحادثة');
      }
    } catch (error) {
      console.error('خطأ في استرجاع تاريخ المحادثة:', error);
      showError('فشل في تحميل تاريخ المحادثة. يرجى المحاولة مرة أخرى.');
    }
  };

  // دالة بدء محادثة جديدة
  const startNewConversation = async () => {
    const newConvId = await createNewConversation();
    if (newConvId) {
      setConversationId(newConvId);
      setMessages([]);
      setIsNewConversation(false);
    }
  };

  // دالة تحديث حالة الجرم السماوي
  const updateOrbState = (thinking: boolean, response: boolean) => {
    setIsThinking(thinking);
    setHasResponse(response);
  };

  // دالة تحديث حالة المهام
  const handleTaskCreated = () => {
    setTaskCreated(prev => prev + 1);
  };

  // دالة معالجة النقر على عقدة الرسم البياني
  const handleGraphNodeClick = (node: any) => {
    setSelectedGraphNode(node);
    console.log('تم النقر على العقدة:', node);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Toast Notifications */}
      <ToastContainer toasts={toasts} onRemove={removeToast} />
      
      {/* Loading Overlay */}
      {isLoading && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 flex items-center gap-3">
            <LoadingSpinner size="lg" text="جاري التحميل..." />
          </div>
        </div>
      )}
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                <Brain className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">QuantumOS.ai</h1>
                <p className="text-sm text-gray-600">نظام الذكاء الاصطناعي الشخصي</p>
              </div>
            </div>
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Sparkles className="h-4 w-4" />
              <span>النسخة التجريبية</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column */}
          <div className="space-y-6">
            <IdentityInput 
              identityId={identityId} 
              onIdentityChange={handleIdentityChange}
              onToast={(type, message) => {
                if (type === 'success') showSuccess(message);
                else if (type === 'error') showError(message);
                else if (type === 'warning') showWarning(message);
                else showInfo(message);
              }}
            />
            
            <KnowledgeInput 
              identityId={identityId} 
              onKnowledgeAdded={handleKnowledgeAdded} 
            />
            
            <QueryInterface 
              identityId={identityId}
              conversationId={conversationId}
              onNewConversation={startNewConversation}
              onMessageAdded={addMessageToConversation}
              isNewConversation={isNewConversation}
              onOrbStateChange={updateOrbState}
            />
          </div>

          {/* Right Column */}
          <div className="space-y-6">
            <QuantumOrb 
              isThinking={isThinking}
              hasResponse={hasResponse}
              messageCount={messages.length}
            />
            
            <ChatDisplay 
              messages={messages}
              conversationId={conversationId}
              onLoadHistory={loadConversationHistory}
              onNewConversation={startNewConversation}
              isNewConversation={isNewConversation}
            />
            
            <KnowledgeGraph 
              identityId={identityId}
              onNodeClick={handleGraphNodeClick}
            />
            
            <TasksDisplay 
              identityId={identityId}
              onTaskCreated={handleTaskCreated}
              key={taskCreated}
            />
            
            <KnowledgeDisplay 
              identityId={identityId} 
              onRefresh={handleKnowledgeAdded}
              key={refreshKey}
            />
          </div>
        </div>

        {/* Instructions */}
        <div className="mt-12 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-3">كيفية الاستخدام</h3>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 text-sm text-blue-800">
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">1</div>
              <div>
                <p className="font-medium">تحديد الهوية</p>
                <p>أدخل معرف الهوية الصحيح في المربع الأزرق</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">2</div>
              <div>
                <p className="font-medium">إضافة المعرفة</p>
                <p>اكتب المعلومات التي تريد حفظها في النظام</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-xs font-bold">3</div>
              <div>
                <p className="font-medium">الاستعلام الذكي</p>
                <p>اسأل QuantumOS.ai عن أي شيء وسيجيبك بذكاء</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-green-600 text-white rounded-full flex items-center justify-center text-xs font-bold">4</div>
              <div>
                <p className="font-medium">المهام الذكية</p>
                <p>اكتب "ذكرني ب..." لإنشاء مهام تلقائياً</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-6 h-6 bg-purple-600 text-white rounded-full flex items-center justify-center text-xs font-bold">5</div>
              <div>
                <p className="font-medium">الرسم البياني المعرفي</p>
                <p>استكشف معرفتك في فضاء ثلاثي الأبعاد</p>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-50 border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>QuantumOS.ai - نظام الذكاء الاصطناعي الشخصي</p>
            <p className="mt-1">تم تطويره باستخدام FastAPI + Next.js + Supabase</p>
          </div>
        </div>
      </footer>
    </div>
  );
}