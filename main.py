from fastapi import FastAPI, BackgroundTasks
from send_job_application_email import SentEmail, SUBJECT, BODY

app = FastAPI(title="Naukri Pro Max")


@app.get("/")
def home():
    return {"message": "Naukri Pro Max is running!"}

def send_emails():
    email = SentEmail(SUBJECT, BODY)
    email.initiate_email_sending()

@app.get("/send-email")
def send_email(background_tasks: BackgroundTasks):

    email = SentEmail(SUBJECT, BODY)
    email.initiate_email_sending()

    background_tasks.add_task(send_emails)

    return { "status": "success", "message": "Email sending process completed"}