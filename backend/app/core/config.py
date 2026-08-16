from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "CeylonPath AI"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Database and RAG configurations
    DATABASE_URL: str = "sqlite:///../data/ceylonpath.db"
    VECTOR_STORE_PATH: str = "../data/vectors"

    class Config:
        case_sensitive = True

settings = Settings()
