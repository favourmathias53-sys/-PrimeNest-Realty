
from flask import Flask, request, jsonify, send_from_directory
import os
import resend
from pathlib import Path
from html import escape

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/enquiry", methods=["POST"])
def receive_enquiry():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    property_name = str(data.get("property", "")).strip()
    message = str(data.get("message", "")).strip()

    if not all([name, email, property_name, message]):
        return jsonify({
            "status": "error",
            "message": "Please complete all fields."
        }), 400

    try:
        resend.api_key = os.environ["RESEND_API_KEY"]

        email_html = f"""
        <h2>New PrimeNest Property Enquiry</h2>
        <p><strong>Customer:</strong> {escape(name)}</p>
        <p><strong>Email:</strong> {escape(email)}</p>
        <p><strong>Property:</strong> {escape(property_name)}</p>
        <p><strong>Message:</strong> {escape(message)}</p>
        """

        result = resend.Emails.send({
            "from": "PrimeNest <onboarding@resend.dev>",
            "to": ["favourmathias53@gmail.com"],
            "reply_to": email,
            "subject": f"New Property Enquiry - {property_name}",
            "html": email_html
        })

        print("EMAIL SENT:", result)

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
