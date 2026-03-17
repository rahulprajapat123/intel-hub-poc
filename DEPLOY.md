# 🚀 Quick Deployment Instructions

## Overview
This project requires **3 separate deployments**:
1. **Frontend** (Next.js) → Vercel
2. **Backend** (FastAPI) → Railway/Render  
3. **Database** (PostgreSQL) → Railway/Render

## Step-by-Step

### 1. Push to GitHub (5 min)

```powershell
# Run the automated script
.\deploy_to_github.ps1
```

Or manually:
```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/rahulprajapat123/intel-hub-poc.git
git branch -M main
git push -u origin main
```

### 2. Deploy Backend to Railway (10 min)

1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select `rahulprajapat123/intel-hub-poc`
5. Add PostgreSQL database (New → Database → PostgreSQL)
6. Configure environment variables (copy from `.env`)
7. Wait for deployment

**Get your backend URL**: `https://your-project.up.railway.app`

### 3. Deploy Frontend to Vercel (5 min)

1. Go to https://vercel.com
2. Sign up with GitHub
3. Import `rahulprajapat123/intel-hub-poc`
4. Set **Root Directory**: `frontend`
5. Add environment variable:
   ```
   NEXT_PUBLIC_API_BASE_URL=https://your-backend.up.railway.app
   ```
6. Deploy

**Get your frontend URL**: `https://your-project.vercel.app`

### 4. Test Your App

Visit your Vercel URL and you should see the Intel Hub dashboard!

## Detailed Guide

See **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** for:
- Complete configuration details
- Environment variables
- Troubleshooting
- Alternative hosting options

## Environment Variables Needed

### Backend (Railway/Render)
```bash
DATABASE_URL=<from Railway PostgreSQL>
CORS_ORIGINS=https://your-frontend.vercel.app
OPENAI_API_KEY=your_key
SEC_EDGAR_USER_AGENT=Intel-Hub-Research your@email.com
N8N_HOST=sahajk2089.app.n8n.cloud
N8N_API_TOKEN=your_token
N8N_WORKFLOW_ID=fBXjxdFDRi642o4k
N8N_BASE_URL=https://sahajk2089.app.n8n.cloud
```

### Frontend (Vercel)
```bash
NEXT_PUBLIC_API_BASE_URL=https://your-backend.up.railway.app
```

## Costs

- **Vercel**: Free (hobby plan)
- **Railway**: $5 credit/month (enough for small app)
- All services have free tiers!

## Support

Issues? Check:
1. Railway/Vercel deployment logs
2. [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
3. Platform documentation

---

**🎉 Your app will be live at**: `https://your-project.vercel.app`
