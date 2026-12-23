
import os
from dotenv import load_dotenv
import smtplib
import psycopg2
import time
import json
from email.message import EmailMessage
from datetime import datetime

load_dotenv()

SENDER_EMAIL = os.environ["GMAIL_EMAIL"]
APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
DATABASE_URL = os.getenv("DATABASE_URL")

RESUME_PATH = "Viswa_K_Python_Developer.pdf"

SUBJECT = "Application for Python Developer / Django Developer Opportunity"

BODY = """Dear Hiring Team at {company_name},

I hope you are doing well.

I am a Python Developer with professional experience in developing and maintaining web applications using Python and Django. I am currently working at EQL Financial Technologies (IndiaFilings), contributing to the IndiaFilings platform and CustomerCentral, an internal CRM application.

My technical skills include Python, Django, FastAPI, SQL, REST API integration, AWS services, Linux, Git and backend application development.

I am currently serving my notice period, with approximately 10 days remaining, and actively looking for new opportunities as a Python Developer / Django Developer.

I am currently based in Chennai, Tamil Nadu, and would be interested in exploring suitable opportunities at {company_name}.

I have attached my updated resume for your review and consideration. It includes details about my technical skills, professional experience and projects.

If there are no suitable openings currently available at {company_name}, I would appreciate it if you could guide me towards other relevant job opportunities in Chennai through your professional network.

Thank you for your time and consideration. I look forward to hearing from you.

Best regards,
Viswa K
Python Developer
Phone: +917708449229
Email: viswa.kalaiyarasan@gmail.com
LinkedIn: https://www.linkedin.com/in/viswa-k-107706270
"""


class SentEmail():

    def __init__(self,subject,body):
        self.subject = subject
        self.body = body

    def get_db_connection(self):
        try:
            conn = psycopg2.connect(DATABASE_URL, sslmode="require")
            return conn

        except psycopg2.Error as error:
            print(f"Database connection failed: {error}")
            return None

    def is_already_sent(self, recipient):

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:

                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM companies c
                            JOIN email_logs e
                                ON c.id = e.company_id
                            WHERE c.email = %s
                            AND e.status = 'sent'
                        )
                    """, (recipient,))

                    return cursor.fetchone()[0]

        except Exception as e:
            print(f"Database check failed: {e}")
            raise

    def write_sent_log(self, company_name, recipient):

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:

                    cursor.execute("""
                        SELECT id
                        FROM companies
                        WHERE email = %s
                    """, (recipient,))

                    company = cursor.fetchone()

                    if not company:
                        print(f"Company not found: {company_name}")
                        return

                    company_id = company[0]

                    cursor.execute("""
                        INSERT INTO email_logs
                        (company_id, sent_at, status, response_received)
                        VALUES (%s, NOW(), 'sent', FALSE)
                    """, (company_id,))

            print(f"Sent log saved: {company_name}")

        except Exception as e:
            print(f"Failed to save sent log: {e}")
            raise
    
    def get_company_emails(self):
        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:

                    cursor.execute("""
                        SELECT c.id, c.company_name, c.email
                            FROM companies c
                            WHERE NOT EXISTS (
                                SELECT 1
                                FROM email_logs e
                                WHERE e.company_id = c.id
                                AND e.status = 'sent'
                            )
                        ORDER BY c.id
                        LIMIT 5;
                    """)

                    companies = cursor.fetchall()
                    return [{ "company_name": row[1], "email": row[2]} for row in companies ]

        except Exception as e:
            print(f"Failed to fetch companies: {e}")
            raise

    def initiate_email_sending(self):
        print("hello")
        return
        company_emails = self.get_company_emails()

        if not os.path.isfile(RESUME_PATH):
            raise FileNotFoundError("Resume PDF not found!")

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)

            for company in company_emails:
                company_name = company["company_name"]
                recipient = company["email"]

                try:
                    if self.is_already_sent(recipient):
                        print(f"SKIPPED: {company_name} | {recipient} already contacted")
                        continue

                    msg = EmailMessage()
                    msg["From"] = SENDER_EMAIL
                    msg["To"] = recipient
                    msg["Subject"] = self.subject

                    formatted_body = self.body.format(company_name=company_name)
                    msg.set_content(formatted_body)

                    with open(RESUME_PATH, "rb") as pdf:
                        msg.add_attachment(
                            pdf.read(), maintype="application", subtype="pdf", filename="Viswa_K_Python_Developer.pdf"
                        )

                    server.send_message(msg)
                    self.write_sent_log(company_name, recipient)
                    print(f"SENT: {company_name} | {recipient}")
                    time.sleep(30)

                except Exception as error:
                    print(f"FAILED: {company_name} | {recipient} | {error}")

email = SentEmail(SUBJECT,BODY)
email.initiate_email_sending()
