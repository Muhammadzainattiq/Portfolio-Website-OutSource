from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.health_check_routes import health_check_router
from routes.chat_routes import chat_router

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(chat_router)
app.include_router(health_check_router)