# 🚀 AI Model Calculator - Deployment Guide

Your Flask app is now ready to deploy! Here are your deployment options:

## 🟢 Option 1: Railway (Recommended)

**Why Railway?** Perfect for Flask apps, handles environment variables easily, generous free tier.

### Setup Steps:
1. **Install Railway CLI:**
   ```bash
   npm install -g @railway/cli
   # or
   curl -fsSL https://railway.app/install.sh | sh
   ```

2. **Login and Deploy:**
   ```bash
   railway login
   railway init
   railway up
   ```

3. **Set Environment Variables:**
   ```bash
   railway variables set HUGGINGFACE_TOKEN=your_token_here
   railway variables set OPENAI_API_KEY=your_key_here
   railway variables set ANTHROPIC_API_KEY=your_key_here
   railway variables set GOOGLE_AI_API_KEY=your_key_here
   railway variables set SUPABASE_URL=your_url_here
   railway variables set SUPABASE_ANON_KEY=your_key_here
   railway variables set FLASK_ENV=production
   ```

**Result:** Your app will be live at `https://your-app.railway.app`

---

## 🔵 Option 2: Render

**Why Render?** Reliable, built-in SSL, good for production apps.

### Setup Steps:
1. **Push to GitHub** (if not already)
2. **Go to render.com** → New Web Service
3. **Connect GitHub repo**
4. **Set Environment Variables** in Render dashboard:
   - `HUGGINGFACE_TOKEN`
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`
   - `GOOGLE_AI_API_KEY`
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `FLASK_ENV=production`

**Note:** Uses `render.yaml` config file automatically.

---

## 🐳 Option 3: Docker (Most Flexible)

**Why Docker?** Full control, works anywhere, scalable.

### Local Testing:
```bash
# Build the image
docker build -t ai-model-calculator .

# Run locally
docker run -p 8000:8000 --env-file .env ai-model-calculator
```

### Deploy to any platform:
- **DigitalOcean App Platform**
- **Google Cloud Run**
- **AWS ECS**
- **Azure Container Instances**

---

## 🟠 Option 4: Vercel (If you prefer)

**Challenges:** Vercel is designed for Node.js, requires adapter.

### Setup:
1. Install vercel CLI: `npm i -g vercel`
2. Create `vercel.json`:
   ```json
   {
     "builds": [{"src": "app.py", "use": "@vercel/python"}],
     "routes": [{"src": "/(.*)", "dest": "app.py"}]
   }
   ```
3. Deploy: `vercel --prod`

**Warning:** 10s timeout limit, may not work well with long API calls.

---

## 📋 Pre-Deployment Checklist

- ✅ **Environment Variables Ready:** All API keys from your `.env`
- ✅ **Health Check Working:** `/health` endpoint responds
- ✅ **Dependencies Updated:** `requirements.txt` includes `gunicorn`
- ✅ **Static Files:** All CSS/JS in `static/` folder
- ✅ **Database Connected:** Supabase credentials working

## 🎯 Recommended Deployment Order

1. **Start with Railway** (easiest, fastest)
2. **Move to Render** if you need more control
3. **Use Docker** for production/enterprise

## 🔧 Environment Variables Needed

Make sure to set these in your deployment platform:
```
HUGGINGFACE_TOKEN=hf_...
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-api03-...
GOOGLE_AI_API_KEY=AIzaSy...
SUPABASE_URL=https://...supabase.co
SUPABASE_ANON_KEY=eyJhbGci...
FLASK_ENV=production
```

## 🚀 Ready to Deploy?

Choose your platform and follow the steps above. Railway is recommended for the fastest deployment!