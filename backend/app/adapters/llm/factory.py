from app.adapters.llm.anthropic_provider import AnthropicClient
from app.adapters.llm.mock import MockLLMClient
from app.adapters.llm.openai_provider import OpenAIClient
from app.core.config import settings


def get_llm_client():
    provider = settings.llm_provider.lower()
    if provider == "openai":
        return OpenAIClient()
    if provider == "anthropic":
        return AnthropicClient()
    return MockLLMClient()
