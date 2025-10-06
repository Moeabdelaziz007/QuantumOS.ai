# 🚀 QuantumOS.ai - The Genesis Release

**The World's First Proactive AI Operating System**

QuantumOS.ai represents a revolutionary leap in AI-powered personal computing, combining advanced artificial intelligence with intuitive user experience to create the world's first proactive operating system.

## 🌟 Live Demo

**🎯 [Experience QuantumOS.ai Live](https://quantumos-ai.vercel.app)**

*Experience the future of AI-powered computing right now!*

## 🎯 What is QuantumOS.ai?

QuantumOS.ai is not just another AI assistant - it's a complete AI operating system that:

- **🧠 Learns from your interactions** and builds a comprehensive knowledge graph
- **💬 Engages in natural conversations** with context-aware responses
- **📋 Manages your tasks intelligently** with automatic task creation and tracking
- **🔍 Provides instant knowledge retrieval** from your personal data
- **🎨 Visualizes your knowledge** in stunning 3D interactive graphs
- **⚡ Proactively assists you** before you even ask

## ✨ Key Features

### 🎯 **Proactive AI Assistant**
- Natural language understanding in Arabic and English
- Context-aware conversations with memory
- Automatic task creation from natural language
- Intelligent knowledge synthesis

### 🧠 **Personal Knowledge Graph**
- Store and retrieve your personal information
- 3D visualization of your knowledge network
- Semantic search across all your data
- Automatic relationship mapping

### 📋 **Smart Task Management**
- Natural language task creation
- Automatic priority assignment
- Progress tracking and reminders
- Integration with knowledge base

### 🎨 **Immersive 3D Interface**
- Interactive quantum orb visualization
- 3D knowledge graph exploration
- Real-time system status indicators
- Beautiful, responsive design

## 🚀 Quick Start

### Option 1: Try the Live Demo
1. Visit [https://quantumos-ai.vercel.app](https://quantumos-ai.vercel.app)
2. Click "Create New Identity" to get started
3. Start chatting with your AI assistant!

### Option 2: Run Locally

#### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Supabase account (for database)
- OpenAI API key

#### Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your Supabase and OpenAI credentials

# Run the backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Set up environment variables
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run the frontend
npm run dev
```

#### Using Docker (Recommended)
```bash
# Build and run with Docker Compose
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI**: High-performance async API framework
- **Supabase**: PostgreSQL database with real-time capabilities
- **OpenAI**: GPT-4 integration for natural language processing
- **Vector Embeddings**: Semantic search and knowledge retrieval
- **Docker**: Containerized deployment

### Frontend (Next.js + React)
- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Three.js**: 3D graphics and visualizations
- **Vercel**: Seamless deployment

## 📚 API Documentation

### Core Endpoints

#### Identity Management
- `POST /v1/identity/create-simple` - Create new user identity
- `GET /v1/identity/{id}` - Get user identity
- `GET /v1/identity/` - List all identities

#### Knowledge Management
- `POST /v1/knowledge/embed` - Store knowledge with embeddings
- `POST /v1/knowledge/query` - Search knowledge semantically
- `GET /v1/knowledge/{id}` - Get all knowledge for user
- `GET /v1/knowledge/{id}/graph` - Get 3D knowledge graph data

#### Conversation Management
- `POST /v1/conversations` - Create new conversation
- `GET /v1/conversations/{id}` - Get conversation history
- `POST /v1/conversations/{id}/messages` - Add message to conversation

#### Task Management
- `POST /v1/tasks` - Create new task
- `GET /v1/tasks/{id}` - Get user tasks
- `PUT /v1/tasks/{id}` - Update task status

## 🎯 Usage Examples

### 1. Create Your Identity
```javascript
// Create a new identity automatically
const response = await fetch('/v1/identity/create-simple', {
  method: 'POST'
});
const { userId } = await response.json();
```

### 2. Store Knowledge
```javascript
// Add knowledge to your personal database
await fetch('/v1/knowledge/embed', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    identity_id: userId,
    content: "I'm a software engineer specializing in AI and machine learning",
    metadata: { category: "professional" }
  })
});
```

### 3. Query Your Knowledge
```javascript
// Search your knowledge base
const results = await fetch('/v1/knowledge/query', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    identity_id: userId,
    query_text: "What are my professional skills?",
    limit: 5
  })
});
```

### 4. Create Tasks Naturally
```javascript
// Create tasks through natural language
await fetch('/v1/conversations/{id}/messages', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    role: "user",
    content: "Remind me to call the client tomorrow at 2 PM",
    metadata: { identity_id: userId }
  })
});
```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
OPENAI_API_KEY=your_openai_api_key
ALLOWED_ORIGINS=http://localhost:3000,https://your-domain.vercel.app
```

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🚀 Deployment

### Backend Deployment (Railway/Render)
1. Connect your GitHub repository
2. Set environment variables
3. Deploy automatically on push

### Frontend Deployment (Vercel)
1. Connect your GitHub repository
2. Set `NEXT_PUBLIC_API_URL` to your backend URL
3. Deploy with zero configuration

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/QuantumOS.ai.git
cd QuantumOS.ai

# Install dependencies
npm install
pip install -r backend/requirements.txt

# Run development servers
npm run dev  # Frontend
uvicorn backend.main:app --reload  # Backend
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Supabase for database infrastructure
- Vercel for hosting platform
- The open-source community

## 📞 Contact

- **Project Lead**: [Your Name]
- **Email**: [your.email@example.com]
- **GitHub**: [@yourusername](https://github.com/yourusername)
- **Live Demo**: [https://quantumos-ai.vercel.app](https://quantumos-ai.vercel.app)

---

**🌟 Experience the future of AI computing today!**

*QuantumOS.ai - Where artificial intelligence meets human potential.*
