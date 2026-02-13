import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, To

def send_alert(to_emails, monitor_name, pending_count, details, api_key, from_email):
    if not api_key or not from_email:
        print("SendGrid API Key or From Email not configured. Skipping email.")
        return

    # Handle multiple recipients (comma-separated string or list)
    if isinstance(to_emails, str):
        recipients = [email.strip() for email in to_emails.split(',')]
    else:
        recipients = to_emails

    message = Mail(
        from_email=from_email,
        to_emails=recipients,
        subject=f"JobWatchr Alert: {monitor_name} Pending Jobs Detected",
        html_content=f"""
        <h2>JobWatchr Alert</h2>
        <p>The monitor <strong>{monitor_name}</strong> has detected <strong>{pending_count}</strong> pending jobs that have exceeded the threshold.</p>
        <p><strong>Details:</strong></p>
        <ul>
            {"".join([f"<li>ID: {d['id']} | Since: {d['timestamp']}</li>" for d in details])}
        </ul>
        <p>Please check your service immediately.</p>
        """
    )

    try:
        sg = SendGridAPIClient(api_key)
        response = sg.send(message)
        return True
    except Exception as e:
        print(f"Failed to send email via SendGrid: {e}")
        return False
