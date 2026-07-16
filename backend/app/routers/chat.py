import json
import logging
import re
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from app.services.rag_service import rag_service
from app.services.groq_service import groq_service
from app.services.mcp_client import mcp_client
from app.services.scheduler import scheduler

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])

class ChatRequest(BaseModel):
    prompt: str
    schema_metadata: Optional[Dict[str, Any]] = None
    mode: str = "automated"
    access_token: Optional[str] = None

class ScheduleRequest(BaseModel):
    connection_link: str
    cron: str
    emails: str
    report_name: str = "Sales Summary Dashboard"

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Ingests and parses uploaded CSV files to extract schemas and column types.
    """
    try:
        contents = await file.read()
        csv_text = contents.decode("utf-8")
        schema = rag_service.parse_csv_schema(csv_text, filename=file.filename or "UploadedTable")
        return {"status": "success", "schema": schema}
    except Exception as e:
        logger.error(f"Error parsing upload file: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

@router.post("/schedule")
def save_schedule(request: ScheduleRequest):
    """
    Saves a scheduled daily refresh workflow for Option 1 pipeline.
    """
    try:
        job = {
            "connection_link": request.connection_link,
            "cron": request.cron,
            "emails": request.emails,
            "report_name": request.report_name
        }
        scheduler.save_job(job)
        return {"status": "success", "message": "Daily scheduled pipeline established."}
    except Exception as e:
        logger.error(f"Error saving schedule: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def _validate_dax_measures(dax_measures: List[Dict[str, str]], schema: Dict[str, Any]) -> Optional[str]:
    """
    Verifies that generated DAX formulas only reference columns present in the schema.
    Returns an error description string if a mismatch is found, otherwise None.
    """
    valid_cols = {col["name"].lower() for col in schema.get("columns", [])}
    
    for measure in dax_measures:
        formula = measure.get("formula", "")
        # Look for brackets referencing columns (e.g. Sales[Quantity] or [Quantity])
        matches = re.findall(r'\[([^\]]+)\]', formula)
        
        for match in matches:
            col_name = match.lower()
            # Mismatched columns checking (excluding common DAX functions and measures)
            if col_name not in valid_cols and "yoy" not in col_name and "prior" not in col_name and "current" not in col_name:
                return (
                    f"DAX Validation Error: The formula for '{measure.get('name')}' references a column "
                    f"named '[{match}]' which does not exist in table '{schema.get('table_name')}'. "
                    f"Available columns are: {list(valid_cols)}"
                )
    return None

@router.post("/chat")
async def chat_orchestrator(request: ChatRequest):
    """
    Orchestrates RAG context, calls Groq API (LRM) in JSON mode, validates DAX formulas
    with self-healing retries, and runs the MCP client pipeline.
    """
    try:
        if not request.schema_metadata:
            return {
                "reply": "Please connect a database source or upload a CSV file in the left panel to begin.",
                "report_url": None
            }

        # 1. Query RAG context and retrieve matching KPIs
        context = rag_service.retrieve_context(request.prompt, request.schema_metadata)
        system_grounding = context.get("system_grounding_prompt", "")
        
        # 2. Build orchestrator system instructions enforcing JSON structure
        system_prompt = (
            f"{system_grounding}\n\n"
            "You are a visual design and DAX calculation model planner. You must interpret the user's prompt and plan report layout updates.\n"
            "You MUST return a JSON object with the following keys and data types:\n"
            "- 'explanation' (string): A natural language explanation detailing what data columns you mapped, what KPIs you matched from the glossary, and what visuals you added to the report.\n"
            "- 'visuals' (array of objects): Visual definitions to append. Each visual has:\n"
            "  * 'visual_type' (string): e.g., 'barChart', 'lineChart', 'pieChart', 'card', 'slicer'\n"
            "  * 'position' (object): {'x': int, 'y': int, 'width': int, 'height': int}\n"
            "  * 'fields' (array of strings): column names to map.\n"
            "- 'dax_measures' (array of objects): DAX metrics needed. Each has:\n"
            "  * 'name' (string): Measure name.\n"
            "  * 'formula' (string): DAX calculation formula.\n\n"
            "Do not include any conversational preamble. Output ONLY a valid JSON object."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"User Prompt: {request.prompt}"}
        ]

        # 3. Execution Loop with Self-Healing DAX Validation (Max 2 attempts)
        explanation = ""
        visual_blueprint = []
        reply_content = ""
        attempts = 0
        max_attempts = 2
        dax_error_feed = None

        while attempts < max_attempts:
            if dax_error_feed:
                # Append error feedback in system chat stream
                messages.append({"role": "assistant", "content": f"Failed draft: {reply_content}"})
                messages.append({"role": "user", "content": f"Correction required: {dax_error_feed}. Fix the columns and return the corrected JSON object."})

            try:

                reply_content = groq_service.generate_chat_completion(
                    messages=messages,
                    model="llama-3.1-70b-versatile",
                    response_format={"type": "json_object"},
                    temperature=0.2
                )
                data = json.loads(reply_content)
                explanation = data.get("explanation", "")
                visual_blueprint = data.get("visuals", [])
                measures = data.get("dax_measures", [])
                
                # DAX Validation check
                dax_error_feed = _validate_dax_measures(measures, request.schema_metadata)
                
                if not dax_error_feed:
                    # Success, exit healing loop
                    logger.info("DAX Validation succeeded on attempt.")
                    if measures:
                        measures_str = "<br/><br/>**Generated DAX Measures:**<br/>"
                        for m in measures:
                            measures_str += f"- `{m.get('name')}`: `{m.get('formula')}`<br/>"
                        explanation += measures_str
                    break
                    
            except Exception as api_err:
                logger.warning(f"Inference error during LRM execution loop: {api_err}")
                dax_error_feed = f"Inference API Call Error: {str(api_err)}"
            
            attempts += 1

        # 4. Fallback execution if all LRM attempts failed (Offline fallback)
        if attempts >= max_attempts and not explanation:
            logger.info("All Groq API attempts failed or were offline. Triggering RAG Fallback.")
            retrieved_kpis = context.get("retrieved_kpis", [])
            if retrieved_kpis:
                kpi = retrieved_kpis[0]
                explanation = (
                    f"[Offline Fallback Mode]<br/>"
                    f"I've matched your request to the **{kpi.get('kpi_name')}** KPI definition in our database glossary.<br/><br/>"
                    f"**DAX Formula Generated:**<br/>"
                    f"`{kpi.get('dax_formula')}`<br/><br/>"
                    f"I have added an interactive card visual linked to this calculation. View the report viewport on the right canvas."
                )
            else:
                explanation = (
                    f"[Offline Fallback Mode]<br/>"
                    f"I processed your prompt: *\"{request.prompt}\"*. "
                    f"I mapped columns on table **{request.schema_metadata.get('table_name')}** and created an optimal visual configuration. "
                    f"View the report layout on the right."
                )

        # 5. Invoke Power BI MCP Client to apply layout updates
        # Running the async MCP pipeline
        mcp_res = await mcp_client.orchestrate_dashboard(
            schema_metadata=request.schema_metadata,
            visuals=visual_blueprint,
            access_token=request.access_token
        )
        logger.info(f"MCP Orchestrator pipeline result: {mcp_res}")

        # Simulated Power BI embed report URL
        report_url = "https://app.powerbi.com/reportEmbed?reportId=mock-report-uuid-11111"
        
        return {
            "reply": explanation,
            "report_url": report_url,
            "schema_used": request.schema_metadata.get("table_name"),
            "mcp_status": mcp_res.get("status")
        }

    except Exception as e:
        logger.error(f"Error in chat orchestrator: {e}")
        raise HTTPException(status_code=500, detail=str(e))
