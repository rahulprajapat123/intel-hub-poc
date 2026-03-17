# 🚀 RUN THESE COMMANDS NOW - Step by Step

## Copy and paste these commands one by one:

### Step 1: Initialize Git and Push to GitHub

```powershell
# Navigate to project
cd d:\intel_project

# Initialize git
git init

# Add remote (if error "already exists", skip to next command)
git remote add origin https://github.com/rahulprajapat123/intel-hub-poc.git

# Or update remote if it exists
git remote set-url origin https://github.com/rahulprajapat123/intel-hub-poc.git

# Add all files
git add .

# Commit
git commit -m "Deploy: Intel Hub POC with SEC EDGAR and n8n workflows"

# Set main branch
git branch -M main

# Push to GitHub
git push -u origin main
```

**If authentication required**:
1. Username: `rahulprajapat123`
2. Password: Use **Personal Access Token** (not your password!)
   - Get token: https://github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Select scope: `repo`
   - Copy token and use as password

---

## ✅ After GitHub Push is Complete

### Step 2: Deploy Backend to Railway (10 min)

#### A. Create Account & Project
1. Go to: **https://railway.app**
2. Click "Login" → Sign in with GitHub
3. Click "New Project"
4. Click "Deploy from GitHub repo"
5. Select: `rahulprajapat123/intel-hub-poc`

#### B. Add PostgreSQL Database
1. In your Railway project, click "+ New"
2. Click "Database" → "PostgreSQL"
3. Click the PostgreSQL service
4. Go to "Variables" tab
5. Copy the `DATABASE_URL` value (save it!)

#### C. Configure Backend Environment Variables
1. Click your backend service (intel-hub-poc)
2. Go to "Variables" tab
3. Click "Add Variable" and add these **ONE BY ONE**:

```bash
DATABASE_URL
<paste the URL from PostgreSQL>

APP_ENV
production

API_HOST
0.0.0.0

API_PORT
8000

CORS_ORIGINS
https://yourusername-intel-hub.vercel.app

LLM_PROVIDER
openai

OPENAI_API_KEY
<OPENAI_API_KEY>

OPENAI_MODEL
gpt-4o-mini

SEC_EDGAR_USER_AGENT
Intel-Hub-Research prajapatrahul786786@gmail.com

N8N_HOST
sahajk2089.app.n8n.cloud

N8N_API_TOKEN
<N8N_API_TOKEN>

N8N_WORKFLOW_ID
fBXjxdFDRi642o4k

N8N_BASE_URL
https://sahajk2089.app.n8n.cloud

APIFY_API_TOKEN
<APIFY_API_TOKEN>

YOUTUBE_API_KEY
<YOUTUBE_API_KEY>
```

#### D. Wait for Deployment
- Railway will automatically deploy
- Wait 5-10 minutes
- Check "Deployments" tab for status
- When done, you'll see a green checkmark

#### E. Get Your Backend URL
1. Click "Settings" tab
2. Scroll to "Domains"
3. Click "Generate Domain"
4. Copy the URL (something like: `intel-hub-poc-production.up.railway.app`)
5. **SAVE THIS URL!** You need it for Vercel

---

### Step 3: Deploy Frontend to Vercel (5 min)

#### A. Create Account & Import Project
1. Go to: **https://vercel.com**
2. Click "Sign Up" → Continue with GitHub
3. Click "Add New..." → "Project"
4. Find and select: `rahulprajapat123/intel-hub-poc`
5. Click "Import"

#### B. Configure Project
1. **Framework Preset**: Should auto-detect "Next.js" ✅
2. **Root Directory**: Click "Edit" → Type: `frontend` ✅
3. Click "Continue"

#### C. Add Environment Variable
1. Click "Environment Variables" section
2. Add this variable:
   - **Name**: `NEXT_PUBLIC_API_BASE_URL`
   - **Value**: `https://your-backend-url.up.railway.app` (your Railway URL from Step 2)
3. Click "Add"

#### D. Deploy
1. Click "Deploy"
2. Wait 2-3 minutes
3. You'll see "Congratulations!" when done

#### E. Get Your Live URL
1. On success page, copy the URL
2. Something like: `https://intel-hub-poc-vercel-app.vercel.app`
3. Click "Visit" to open your live site!

