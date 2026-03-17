# 🚀 Complete Deployment Guide

## ⚠️ Important: Architecture for Deployment

This project has **3 components** that need separate hosting:

1. **Frontend (Next.js)** → Deploy to **Vercel**
2. **Backend (FastAPI/Python)** → Deploy to **Railway/Render**
3. **Database (PostgreSQL)** → Use **Railway/Supabase**

❌ **Vercel alone cannot host the complete project** (no backend/database support for this stack)

---

## 📋 Deployment Steps Overview

### Phase 1: Push to GitHub (5 minutes)
### Phase 2: Deploy Backend to Railway (10 minutes)
### Phase 3: Deploy Frontend to Vercel (5 minutes)
### Phase 4: Configure & Test (5 minutes)

---

## Phase 1: Push to GitHub ✅

### Step 1: Initialize Git

```powershell
cd d:\intel_project

# Initialize git (if not already done)
git init

# Add remote
git remote add origin https://github.com/rahulprajapat123/intel-hub-poc.git

# Check remote
git remote -v
```

### Step 2: Commit All Files

```powershell
# Add all files
git add .

# Commit
git commit -m "Initial commit: Intel Hub POC with SEC EDGAR integration"

# Push to GitHub
git branch -M main
git push -u origin main
```

If you get authentication errors:
```powershell
# Use personal access token
# Go to: https://github.com/settings/tokens
# Create token with 'repo' scope
# Use token as password when prompted
```

---

## Phase 2: Deploy Backend to Railway 🚂

### Why Railway?
- ✅ Free tier available
- ✅ PostgreSQL included
- ✅ Easy Python deployment
- ✅ Automatic HTTPS

### Step 1: Sign Up

1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project"

### Step 2: Deploy from GitHub

1. Click "Deploy from GitHub repo"
2. Select `rahulprajapat123/intel-hub-poc`
3. Click "Add variables" (see below)
4. Click "Deploy"

### Step 3: Add PostgreSQL

1. In your Railway project, click "+ New"
2. Select "Database" → "PostgreSQL"
3. Copy the connection string

### Step 4: Configure Environment Variables

In Railway, add these variables:

```bash
# Database (from Railway PostgreSQL)
DATABASE_URL=postgresql://user:pass@host:port/dbname

# API Settings
APP_ENV=production
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://your-frontend.vercel.app

# LLM Provider
LLM_PROVIDER=openai
OPENAI_API_KEY=<OPENAI_API_KEY>
OPENAI_MODEL=gpt-4o-mini

# SEC EDGAR
SEC_EDGAR_USER_AGENT=Intel-Hub-Research prajapatrahul786786@gmail.com

# n8n Cloud
N8N_HOST=sahajk2089.app.n8n.cloud
N8N_API_TOKEN=<N8N_API_TOKEN>
N8N_WORKFLOW_ID=fBXjxdFDRi642o4k
N8N_BASE_URL=https://sahajk2089.app.n8n.cloud

# Connectors (optional)
APIFY_API_TOKEN=<APIFY_API_TOKEN>
YOUTUBE_API_KEY=<YOUTUBE_API_KEY>
```

### Step 5: Configure Build

