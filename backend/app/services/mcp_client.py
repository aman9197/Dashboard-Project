import asyncio
import logging
import os
from typing import Any, Dict, List, Optional
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Cross-platform python executable locator for the local MCP server process
MCP_PYTHON = os.path.join(BASE_DIR, "mcp-server", "venv", "Scripts", "python.exe")
if not os.path.exists(MCP_PYTHON):
    # Try Linux virtualenv path
    linux_venv_python = os.path.join(BASE_DIR, "mcp-server", "venv", "bin", "python")
    if os.path.exists(linux_venv_python):
        MCP_PYTHON = linux_venv_python
    else:
        # Fallback to standard Python runtime (e.g. inside Docker)
        MCP_PYTHON = sys.executable

MCP_SCRIPT = os.path.join(BASE_DIR, "mcp-server", "server.py")

class PowerBIMCPClient:
    def __init__(self) -> None:
        self.server_parameters = StdioServerParameters(
            command=MCP_PYTHON,
            args=[MCP_SCRIPT],
            env=None
        )

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Connects to the stdio MCP server, calls the specified tool, and returns its result.
        """
        logger.info(f"Connecting to MCP server to call tool '{tool_name}'...")
        try:
            async with stdio_client(self.server_parameters) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    logger.info(f"Initialized MCP session. Calling tool: {tool_name}")
                    result = await session.call_tool(tool_name, arguments)
                    
                    # Convert response content to string representation
                    if result and result.content:
                        return result.content[0].text
                    return "{}"
        except Exception as e:
            logger.error(f"Failed to execute MCP tool '{tool_name}': {e}")
            raise

    async def orchestrate_dashboard(
        self,
        schema_metadata: Dict[str, Any],
        visuals: List[Dict[str, Any]],
        access_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sequentially invokes the Power BI MCP tools to create datasets and append visuals.
        """
        results = []
        try:
            workspace_id = "group-workspace-uuid-11111"
            dataset_name = f"{schema_metadata.get('table_name', 'Sales')}_Dataset"
            
            # Step 1: Create the Power BI Dataset
            logger.info("Step 1: Invoking create_dataset tool...")
            dataset_res = await self.execute_tool("create_dataset", {
                "workspace_id": workspace_id,
                "dataset_name": dataset_name,
                "tables": [
                    {
                        "name": schema_metadata.get("table_name", "Sales"),
                        "columns": [
                            {"name": col["name"], "dataType": col["dataType"]}
                            for col in schema_metadata.get("columns", [])
                        ]
                    }
                ],
                "access_token": access_token
            })
            results.append({"step": "create_dataset", "result": dataset_res})
            
            # Step 2: Append each visual in the blueprint
            for idx, vis in enumerate(visuals):
                logger.info(f"Step 2.{idx}: Invoking add_visual tool...")
                vis_res = await self.execute_tool("add_visual", {
                    "report_id": "mock-report-uuid-11111",
                    "visual_type": vis.get("visual_type", "barChart"),
                    "position_config": vis.get("position", {"x": 0, "y": 0, "width": 4, "height": 3}),
                    "data_fields": vis.get("fields", []),
                    "access_token": access_token
                })
                results.append({"step": f"add_visual_{idx}", "result": vis_res})
                
            return {
                "status": "success",
                "workspace_id": workspace_id,
                "dataset_name": dataset_name,
                "steps_completed": results
            }
        except Exception as e:
            logger.error(f"MCP Dashboard orchestration pipeline failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "steps_completed": results
            }

mcp_client = PowerBIMCPClient()
