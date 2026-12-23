from fastapi import FastAPI
from send_job_application_email import SentEmail, SUBJECT, BODY

app = FastAPI(title="Naukri Pro Max")


@app.get("/")
def home():
    return {"message": "Naukri Pro Max is running!"}


@app.post("/send-email")
def send_email():

    email = SentEmail(SUBJECT, BODY)
    email.initiate_email_sending()

    return { "status": "success", "message": "Email sending process completed"}