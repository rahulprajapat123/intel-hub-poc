"""
n8n Cloud Integration Helper
Provides utilities to interact with n8n cloud API
"""
import requests
from typing import Optional, Dict, Any
from app.core.config import settings


class N8nCloudClient:
    """Client for interacting with n8n cloud API"""
    
    def __init__(self):
        self.base_url = settings.n8n_base_url
        self.api_token = settings.n8n_api_token
        self.workflow_id = settings.n8n_workflow_id
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def trigger_workflow(
        self, 
        data: Dict[str, Any],
        wait: bool = False
    ) -> Dict[str, Any]:
        """
        Trigger an n8n workflow execution
        
        Args:
            data: Payload to send to the workflow
            wait: Whether to wait for workflow completion
            
        Returns:
            Response from n8n API
        """
        if not self.base_url or not self.api_token:
            raise ValueError("n8n configuration is missing. Check N8N_BASE_URL and N8N_API_TOKEN")
        
        endpoint = f"{self.base_url}/api/v1/workflows/{self.workflow_id}/execute"
        
        try:
            response = requests.post(
                endpoint,
                headers=self.headers,
                json={"data": data},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error triggering n8n workflow: {e}")
            return {"error": str(e), "status": "failed"}
    
    def get_workflow_info(self) -> Optional[Dict[str, Any]]:
        """Get information about the configured workflow"""
        if not self.base_url or not self.api_token:
            return None
        
        endpoint = f"{self.base_url}/api/v1/workflows/{self.workflow_id}"
        
        try:
            response = requests.get(
                endpoint,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching workflow info: {e}")
            return None
    
    def get_executions(self, limit: int = 10) -> Optional[Dict[str, Any]]:
        """Get recent workflow executions"""
        if not self.base_url or not self.api_token:
            return None
        
        endpoint = f"{self.base_url}/api/v1/executions"
        params = {"workflowId": self.workflow_id, "limit": limit}
        
        try:
            response = requests.get(
                endpoint,
                headers=self.headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching executions: {e}")
            return None


# Singleton instance
n8n_client = N8nCloudClient()
