import asyncio
import json
import logging
import os
from typing import Any, Dict, List
from app.services.mail_service import mail_service
from app.services.mcp_client import mcp_client

logger = logging.getLogger(__name__)

DATA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS_FILE = os.path.join(DATA_DIR, "data", "scheduled_jobs.json")

class BackgroundScheduler:
    def __init__(self) -> None:
        self.is_running = False
        self._task = None

    def load_jobs(self) -> List[Dict[str, Any]]:
        if not os.path.exists(JOBS_FILE):
            return []
        try:
            with open(JOBS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def save_job(self, job: Dict[str, Any]) -> None:
        jobs = self.load_jobs()
        # Deduplicate and overwrite based on database connection link
        jobs = [j for j in jobs if j.get("connection_link") != job.get("connection_link")]
        jobs.append(job)
        os.makedirs(os.path.dirname(JOBS_FILE), exist_ok=True)
        with open(JOBS_FILE, "w", encoding="utf-8") as f:
            json.dump(jobs, f, indent=2)

    def start(self) -> None:
        if not self.is_running:
            self.is_running = True
            self._task = asyncio.create_task(self._loop())
            logger.info("AuraBI Background Scheduler Daemon started.")

    def stop(self) -> None:
        self.is_running = False
        if self._task:
            self._task.cancel()
            logger.info("AuraBI Background Scheduler Daemon stopped.")

    async def _loop(self) -> None:
        # Give startup breathing room
        await asyncio.sleep(5)
        while self.is_running:
            try:
                jobs = self.load_jobs()
                for job in jobs:
                    logger.info(f"Scheduler Trigger: Refreshing daily pipeline for '{job.get('report_name')}'...")
                    
                    # 1. Trigger simulated Power BI refresh via MCP
                    schema_metadata = {
                        "table_name": "Sales",
                        "columns": [
                            {"name": "Revenue", "dataType": "Double"},
                            {"name": "Cost", "dataType": "Double"},
                            {"name": "Region", "dataType": "String"}
                        ],
                        "row_count": 12000
                    }
                    await mcp_client.orchestrate_dashboard(
                        schema_metadata=schema_metadata,
                        visuals=[], # Only refresh
                        access_token=None
                    )
                    
                    # 2. Send email notification to stakeholders
                    emails_str = job.get("emails", "")
                    emails = [e.strip() for e in emails_str.split(",") if e.strip()]
                    if emails:
                        mail_service.send_dashboard_email(
                            recipients=emails,
                            report_name=job.get("report_name"),
                            report_url="http://localhost:8000/?view=report"
                        )
                        
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in scheduler execution loop: {e}")
                
            # Run check every 60 seconds (simulated hourly/daily trigger in dev sandbox)
            await asyncio.sleep(60)

scheduler = BackgroundScheduler()
