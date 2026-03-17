"""
n8n Cloud Integration Helper
Provides utilities to interact with the n8n public API and webhook triggers.
"""
from typing import Optional, Dict, Any

import requests

from app.core.config import settings


class N8nCloudClient:
    """Client for interacting with n8n cloud API"""

    def __init__(self):
        self.base_url = settings.n8n_base_url.rstrip('/') if settings.n8n_base_url else ''
        self.api_token = settings.n8n_api_token
        self.workflow_id = settings.n8n_workflow_id
        self.trigger_url = settings.n8n_trigger_url
        self.last_error: str | None = None
        self.api_headers = {
            'X-N8N-API-KEY': self.api_token,
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

    def trigger_workflow(self, data: Dict[str, Any], wait: bool = False) -> Dict[str, Any]:
        """Trigger an n8n workflow through a webhook URL."""
        if not self.trigger_url:
            return {
                'status': 'failed',
                'error': 'N8N_TRIGGER_URL is not configured. Use a production webhook URL from an active n8n workflow.',
            }

        params = {'waitForCompletion': 'true'} if wait else None

        try:
            response = requests.post(
                self.trigger_url,
                json=data,
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            if 'application/json' in response.headers.get('Content-Type', ''):
                return response.json()
            return {'status': 'ok', 'response_text': response.text}
        except requests.exceptions.RequestException as exc:
            self.last_error = str(exc)
            return {'status': 'failed', 'error': self.last_error}

    def get_workflow_info(self) -> Optional[Dict[str, Any]]:
        """Get information about the configured workflow via the n8n public API."""
        if not self.base_url or not self.api_token or not self.workflow_id:
            self.last_error = 'Missing N8N_BASE_URL, N8N_API_TOKEN, or N8N_WORKFLOW_ID.'
            return None

        endpoint = f'{self.base_url}/api/v1/workflows/{self.workflow_id}'

        try:
            response = requests.get(endpoint, headers=self.api_headers, timeout=10)
            response.raise_for_status()
            self.last_error = None
            return response.json()
        except requests.exceptions.RequestException as exc:
            self.last_error = str(exc)
            return None

    def get_executions(self, limit: int = 10) -> Optional[Dict[str, Any]]:
        """Get recent workflow executions."""
        if not self.base_url or not self.api_token or not self.workflow_id:
            self.last_error = 'Missing N8N_BASE_URL, N8N_API_TOKEN, or N8N_WORKFLOW_ID.'
            return None

        endpoint = f'{self.base_url}/api/v1/executions'
        params = {'workflowId': self.workflow_id, 'limit': limit}

        try:
            response = requests.get(endpoint, headers=self.api_headers, params=params, timeout=10)
            response.raise_for_status()
            self.last_error = None
            return response.json()
        except requests.exceptions.RequestException as exc:
            self.last_error = str(exc)
            return None


n8n_client = N8nCloudClient()
