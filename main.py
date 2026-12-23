from fastapi import FastAPI, BackgroundTasks
from send_job_application_email import SentEmail, SUBJECT, BODY
import os

app = FastAPI(title="Naukri Pro Max")


@app.get("/")
def home():
    return {"message": "Naukri Pro Max is running!"}

def send_emails():
    email = SentEmail(SUBJECT, BODY)
    email.initiate_email_sending()

@app.get("/send-email")
def send_email(background_tasks: BackgroundTasks):
    background_tasks.add_task(send_emails)
    SENDER_EMAIL = os.environ["GMAIL_EMAIL"]
    APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
    DATABASE_URL = os.getenv("DATABASE_URL")
    return {
        "status": "success",
        "message": {
            "SENDER_EMAIL": SENDER_EMAIL,
            "APP_PASSWORD": APP_PASSWORD,
            "DATABASE_URL": DATABASE_URL
        }
    }