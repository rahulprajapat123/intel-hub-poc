# Quick Deployment Script for GitHub

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Intel Hub - GitHub Deployment" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Initialize Git
Write-Host "[1/5] Initializing Git repository..." -ForegroundColor Yellow
$gitStatus = git status 2>&1 | Out-String
if ($gitStatus -match "not a git repository") {
    git init
    Write-Host "   ✅ Git initialized" -ForegroundColor Green
} else {
    Write-Host "   ✅ Git already initialized" -ForegroundColor Green
}

# Step 2: Add remote
Write-Host "`n[2/5] Configuring remote repository..." -ForegroundColor Yellow
$remotes = git remote 2>&1 | Out-String
if ($remotes -notmatch "origin") {
    git remote add origin https://github.com/rahulprajapat123/intel-hub-poc.git
    Write-Host "   ✅ Remote 'origin' added" -ForegroundColor Green
} else {
    Write-Host "   ✅ Remote 'origin' already exists" -ForegroundColor Green
    git remote set-url origin https://github.com/rahulprajapat123/intel-hub-poc.git
    Write-Host "   ✅ Remote URL updated" -ForegroundColor Green
}

# Step 3: Add all files
Write-Host "`n[3/5] Staging files..." -ForegroundColor Yellow
git add .
$stagedFiles = git diff --cached --name-only | Measure-Object -Line
Write-Host "   ✅ Staged $($stagedFiles.Lines) file(s)" -ForegroundColor Green

# Step 4: Commit
Write-Host "`n[4/5] Creating commit..." -ForegroundColor Yellow
$commitMessage = "Deploy: Intel Hub POC with SEC EDGAR integration and n8n workflows"
git commit -m $commitMessage
Write-Host "   ✅ Commit created" -ForegroundColor Green

# Step 5: Push
Write-Host "`n[5/5] Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "   You may be prompted for GitHub credentials" -ForegroundColor Gray
Write-Host "   Use your GitHub username and Personal Access Token" -ForegroundColor Gray

git branch -M main
$pushResult = git push -u origin main 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ Successfully pushed to GitHub!" -ForegroundColor Green
} else {
    Write-Host "   ⚠️  Push failed or requires authentication" -ForegroundColor Yellow
    Write-Host "`n   If authentication failed:" -ForegroundColor Yellow
    Write-Host "   1. Go to: https://github.com/settings/tokens" -ForegroundColor Gray
    Write-Host "   2. Generate new token (classic) with 'repo' scope" -ForegroundColor Gray
    Write-Host "   3. Use token as password when prompted" -ForegroundColor Gray
    Write-Host "`n   Then run: git push -u origin main" -ForegroundColor Cyan
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`n1. Verify on GitHub:" -ForegroundColor Yellow
Write-Host "   https://github.com/rahulprajapat123/intel-hub-poc" -ForegroundColor Cyan

Write-Host "`n2. Deploy Backend to Railway:" -ForegroundColor Yellow
Write-Host "   - Go to: https://railway.app" -ForegroundColor Gray
Write-Host "   - Click 'New Project' → 'Deploy from GitHub repo'" -ForegroundColor Gray
Write-Host "   - Select your repository" -ForegroundColor Gray
Write-Host "   - Add PostgreSQL database" -ForegroundColor Gray
Write-Host "   - Configure environment variables (see DEPLOYMENT_GUIDE.md)" -ForegroundColor Gray

Write-Host "`n3. Deploy Frontend to Vercel:" -ForegroundColor Yellow
Write-Host "   - Go to: https://vercel.com" -ForegroundColor Gray
Write-Host "   - Click 'Add New' → 'Project'" -ForegroundColor Gray
Write-Host "   - Import your repository" -ForegroundColor Gray
Write-Host "   - Set Root Directory: 'frontend'" -ForegroundColor Gray
Write-Host "   - Add environment variable: NEXT_PUBLIC_API_BASE_URL" -ForegroundColor Gray

Write-Host "`n4. Read full guide:" -ForegroundColor Yellow
Write-Host "   DEPLOYMENT_GUIDE.md" -ForegroundColor Cyan

Write-Host "`n========================================`n" -ForegroundColor Cyan
