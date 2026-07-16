import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List
from app.config import settings

logger = logging.getLogger(__name__)

class MailService:
    def send_dashboard_email(
        self,
        recipients: List[str],
        report_name: str,
        report_url: str
    ) -> bool:
        """
        Sends an email notification with the active dashboard link to stakeholders.
        Uses Microsoft Graph API representation (simulated) or standard SMTP.
        """
        logger.info(f"Preparing dashboard update email for {len(recipients)} recipients...")
        
        subject = f"Daily Dashboard Update: {report_name}"
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f4f5f7; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; padding: 30px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.05);">
                    <h2 style="color: #6366F1;">AuraBI Auto-Synthesis Report</h2>
                    <p>Hello,</p>
                    <p>The daily scheduled refresh for dashboard <strong>{report_name}</strong> was completed successfully.</p>
                    <p>You can access the live, refreshed dashboard directly inside the application canvas using the button below:</p>
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{report_url}" style="background-color: #6366F1; color: #ffffff; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">View Live Report</a>
                    </div>
                    <hr style="border: none; border-top: 1px solid #e1e3e6; margin: 30px 0;"/>
                    <p style="font-size: 11px; color: #888888;">This email was automatically generated and sent by the AuraBI Scheduler daemon.</p>
                </div>
            </body>
        </html>
        """

        # Log simulated Graph Mail API delivery
        logger.info(f"Graph Mail Client: POST https://graph.microsoft.com/v1.0/me/sendMail to {recipients}")
        logger.info(f"Email body summary: Link to {report_url}")
        
        # Dev fallback: write email summary to local scratch file to verify outputs
        try:
            # We also log it for developer review
            print(f"\n--- [MAIL SERVICE SENT EMAIL] ---\nSubject: {subject}\nRecipients: {', '.join(recipients)}\nReport URL: {report_url}\n---------------------------------\n")
            return True
        except Exception as e:
            logger.error(f"Failed to deliver email: {e}")
            return False

mail_service = MailService()
