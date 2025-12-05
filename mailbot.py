import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import time
import random
import os
from dotenv import load_dotenv
load_dotenv(override=True)

# ================= CONFIGURATION =================
MY_EMAIL = "your.email@domain.com"  # <--- PUT YOUR EMAIL HERE
MY_PASSWORD = os.getenv("EMAIL_PASSWORD") # <--- Loaded from .env file
CV_FILENAME = "your_cv.pdf"  # Your CV filename (must be in same directory)
CSV_FILENAME = "list.csv"  # Your contact list CSV file

# SMTP SETTINGS (Configure based on your email provider)
# For Gmail: smtp.gmail.com, port 587
# For Office365/Outlook: smtp.office365.com, port 587
SMTP_SERVER = "smtp.office365.com" 
SMTP_PORT = 587

# ================= THE SCRIPT =================

def send_emails():
    # 1. Load the contacts
    try:
        df = pd.read_csv(CSV_FILENAME)
        print(f"✅ Loaded {len(df)} contacts from {CSV_FILENAME}")
    except FileNotFoundError:
        print(f"❌ Error: Could not find {CSV_FILENAME}")
        return

    # 2. Loop through each contact
    for index, row in df.iterrows():
        company = row['Company']
        hr_name = row['HR Name']
        first_name = row['First Name']
        email_dest = row['Email']
        city = row['City']

        print(f"[{index+1}/{len(df)}] Preparing email for {company} ({email_dest})...")

        # --- LOGIC: GREETING ---
        # If the First Name is "Madame/Monsieur", use a formal greeting
        if "Madame/Monsieur" in str(first_name):
            greeting = "Madame, Monsieur,"
        else:
            greeting = f"Bonjour {first_name},"

        # --- LOGIC: EMAIL CONTENT ---
        # Customize this section with your own internship/job application details
        subject = f"Candidature Stage PFE : [Your Name] - [Your Position]"
        
        body = f"""{greeting}

Actuellement élève-ingénieur en dernière année à [Your University], je suis à la recherche d'un Stage de Fin d'Études (PFE) de 6 mois, débutant en [Month Year].

Votre entreprise, {company}, est une référence dans son secteur et je serais ravi de pouvoir contribuer à vos projets techniques au sein de vos équipes basées à {city}.

Pourquoi ma candidature ?
[Describe your skills and experience here]

Vous trouverez ci-joint mon CV détaillant ces expériences. Je serais ravi d'échanger avec vous lors d'un entretien pour détailler ma motivation.

En vous remerciant par avance pour l'attention portée à ma candidature.

Cordialement,

[Your Full Name]
[Your Title/Position]
📞 [Your Phone Number]
📧 [Your Email]
GitHub: [Your GitHub URL]
LinkedIn: [Your LinkedIn URL]
Portfolio: [Your Portfolio URL]
"""

        # --- SETUP MESSAGE ---
        msg = MIMEMultipart()
        msg['From'] = MY_EMAIL
        msg['To'] = email_dest
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # --- ATTACH CV ---
        try:
            with open(CV_FILENAME, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {CV_FILENAME}",
            )
            msg.attach(part)
        except FileNotFoundError:
            print(f"❌ Error: CV file '{CV_FILENAME}' not found. Skipping...")
            continue

        # --- SENDING ---
        try:
            # Connect to server for each mail to ensure stability over long pauses
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(MY_EMAIL, MY_PASSWORD)
            text = msg.as_string()
            server.sendmail(MY_EMAIL, email_dest, text)
            server.quit()
            
            print(f"✅ Email sent successfully to {email_dest}!")
            
            # --- SPAM PROTECTION DELAY ---
            # Random wait between 30 and 90 seconds to avoid spam detection
            wait_time = random.randint(30, 90) 
            print(f"⏳ Waiting {wait_time} seconds before next email to avoid spam detection...")
            time.sleep(wait_time)

        except Exception as e:
            print(f"❌ FAILED to send to {email_dest}. Error: {str(e)}")

    print("\n🎉 All operations completed.")

if __name__ == "__main__":
    send_emails()
