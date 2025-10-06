# 🚀 QuantumOS.ai Deployment Guide

This guide will help you deploy QuantumOS.ai to production using Railway (backend) and Vercel (frontend).

## 📋 Prerequisites

- GitHub repository with your code
- Railway account (for backend)
- Vercel account (for frontend)
- Supabase account (for database)
- OpenAI API key

## 🔧 Backend Deployment (Railway)

### Step 1: Prepare Your Backend

1. **Create a Railway account** at [railway.app](https://railway.app)
2. **Connect your GitHub repository**
3. **Set up your project** in Railway dashboard

### Step 2: Configure Environment Variables

In your Railway project dashboard, add these environment variables:

```env
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here
OPENAI_API_KEY=your_openai_api_key_here
ALLOWED_ORIGINS=https://your-frontend-domain.vercel.app
APP_NAME=QuantumOS.ai
APP_VERSION=1.0.0
DEBUG=False
```

### Step 3: Deploy

1. Railway will automatically detect your `backend/Dockerfile`
2. Set the **Root Directory** to `backend`
3. Deploy! Railway will build and deploy your FastAPI backend
4. Note your backend URL (e.g., `https://your-app.railway.app`)

### Step 4: Test Your Backend

```bash
# Test health endpoint
curl https://your-app.railway.app/health

# Test API documentation
# Visit: https://your-app.railway.app/docs
```

## 🎨 Frontend Deployment (Vercel)

### Step 1: Prepare Your Frontend

1. **Create a Vercel account** at [vercel.com](https://vercel.com)
2. **Connect your GitHub repository**
3. **Import your project** in Vercel dashboard

### Step 2: Configure Build Settings

- **Framework Preset**: Next.js
- **Root Directory**: `frontend`
- **Build Command**: `npm run build`
- **Output Directory**: `.next`

### Step 3: Set Environment Variables

In your Vercel project settings, add:

```env
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
```

### Step 4: Deploy

1. Click **Deploy** in Vercel dashboard
2. Vercel will automatically build and deploy your Next.js frontend
3. Note your frontend URL (e.g., `https://your-app.vercel.app`)

### Step 5: Update Backend CORS

Update your Railway backend environment variables:

```env
ALLOWED_ORIGINS=https://your-frontend.vercel.app
```

## 🗄️ Database Setup (Supabase)

### Step 1: Create Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Note your project URL and anon key

### Step 2: Set Up Database Schema

Run the SQL from `backend/supabase_schema.sql` in your Supabase SQL editor:

```sql
-- Copy and paste the contents of supabase_schema.sql
-- This will create all necessary tables and functions
```

### Step 3: Configure Row Level Security (RLS)

Enable RLS on all tables and configure policies as needed for your use case.

## 🔄 Continuous Deployment

### Automatic Deployments

Both Railway and Vercel support automatic deployments:

- **Railway**: Deploys automatically on push to main branch
- **Vercel**: Deploys automatically on push to main branch

### Manual Deployment

```bash
# Push changes to trigger deployment
git add .
git commit -m "Deploy to production"
git push origin main
```

## 🧪 Testing Your Deployment

### 1. Test Backend API

```bash
# Health check
curl https://your-backend.railway.app/health

# Create identity
curl -X POST https://your-backend.railway.app/v1/identity/create-simple

# Check API docs
# Visit: https://your-backend.railway.app/docs
```

### 2. Test Frontend

1. Visit your Vercel URL
2. Click "Create New Identity"
3. Test all features:
   - Knowledge storage
   - Conversations
   - Task creation
   - Knowledge graph

### 3. Test Integration

1. Create a new identity in the frontend
2. Add some knowledge
3. Start a conversation
4. Verify data persistence

## 🔧 Troubleshooting

### Common Issues

#### Backend Issues

**CORS Errors**
- Check `ALLOWED_ORIGINS` environment variable
- Ensure frontend URL is included

**Database Connection Issues**
- Verify Supabase credentials
- Check database schema is properly set up

**OpenAI API Issues**
- Verify API key is correct
- Check API usage limits

#### Frontend Issues

**API Connection Issues**
- Verify `NEXT_PUBLIC_API_URL` is correct
- Check backend is running and accessible

**Build Issues**
- Check Node.js version compatibility
- Verify all dependencies are installed

### Debugging

#### Backend Logs
```bash
# View Railway logs
railway logs

# Or check in Railway dashboard
```

#### Frontend Logs
```bash
# View Vercel logs
vercel logs

# Or check in Vercel dashboard
```

## 📊 Monitoring

### Railway Monitoring
- CPU and memory usage
- Request logs
- Error tracking

### Vercel Monitoring
- Page views and performance
- Build logs
- Function execution logs

### Supabase Monitoring
- Database performance
- API usage
- Storage usage

## 🔒 Security Considerations

### Environment Variables
- Never commit `.env` files
- Use strong, unique API keys
- Rotate keys regularly

### CORS Configuration
- Only allow necessary origins
- Use HTTPS in production

### Database Security
- Enable RLS (Row Level Security)
- Use strong database passwords
- Regular backups

## 🚀 Production Checklist

- [ ] Backend deployed on Railway
- [ ] Frontend deployed on Vercel
- [ ] Database configured on Supabase
- [ ] Environment variables set
- [ ] CORS configured correctly
- [ ] SSL certificates active
- [ ] Domain configured (optional)
- [ ] Monitoring set up
- [ ] Error tracking enabled
- [ ] Performance monitoring active

## 📞 Support

If you encounter issues:

1. Check the logs in Railway/Vercel dashboards
2. Verify environment variables are set correctly
3. Test API endpoints individually
4. Check database connectivity
5. Review CORS configuration

## 🎉 Success!

Once deployed, you'll have:

- **Backend**: `https://your-app.railway.app`
- **Frontend**: `https://your-app.vercel.app`
- **API Docs**: `https://your-app.railway.app/docs`

Share your live QuantumOS.ai instance with the world! 🌟
