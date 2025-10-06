'use client';

import { useState } from 'react';
import { User, CheckCircle, Plus, Loader2 } from 'lucide-react';
import API_ENDPOINTS from '@/config/api';

interface IdentityInputProps {
  identityId: string;
  onIdentityChange: (identityId: string) => void;
  onToast?: (type: 'success' | 'error' | 'warning' | 'info', message: string) => void;
}

export default function IdentityInput({ identityId, onIdentityChange, onToast }: IdentityInputProps) {
  const [inputValue, setInputValue] = useState(identityId);
  const [isValid, setIsValid] = useState(false);
  const [isCreating, setIsCreating] = useState(false);

  const validateUUID = (uuid: string) => {
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    return uuidRegex.test(uuid);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setInputValue(value);
    const valid = validateUUID(value);
    setIsValid(valid);
    
    if (valid) {
      onIdentityChange(value);
    }
  };

  const createNewIdentity = async () => {
    setIsCreating(true);
    try {
      const response = await fetch(API_ENDPOINTS.CREATE_SIMPLE_IDENTITY, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        const newIdentityId = data.userId;
        setInputValue(newIdentityId);
        setIsValid(true);
        onIdentityChange(newIdentityId);
        onToast?.('success', 'تم إنشاء هوية جديدة بنجاح!');
      } else {
        throw new Error('فشل في إنشاء الهوية');
      }
    } catch (error) {
      console.error('Error creating identity:', error);
      onToast?.('error', 'فشل في إنشاء الهوية. يرجى المحاولة مرة أخرى.');
    } finally {
      setIsCreating(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-center gap-3 mb-4">
        <User className="h-6 w-6 text-blue-600" />
        <h2 className="text-xl font-semibold text-gray-800">الهوية</h2>
        {isValid && (
          <CheckCircle className="h-5 w-5 text-green-500" />
        )}
      </div>
      
      <div className="space-y-2">
        <label htmlFor="identity" className="block text-sm font-medium text-gray-700">
          معرف الهوية (UUID)
        </label>
        <input
          id="identity"
          type="text"
          value={inputValue}
          onChange={handleChange}
          placeholder="9a1d9522-16e7-4611-a2d9-f4e82bdd0573"
          className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors ${
            isValid 
              ? 'border-green-300 bg-green-50' 
              : inputValue.length > 0 
                ? 'border-red-300 bg-red-50' 
                : 'border-gray-300'
          }`}
        />
        {inputValue.length > 0 && !isValid && (
          <p className="text-sm text-red-600">يرجى إدخال UUID صحيح</p>
        )}
        {isValid && (
          <p className="text-sm text-green-600">✓ معرف صحيح</p>
        )}
      </div>
      
      {/* Create New Identity Button */}
      <div className="mt-4 pt-4 border-t border-gray-200">
        <button
          onClick={createNewIdentity}
          disabled={isCreating}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isCreating ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Plus className="h-4 w-4" />
          )}
          {isCreating ? 'جاري الإنشاء...' : 'إنشاء هوية جديدة'}
        </button>
        <p className="text-xs text-gray-500 mt-2 text-center">
          انقر هنا لإنشاء هوية جديدة للاستخدام الأول
        </p>
      </div>
    </div>
  );
}
