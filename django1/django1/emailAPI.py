import smtplib
import ssl

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from django.conf import settings


def sendMail(email, name):

    me = settings.EMAIL_HOST_USER
    password = settings.EMAIL_HOST_PASSWORD

    if not me or not password:
        raise ValueError("Email configuration is missing")

    msg = MIMEMultipart("alternative")

    msg["From"] = formataddr(
        ("Student Assignment Assistant", me)
    )

    msg["To"] = email
    msg["Subject"] = "Registration Successful!"

    text = f"""
Dear {name},

Congratulations!

You have successfully completed your registration
on Student Assignment Assistant.

You can now log in, upload assignments,
submit solutions and track your academic progress.

Thank you for joining us!

Best Regards,
Student Assignment Assistant Team
"""

    msg.attach(MIMEText(text, "plain", "utf-8"))

    with smtplib.SMTP(
        settings.EMAIL_HOST,
        settings.EMAIL_PORT,
        timeout=10
    ) as server:

        server.ehlo()

        server.starttls(
            context=ssl.create_default_context()
        )

        server.ehlo()

        server.login(me, password)

        server.send_message(msg)