---

### Step 4: Update CORS (Critical!)

#### Go Back to Railway
1. Open Railway dashboard
2. Click your backend project
3. Go to "Variables" tab
4. Find `CORS_ORIGINS`
5. Update value to your **Vercel URL**: `https://your-actual-vercel-url.vercel.app`
6. Click outside to save
7. Railway will redeploy automatically

---

### Step 5: Run Database Migrations

#### In Railway Dashboard:
1. Click your backend service
2. Click three dots (...) → "View Logs"
3. Check that migrations ran automatically
4. Look for: `alembic upgrade head`

If you need to run manually:
1. Click backend service
2. Click "..." menu → "Settings"
3. Find "Deploy Command"
4. Should be: `cd backend && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## 🎉 YOUR LIVE URLs

After completing all steps:

### Frontend (Main App)
```
https://your-username-intel-hub-poc.vercel.app
```

### Backend (API)
```
https://your-project-production.up.railway.app
```

### API Documentation
```
https://your-project-production.up.railway.app/docs
```

### n8n Workflows
```
https://sahajk2089.app.n8n.cloud
```

---

## ✅ Testing Your Deployment

### 1. Test Frontend
- Visit your Vercel URL
- Should see Intel Hub dashboard
- Check if it loads without errors

### 2. Test Backend API
- Visit your Railway URL + `/docs`
- Should see FastAPI Swagger documentation
- Try the `/benchmark` endpoint

### 3. Test Data Fetching
Run this from PowerShell (use YOUR Railway URL):

```powershell
$body = @{
    source_name = "sec_edgar"
    source_type = "regulatory"
    payload = @{
        company = "intel"
        filing_type = "10-K"
        limit = 3
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "https://YOUR-RAILWAY-URL.up.railway.app/ingest/source" -Method POST -Body $body -ContentType "application/json"
```

Should return: `{"status": "success", "records_created": 3}`

---

## 🐛 Common Issues

### "Git push rejected"
**Solution**: Delete the GitHub repository and recreate it, or use:
```powershell
git push -u origin main --force
```

### "Backend deployment failed"
**Solution**: 
- Check Railway logs
- Verify all environment variables are set
- Check DATABASE_URL is correct

### "Frontend shows errors"
**Solution**:
- Check `NEXT_PUBLIC_API_BASE_URL` in Vercel
- Must be your Railway URL
- Redeploy frontend after fixing

### "CORS error"
**Solution**:
- Update `CORS_ORIGINS` in Railway
- Must be your Vercel URL
- Wait for automatic redeploy

### "Database connection failed"
**Solution**:
- Railway PostgreSQL must be running
- Copy exact DATABASE_URL from PostgreSQL service
- Don't modify the URL

---

## 📊 Expected Timeline

- ⏱️ GitHub push: 2 minutes
- ⏱️ Railway backend: 10 minutes
- ⏱️ Vercel frontend: 5 minutes
- ⏱️ Testing: 5 minutes
- **Total: ~20-25 minutes**

---

## 🎯 Success Checklist

- [ ] Git repository initialized
- [ ] Code pushed to GitHub (visible at https://github.com/rahulprajapat123/intel-hub-poc)
- [ ] Railway project created
- [ ] PostgreSQL database added to Railway
- [ ] All environment variables configured in Railway
- [ ] Backend deployed successfully on Railway
- [ ] Backend URL copied and saved
- [ ] Vercel account created
- [ ] Frontend project imported to Vercel
- [ ] Root directory set to `frontend`
- [ ] Environment variable added to Vercel
- [ ] Frontend deployed successfully
- [ ] Vercel URL copied
- [ ] CORS updated in Railway with Vercel URL
- [ ] Frontend loads without errors
- [ ] API documentation accessible
- [ ] Test data fetch successful

---

## 🆘 Need Help?

1. **Check deployment logs** in Railway/Vercel dashboard
2. **Read full guide**: DEPLOYMENT_GUIDE.md
3. **Platform docs**:
   - Railway: https://docs.railway.app
   - Vercel: https://vercel.com/docs

---

## 🎉 You're Done!

Once all steps complete, share your live URL:
```
https://your-project.vercel.app
```

**This is your working link! 🚀**

---

**Start now with Step 1 above!**
