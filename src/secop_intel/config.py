from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SECOP_", env_file=".env", extra="ignore")

    # SECOP II contratos electrónicos, datos.gov.co (SODA / Socrata).
    base_url: str = "https://www.datos.gov.co/resource"
    dataset_id: str = "jbjy-vk9h"
    app_token: str = ""  # optional, raises rate limits
    openai_api_key: str = ""
    judge_model: str = "gpt-4o-mini"
    # Path to the editable brief prompt. Empty = packaged default prompts/brief_es.txt.
    brief_prompt_path: str = ""

    @property
    def dataset_url(self) -> str:
        return f"{self.base_url}/{self.dataset_id}.json"


settings = Settings()
