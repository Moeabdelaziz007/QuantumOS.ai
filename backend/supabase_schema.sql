-- amrikyyOS Database Schema
-- إنشاء جداول قاعدة البيانات لـ amrikyyOS

-- جدول الهويات (Identities)
CREATE TABLE IF NOT EXISTS identities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    llm_id TEXT NOT NULL UNIQUE,
    data_storage_address TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المعرفة (Knowledge Vectors)
CREATE TABLE IF NOT EXISTS knowledge_vectors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identity_id UUID NOT NULL REFERENCES identities(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding VECTOR(1536), -- OpenAI ada-002 embedding dimension
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المحادثات (Conversations)
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identity_id UUID NOT NULL REFERENCES identities(id) ON DELETE CASCADE,
    title TEXT,
    context JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول الرسائل (Messages)
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- جدول المهام (Tasks)
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identity_id UUID NOT NULL REFERENCES identities(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed', 'cancelled')),
    due_date TIMESTAMP WITH TIME ZONE,
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- إنشاء فهارس لتحسين الأداء
CREATE INDEX IF NOT EXISTS idx_identities_llm_id ON identities(llm_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_vectors_identity_id ON knowledge_vectors(identity_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_vectors_embedding ON knowledge_vectors USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_conversations_identity_id ON conversations(identity_id);
CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_tasks_identity_id ON tasks(identity_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);

-- إنشاء دالة لتحديث updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- إنشاء triggers لتحديث updated_at
CREATE TRIGGER update_identities_updated_at 
    BEFORE UPDATE ON identities 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_vectors_updated_at 
    BEFORE UPDATE ON knowledge_vectors 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at 
    BEFORE UPDATE ON conversations 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at 
    BEFORE UPDATE ON tasks 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- إنشاء دالة للبحث في المعرفة باستخدام vector similarity
CREATE OR REPLACE FUNCTION search_knowledge(
    p_identity_id UUID,
    p_query_embedding VECTOR(1536),
    p_limit INTEGER DEFAULT 5,
    p_threshold FLOAT DEFAULT 0.7
)
RETURNS TABLE (
    id UUID,
    content TEXT,
    similarity FLOAT,
    metadata JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        kv.id,
        kv.content,
        1 - (kv.embedding <=> p_query_embedding) AS similarity,
        kv.metadata
    FROM knowledge_vectors kv
    WHERE kv.identity_id = p_identity_id
    AND 1 - (kv.embedding <=> p_query_embedding) > p_threshold
    ORDER BY kv.embedding <=> p_query_embedding
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;

-- إدراج بيانات تجريبية
INSERT INTO identities (id, llm_id, data_storage_address) VALUES 
('00000000-0000-0000-0000-000000000000', 'amrikyy-ai', 'ipfs://bafybeigdyrzt5s6df8x-storage-hash')
ON CONFLICT (llm_id) DO NOTHING;

-- تعليقات على الجداول
COMMENT ON TABLE identities IS 'جدول هويات المستخدمين في amrikyyOS';
COMMENT ON TABLE knowledge_vectors IS 'جدول المعرفة الشخصية مع embeddings';
COMMENT ON TABLE conversations IS 'جدول المحادثات بين المستخدم وamrikyy';
COMMENT ON TABLE messages IS 'جدول الرسائل في المحادثات';
COMMENT ON TABLE tasks IS 'جدول المهام والوكلاء المساعدين';

-- تعليقات على الأعمدة
COMMENT ON COLUMN identities.llm_id IS 'معرف نموذج اللغة الكبيرة';
COMMENT ON COLUMN identities.data_storage_address IS 'عنوان تخزين البيانات (IPFS)';
COMMENT ON COLUMN knowledge_vectors.embedding IS 'Vector embedding للنص باستخدام OpenAI ada-002';
COMMENT ON COLUMN knowledge_vectors.metadata IS 'بيانات إضافية عن المعرفة';
COMMENT ON COLUMN conversations.context IS 'سياق المحادثة';
COMMENT ON COLUMN messages.role IS 'دور المرسل: user, assistant, system';
COMMENT ON COLUMN tasks.status IS 'حالة المهمة: pending, in_progress, completed, cancelled';
COMMENT ON COLUMN tasks.priority IS 'أولوية المهمة: low, medium, high, urgent';
COMMENT ON COLUMN tasks.due_date IS 'تاريخ الاستحقاق (اختياري)';
