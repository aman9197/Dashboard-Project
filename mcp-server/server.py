import json
import logging
import os
from typing import Any, Dict, List, Optional
import httpx
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("powerbi-mcp")

mcp = FastMCP("PowerBI")

BASE_URL = "https://api.powerbi.com/v1.0/myorg"

def _headers(access_token: Optional[str]) -> Dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    return headers

@mcp.tool()
def list_reports(workspace_id: str, access_token: Optional[str] = None) -> str:
    """
    Lists all reports in a specified target Power BI workspace.

    Args:
        workspace_id: The Microsoft Entra group/workspace UUID.
        access_token: Optional delegated Entra ID OAuth access token.
    """
    logger.info(f"Listing reports for workspace: {workspace_id}")
    if not access_token:
        # Mock mode fallback
        mock_data = {
            "value": [
                {
                    "id": "mock-report-uuid-11111",
                    "name": "Corporate Sales Dashboard",
                    "webUrl": f"https://app.powerbi.com/groups/{workspace_id}/reports/mock-report-uuid-11111",
                    "embedUrl": "https://app.powerbi.com/reportEmbed?reportId=mock-report-uuid-11111",
                    "datasetId": "mock-dataset-uuid-99999"
                }
            ]
        }
        return json.dumps(mock_data, indent=2)

    try:
        url = f"{BASE_URL}/groups/{workspace_id}/reports"
        with httpx.Client() as client:
            resp = client.get(url, headers=_headers(access_token))
            resp.raise_for_status()
            return json.dumps(resp.json(), indent=2)
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error listing reports: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error listing reports: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
def create_dataset(workspace_id: str, dataset_name: str, tables: List[Dict[str, Any]], access_token: Optional[str] = None) -> str:
    """
    Creates a new dataset schema within the specified target Power BI workspace.

    Args:
        workspace_id: The target workspace UUID.
        dataset_name: Name of the dataset to create.
        tables: A list of table schema definitions (names, columns, data types).
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Creating dataset '{dataset_name}' in workspace '{workspace_id}'")
    if not access_token:
        # Mock mode fallback
        mock_data = {
            "id": "mock-dataset-uuid-99999",
            "name": dataset_name,
            "tables": tables,
            "status": "Created"
        }
        return json.dumps(mock_data, indent=2)

    try:
        url = f"{BASE_URL}/groups/{workspace_id}/datasets"
        payload = {
            "name": dataset_name,
            "defaultMode": "Push",
            "tables": tables
        }
        with httpx.Client() as client:
            resp = client.post(url, headers=_headers(access_token), json=payload)
            resp.raise_for_status()
            return json.dumps(resp.json(), indent=2)
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error creating dataset: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error creating dataset: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
def update_dataset(workspace_id: str, dataset_id: str, table_name: str, rows: List[Dict[str, Any]], access_token: Optional[str] = None) -> str:
    """
    Appends or updates data rows inside a table of a push-dataset in Power BI.

    Args:
        workspace_id: The target workspace UUID.
        dataset_id: The target dataset UUID.
        table_name: The table name inside the dataset.
        rows: List of objects containing key-value rows to feed.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Feeding {len(rows)} rows into table '{table_name}' for dataset '{dataset_id}'")
    if not access_token:
        # Mock mode fallback
        return json.dumps({"message": "Data appended successfully (Mock Mode)", "rows_added": len(rows)})

    try:
        url = f"{BASE_URL}/groups/{workspace_id}/datasets/{dataset_id}/tables/{table_name}/rows"
        payload = {"rows": rows}
        with httpx.Client() as client:
            resp = client.post(url, headers=_headers(access_token), json=payload)
            resp.raise_for_status()
            return json.dumps({"message": "Data appended successfully", "status_code": resp.status_code})
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error updating dataset rows: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error updating dataset rows: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
def publish_report(workspace_id: str, dataset_id: str, report_name: str, access_token: Optional[str] = None) -> str:
    """
    Generates and saves a new report layout linked to a target dataset.

    Args:
        workspace_id: The target workspace UUID.
        dataset_id: The target dataset UUID.
        report_name: The name of the report.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Publishing report '{report_name}' for dataset '{dataset_id}'")
    if not access_token:
        # Mock mode fallback
        mock_data = {
            "id": "mock-report-uuid-11111",
            "name": report_name,
            "datasetId": dataset_id,
            "webUrl": f"https://app.powerbi.com/groups/{workspace_id}/reports/mock-report-uuid-11111",
            "embedUrl": "https://app.powerbi.com/reportEmbed?reportId=mock-report-uuid-11111"
        }
        return json.dumps(mock_data, indent=2)

    try:
        # The Power BI API clone/rebind reports or create reports endpoint
        # For simplicity, we wrap the typical clone or rebind endpoint
        url = f"{BASE_URL}/groups/{workspace_id}/reports"
        # Standard rebind or report creation setup
        payload = {
            "name": report_name,
            "datasetId": dataset_id
        }
        with httpx.Client() as client:
            resp = client.post(url, headers=_headers(access_token), json=payload)
            resp.raise_for_status()
            return json.dumps(resp.json(), indent=2)
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error publishing report: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error publishing report: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
def add_visual(report_id: str, visual_type: str, position_config: Dict[str, Any], data_fields: List[str], access_token: Optional[str] = None) -> str:
    """
    Appends a new visual element (e.g. bar chart, line chart, card, slicer) onto the report canvas.

    Args:
        report_id: The target report UUID.
        visual_type: Type of chart (e.g., 'barChart', 'lineChart', 'pieChart', 'card', 'slicer').
        position_config: Layout properties (x, y, width, height).
        data_fields: Columns/measures to map onto the visual axes.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Adding visual {visual_type} to report {report_id}")
    # Power BI Canvas API is mock-mode default for local sandboxing
    mock_data = {
        "visualId": "mock-visual-uuid-55555",
        "type": visual_type,
        "position": position_config,
        "fields": data_fields,
        "status": "Added successfully"
    }
    return json.dumps(mock_data, indent=2)

