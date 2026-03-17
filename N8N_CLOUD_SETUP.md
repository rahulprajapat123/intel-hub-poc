# n8n Cloud Integration Setup

## Overview
This project has been updated to use an external n8n cloud instance instead of a local Docker container.

## Configuration Details

### n8n Cloud Instance
- **Host**: sahajk2089.app.n8n.cloud
- **Workflow URL**: https://sahajk2089.app.n8n.cloud/workflow/fBXjxdFDRi642o4k
- **Workflow ID**: fBXjxdFDRi642o4k
- **API Base URL**: https://sahajk2089.app.n8n.cloud

### Environment Variables Added
The following variables have been added to `.env`:

```bash
N8N_HOST=sahajk2089.app.n8n.cloud
N8N_API_TOKEN=<N8N_API_TOKEN>
N8N_WORKFLOW_ID=fBXjxdFDRi642o4k
N8N_BASE_URL=https://sahajk2089.app.n8n.cloud
```

## Changes Made

### 1. Docker Compose (`docker-compose.yml`)
- ✅ Local n8n service has been commented out
- ✅ The n8n container will no longer start with `docker compose up`
- ✅ Reduced to 3 services: postgres, backend, frontend

### 2. Backend Configuration (`backend/app/core/config.py`)
- ✅ Added n8n cloud configuration settings:
  - `n8n_host`
  - `n8n_api_token`
  - `n8n_workflow_id`
  - `n8n_base_url`

### 3. New n8n Cloud Client (`backend/app/utils/n8n_client.py`)
- ✅ Created Python client for n8n cloud API
- ✅ Methods for:
  - Triggering workflows
  - Getting workflow information
  - Fetching execution history

### 4. Enhanced n8n API Routes (`backend/app/api/routes/n8n.py`)
- ✅ Added test endpoint: `GET /n8n/test-connection`
- ✅ Added trigger endpoint: `POST /n8n/trigger`
- ✅ Existing webhook endpoints remain unchanged

## How to Restart Services

Run the following commands to restart the services without local n8n:

```powershell
# Stop all containers
docker compose down

# Start services (postgres, backend, frontend only)
docker compose up -d

# Check status
docker compose ps
```

Or use the provided script:
```powershell
.\restart_services.ps1
```

## Testing the n8n Cloud Connection

### Method 1: API Endpoint
Once the backend is running, test the connection:

```powershell
# Test n8n cloud connection
Invoke-WebRequest -Uri "http://localhost:8000/n8n/test-connection" -Method GET -UseBasicParsing | ConvertFrom-Json
```

Expected response:
```json
{
  "status": "connected",
  "workflow_id": "fBXjxdFDRi642o4k",
  "workflow_name": "Your Workflow Name",
  "base_url": "https://sahajk2089.app.n8n.cloud"
}
```

### Method 2: Trigger Workflow
Send a test payload to your n8n workflow:

```powershell
$body = @{
    "test" = "true"
    "source" = "backend-api"
    "message" = "Test from Intel Hub"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/n8n/trigger" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
```

### Method 3: Browser
Visit the API documentation and test interactively:
- http://localhost:8000/docs
- Navigate to the `/n8n/test-connection` endpoint
- Click "Try it out" and "Execute"

## Accessing Services

After restarting:

- **Backend API**: http://localhost:8000/docs
- **Frontend Dashboard**: http://localhost:3000/overview
- **n8n Cloud**: https://sahajk2089.app.n8n.cloud/workflow/fBXjxdFDRi642o4k
- **PostgreSQL**: localhost:5432

## Webhook Configuration in n8n

To receive data from the backend, configure webhooks in your n8n workflow:

### Backend Webhook Endpoints (for n8n to call):
- `POST http://localhost:8000/n8n/webhook/daily-monitoring`
- `POST http://localhost:8000/n8n/webhook/weekly-digest`
- `POST http://localhost:8000/n8n/webhook/community-signals`

### For External Access:
If n8n cloud needs to call your backend, you'll need to:
1. Expose your backend publicly (e.g., ngrok, cloudflare tunnel)
2. Update the webhook URLs in n8n to point to the public URL

Example using ngrok:
```powershell
ngrok http 8000
```
Then use the ngrok URL in your n8n webhooks (e.g., `https://abc123.ngrok.io/n8n/webhook/daily-monitoring`)

## Benefits of Cloud n8n

1. **No Local Resources**: Saves Docker memory and CPU
2. **Persistent Workflows**: Workflows survive local environment restarts
3. **Cloud Executions**: Workflows run in the cloud even when local services are down
4. **Easier Sharing**: Team members can access the same n8n instance
5. **Built-in Monitoring**: n8n cloud provides execution logs and history

## Troubleshooting

### Connection Issues
If `test-connection` fails:
1. Verify the API token is valid (tokens expire)
2. Check the workflow ID matches your n8n cloud workflow
3. Ensure network connectivity to sahajk2089.app.n8n.cloud
4. Check n8n cloud console for API access permissions

### Backend Not Reading Config
If environment variables aren't loaded:
1. Restart the backend container: `docker compose restart backend`
2. Check `.env` file exists in the project root
3. Verify no syntax errors in `.env`
4. Check backend logs: `docker compose logs backend`

### Token Expiration
The API token expires on: **February 13, 2026**
If the token expires, generate a new one from your n8n cloud account:
1. Go to Settings → API → Generate Token
2. Update `N8N_API_TOKEN` in `.env`
3. Restart backend

## Next Steps

1. ✅ Configure your workflow in n8n cloud at the provided URL
2. ✅ Set up webhook nodes in n8n to call the backend endpoints
3. ✅ Test the integration using the test endpoints
4. ✅ Monitor workflow executions in n8n cloud console
5. ✅ Optionally expose backend publicly for n8n cloud to trigger webhooks
