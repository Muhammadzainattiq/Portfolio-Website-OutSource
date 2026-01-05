from fastapi import BackgroundTasks, Depends, APIRouter
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from fastapi import Depends
from models.chat_model import ChatRequest, SendEmailRequest
from configurations.db import chat_collection
from utils.chat_agent_utils import respond, save_history
from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage
from configurations.config import config
load_dotenv()

chat_router = APIRouter()

@chat_router.post("/api/chat")
async def chat_endpoint(chat_request: ChatRequest, background_tasks: BackgroundTasks):
    try:
        user_id = chat_request.user_id
        user_message = chat_request.message
        result = await respond(user_id, user_message)
        background_tasks.add_task(save_history, user_id, user_message, result)
        return JSONResponse(status_code=200, content={"response": result.get("response", ""), "section": result.get("section")})
    except Exception as e:
        print("Error while working on chat request: ",str(e))
        return JSONResponse(status_code=500, content={"error": "We are facing an error. Please try again later."})

@chat_router.get("/api/chatHistory/{user_id}")
async def get_chat_history(user_id: str):
    try:
        record = chat_collection.find_one({"user_id": user_id})
        if not record or "history" not in record:
            return JSONResponse(status_code=200, content={"history": []})
        history=[
            {"role": msg["role"], "content": msg["content"]} for msg in record["history"]
        ]
        history.reverse()
        return JSONResponse(status_code=200, content={"history": history})
    except Exception as e:
        print("Error while working on chatHistory request: ",str(e))
        return JSONResponse(status_code=500, content={"error": "We are facing an error. Please try again later."})

@chat_router.post("/api/sendEmail")
async def send_email(request: SendEmailRequest):
    try:
        if not config.GMAIL_SENDER_EMAIL or not config.GMAIL_APP_PASSWORD:
            return JSONResponse(status_code=500, content={"error": "Email is not configured on server."})
        
        # Remove spaces from app password (Gmail App Passwords should be 16 chars without spaces)
        app_password = config.GMAIL_APP_PASSWORD.replace(" ", "")
        
        # Debug: Print email and password length (don't print actual password)
        print(f"Email: {config.GMAIL_SENDER_EMAIL}")
        print(f"Password length: {len(app_password)}")
        print(f"Password starts with: {app_password[:4]}...")

        msg = EmailMessage()
        msg["Subject"] = request.subject
        msg["From"] = config.GMAIL_SENDER_EMAIL
        msg["To"] = request.to
        if request.cc:
            msg["Cc"] = ", ".join([str(e) for e in request.cc])
        if request.bcc:
            msg["Bcc"] = ", ".join([str(e) for e in request.bcc])

        if request.is_html:
            msg.add_alternative(request.body, subtype="html")
        else:
            msg.set_content(request.body)

        # Try TLS first, then SSL
        try:
            with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
                smtp.starttls()
                smtp.login(config.GMAIL_SENDER_EMAIL, app_password)
                smtp.send_message(msg)
        except:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(config.GMAIL_SENDER_EMAIL, app_password)
                smtp.send_message(msg)

        return JSONResponse(status_code=200, content={"message": "Email sent successfully."})
    except Exception as e:
        print("Error while sending email: ", str(e))
        return JSONResponse(status_code=500, content={"error": "Failed to send email."})
