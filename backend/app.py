from flask import Flask, request, jsonify, send_from_directory
import smtplib
import os
from email.message import EmailMessage
from pathlib import Path

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/enquiry", methods=["POST"])
def receive_enquiry():
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    property_name = data.get("property")
    message = data.get("message")

    print("NEW PROPERTY ENQUIRY")
    print("Customer:", name)
    print("Email:", email)
    print("Property:", property_name)
    print("Message:", message)

    try:
        sender = os.environ.get("PRIMENEST_EMAIL")
        password = os.environ.get("PRIMENEST_APP_PASSWORD")

        email_message = EmailMessage()
        email_message["Subject"] = f"New Property Enquiry - {property_name}"
        email_message["From"] = sender
        email_message["To"] = sender
        email_message["Reply-To"] = email

        email_message.set_content(
            f"Customer: {name}\n"
            f"Email: {email}\n"
            f"Property: {property_name}\n"
            f"Message: {message}"
        )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(email_message)

        return jsonify({
            "status": "success",
            "message": "Enquiry sent successfully!"
        })

    except Exception as error:
        print("EMAIL ERROR:", error)

        return jsonify({
            "status": "error",
            "message": "Enquiry received, but email delivery failed."
        }), 500


if __name__ == "__main__":
    app.run(debug=False)