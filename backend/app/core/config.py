from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    app_name: str = 'Intel Partner Experience Intelligence Hub'
    app_env: str = 'development'
    api_host: str = '0.0.0.0'
    api_port: int = 8000
    log_level: str = 'INFO'
    cors_origins: str = 'http://localhost:3000'

    database_url: str = 'postgresql+psycopg://intel:intel@localhost:5432/intel_hub'

    llm_provider: str = 'mock'
    openai_api_key: str = ''
    openai_model: str = 'gpt-4.1-mini'
    openai_base_url: str = 'https://api.openai.com/v1'
    openai_timeout_seconds: int = 45
    anthropic_api_key: str = ''
    anthropic_model: str = 'claude-3-5-sonnet-latest'

    apify_api_token: str = ''
    reddit_client_id: str = ''
    reddit_client_secret: str = ''
    reddit_user_agent: str = 'intel-hub-poc'
    sec_edgar_user_agent: str = 'Intel-Hub research@example.com'

    # n8n Cloud Configuration
    n8n_host: str = ''
    n8n_api_token: str = ''
    n8n_workflow_id: str = ''
    n8n_base_url: str = ''
    n8n_trigger_url: str = ''


settings = Settings()
