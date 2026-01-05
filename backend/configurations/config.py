from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv
load_dotenv()


class Config(BaseSettings):
    """It will automatically read environment variables into fields.
    """

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY","")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY","")
    MONGODB_URI: str = os.getenv("MONGODB_URI","")
    HOST: str = os.getenv("HOST","")
    PORT: str = os.getenv("PORT","")
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY","")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM","")
    SOURCE_FILENAME: str = os.getenv("SOURCE_FILENAME","data.txt")
    GMAIL_SENDER_EMAIL: str = os.getenv("GMAIL_SENDER_EMAIL", "")
    GMAIL_APP_PASSWORD: str = os.getenv("GMAIL_APP_PASSWORD", "")
    


config = Config()
