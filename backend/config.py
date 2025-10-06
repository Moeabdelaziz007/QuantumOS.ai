import os
from dotenv import load_dotenv

# تحميل متغيرات البيئة
load_dotenv()

class Settings:
    # Supabase Configuration
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "your_supabase_url_here")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "your_supabase_anon_key_here")
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "your_openai_api_key_here")
    
    # Application Configuration
    APP_NAME: str = os.getenv("APP_NAME", "QuantumOS.ai")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

settings = Settings()