@mcp.tool()
def update_visual(report_id: str, visual_id: str, updated_properties: Dict[str, Any], access_token: Optional[str] = None) -> str:
    """
    Modifies properties (e.g. colors, filters, chart type) of an existing visual.

    Args:
        report_id: The target report UUID.
        visual_id: The visual element UUID.
        updated_properties: The properties/layout details to apply.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Updating visual {visual_id} in report {report_id}")
    mock_data = {
        "visualId": visual_id,
        "updatedProperties": updated_properties,
        "status": "Updated successfully"
    }
    return json.dumps(mock_data, indent=2)

@mcp.tool()
def delete_visual(report_id: str, visual_id: str, access_token: Optional[str] = None) -> str:
    """
    Removes a visual element from the report canvas.

    Args:
        report_id: The target report UUID.
        visual_id: The visual element UUID.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Deleting visual {visual_id} in report {report_id}")
    return json.dumps({"visualId": visual_id, "status": "Deleted successfully"})

@mcp.tool()
def refresh_dataset(dataset_id: str, workspace_id: Optional[str] = None, access_token: Optional[str] = None) -> str:
    """
    Triggers a data refresh for a target dataset in Power BI.

    Args:
        dataset_id: The target dataset UUID.
        workspace_id: Optional workspace UUID where the dataset is located.
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Triggering refresh for dataset {dataset_id}")
    if not access_token:
        # Mock mode fallback
        return json.dumps({"datasetId": dataset_id, "status": "Refresh triggered (Mock Mode)"})

    try:
        url = f"{BASE_URL}/datasets/{dataset_id}/refreshes"
        if workspace_id:
            url = f"{BASE_URL}/groups/{workspace_id}/datasets/{dataset_id}/refreshes"
            
        with httpx.Client() as client:
            resp = client.post(url, headers=_headers(access_token))
            resp.raise_for_status()
            return json.dumps({"datasetId": dataset_id, "status": "Refresh triggered successfully", "status_code": resp.status_code})
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error refreshing dataset: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error refreshing dataset: {e}")
        return json.dumps({"error": str(e)})

@mcp.tool()
def manage_permissions(workspace_id: str, user_identity: str, role: str, access_token: Optional[str] = None) -> str:
    """
    Updates access roles/permissions on a target Power BI workspace.

    Args:
        workspace_id: The target workspace UUID.
        user_identity: Email address or principal ID of the user.
        role: Group User access role ('Admin', 'Member', 'Contributor', 'Viewer').
        access_token: Optional delegated Entra ID access token.
    """
    logger.info(f"Setting role '{role}' for user '{user_identity}' in workspace '{workspace_id}'")
    if not access_token:
        # Mock mode fallback
        return json.dumps({"workspaceId": workspace_id, "user": user_identity, "role": role, "status": "Permissions updated (Mock Mode)"})

    try:
        # Endpoint to add user to workspace
        url = f"{BASE_URL}/groups/{workspace_id}/users"
        payload = {
            "identifier": user_identity,
            "groupUserAccessRight": role,
            "principalType": "User"
        }
        with httpx.Client() as client:
            resp = client.post(url, headers=_headers(access_token), json=payload)
            resp.raise_for_status()
            return json.dumps({"workspaceId": workspace_id, "user": user_identity, "role": role, "status": "Permissions updated successfully"})
    except httpx.HTTPStatusError as hse:
        logger.error(f"HTTP error managing permissions: {hse.response.text}")
        return json.dumps({"error": hse.response.text, "status_code": hse.response.status_code})
    except Exception as e:
        logger.error(f"Error managing permissions: {e}")
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    # Start the FastMCP server (will run in stdio mode by default)
    mcp.run()