Railway should auto-detect Python. If not, add `railway.json`:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS",
    "buildCommand": "pip install -r backend/requirements.txt"
  },
  "deploy": {
    "startCommand": "cd backend && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Step 6: Get Backend URL

After deployment, Railway will give you a URL like:
```
https://intel-hub-poc-production.up.railway.app
```

**Save this URL** - you'll need it for the frontend!

---

## Phase 3: Deploy Frontend to Vercel 🔺

### Step 1: Sign Up

1. Go to https://vercel.com
2. Sign up with GitHub

### Step 2: Import Project

1. Click "Add New" → "Project"
2. Import `rahulprajapat123/intel-hub-poc`
3. **Framework Preset**: Next.js
4. **Root Directory**: `frontend`
5. Click "Deploy"

### Step 3: Configure Environment Variables

In Vercel project settings → Environment Variables:

```bash
NEXT_PUBLIC_API_BASE_URL=https://your-backend.up.railway.app
```

Replace with your actual Railway backend URL!

### Step 4: Redeploy

After adding environment variables:
1. Go to "Deployments"
2. Click "..." on latest deployment
3. Click "Redeploy"

### Step 5: Get Frontend URL

Vercel will give you a URL like:
```
https://intel-hub-poc.vercel.app
```

**This is your working link! 🎉**

---

## Phase 4: Configure & Test ✅

### Step 1: Update CORS in Backend

Go to Railway environment variables and update:

```bash
CORS_ORIGINS=https://intel-hub-poc.vercel.app
```

### Step 2: Run Database Migrations

In Railway, open the terminal and run:

```bash
cd backend
alembic upgrade head
python scripts/seed_data.py
```

### Step 3: Test Your App

Visit your Vercel frontend URL:
```
https://intel-hub-poc.vercel.app
```

Should see the Intel Hub dashboard!

### Step 4: Test Backend API

Visit your Railway backend URL:
```
https://your-backend.up.railway.app/docs
```

Should see FastAPI Swagger documentation!

### Step 5: Fetch Initial Data

Use the backend URL to fetch SEC EDGAR data:

```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 5
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "https://your-backend.up.railway.app/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

---

## Alternative: Deploy Backend to Render

If you prefer Render over Railway:

### Step 1: Sign Up
1. Go to https://render.com
2. Sign up with GitHub

### Step 2: Create PostgreSQL
1. Click "New +" → "PostgreSQL"
2. Name: `intel-hub-db`
3. Copy connection string

### Step 3: Create Web Service
1. Click "New +" → "Web Service"
2. Connect your GitHub repo
3. **Root Directory**: `backend`
4. **Build Command**: `pip install -r requirements.txt && alembic upgrade head`
5. **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables (same as Railway)
7. Click "Create Web Service"

---

## Troubleshooting

### Backend Won't Start

**Check Logs** in Railway/Render dashboard

Common issues:
- Missing environment variables
- Database connection string wrong
- Requirements.txt missing dependencies

**Fix**: Ensure all env vars are set correctly

### Frontend Shows "API Error"

**Issue**: Frontend can't reach backend

**Fix**: 
1. Check `NEXT_PUBLIC_API_BASE_URL` in Vercel
2. Make sure it's your Railway/Render URL
3. Redeploy frontend

### CORS Errors

**Issue**: Backend blocking frontend requests

**Fix**: Update `CORS_ORIGINS` in backend env vars with your Vercel URL

### Database Connection Fails

**Issue**: Wrong connection string

**Fix**: Copy exact DATABASE_URL from Railway/Render PostgreSQL

---

## Cost Breakdown

### Free Tier
- ✅ **Vercel**: Free (hobby plan)
- ✅ **Railway**: $5 credit/month (enough for small app)
- ✅ **Render**: Free tier available
- ✅ **n8n Cloud**: Already configured

### Paid (if needed)
- Railway Pro: $20/month (more resources)
- Render: $7/month per service

---

## Quick Command Reference

### Push to GitHub
```powershell
git add .
git commit -m "Your message"
git push origin main
```

### Check Railway Logs
```bash
railway logs
```

### Check Vercel Logs
Visit dashboard → Deployments → Click deployment → View logs

---

## Final Checklist

Before going live:

- [ ] Code pushed to GitHub
- [ ] Backend deployed to Railway/Render
- [ ] PostgreSQL database created
- [ ] Backend environment variables configured
- [ ] Database migrations run
- [ ] Frontend deployed to Vercel
- [ ] Frontend environment variable set
- [ ] CORS configured correctly
- [ ] Test: Frontend loads
- [ ] Test: API responds
- [ ] Test: Data fetching works
- [ ] Update n8n workflows with production URLs

---

## Production URLs

After deployment, you'll have:

1. **Frontend**: `https://intel-hub-poc.vercel.app`
2. **Backend API**: `https://intel-hub-poc-production.up.railway.app`
3. **API Docs**: `https://intel-hub-poc-production.up.railway.app/docs`
4. **n8n Cloud**: `https://sahajk2089.app.n8n.cloud`

---

## Security Notes

⚠️ **Important**:
1. Don't commit `.env` files with real credentials
2. Use environment variables in deployment platforms
3. Rotate API keys regularly
4. Enable HTTPS only in production
5. Set up monitoring and alerts

---

## Next Steps After Deployment

1. **Set up monitoring**: Use Railway/Vercel analytics
2. **Configure n8n workflows**: Update URLs to production
3. **Schedule data fetching**: Set up daily SEC EDGAR fetches
4. **Add authentication**: Implement user login if needed
5. **Set up backups**: Enable database backups on Railway/Render

---

**Need Help?** Check the platform-specific docs:
- Railway: https://docs.railway.app
- Render: https://render.com/docs
- Vercel: https://vercel.com/docs

---

**Ready to Deploy!** Start with Phase 1: Push to GitHub 🚀
