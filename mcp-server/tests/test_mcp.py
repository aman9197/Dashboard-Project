import json
from server import (
    list_reports,
    create_dataset,
    update_dataset,
    publish_report,
    add_visual,
    update_visual,
    delete_visual,
    refresh_dataset,
    manage_permissions
)

def test_list_reports_mock():
    workspace_id = "test-workspace-uuid"
    res = list_reports(workspace_id)
    data = json.loads(res)
    assert "value" in data
    assert len(data["value"]) == 1
    assert data["value"][0]["id"] == "mock-report-uuid-11111"
    assert workspace_id in data["value"][0]["webUrl"]

def test_create_dataset_mock():
    workspace_id = "test-workspace-uuid"
    dataset_name = "Finance Report"
    tables = [{"name": "Sales", "columns": [{"name": "Amount", "dataType": "Double"}]}]
    
    res = create_dataset(workspace_id, dataset_name, tables)
    data = json.loads(res)
    assert data["id"] == "mock-dataset-uuid-99999"
    assert data["name"] == dataset_name
    assert data["tables"] == tables

def test_update_dataset_mock():
    workspace_id = "test-workspace"
    dataset_id = "test-dataset"
    table_name = "Sales"
    rows = [{"Amount": 150.0}, {"Amount": 200.0}]
    
    res = update_dataset(workspace_id, dataset_id, table_name, rows)
    data = json.loads(res)
    assert "Mock Mode" in data["message"]
    assert data["rows_added"] == 2

def test_publish_report_mock():
    workspace_id = "test-workspace"
    dataset_id = "test-dataset"
    report_name = "Finance Dashboard"
    
    res = publish_report(workspace_id, dataset_id, report_name)
    data = json.loads(res)
    assert data["id"] == "mock-report-uuid-11111"
    assert data["name"] == report_name
    assert data["datasetId"] == dataset_id

def test_visual_tools_mock():
    report_id = "test-report"
    
    # test add
    res_add = add_visual(report_id, "barChart", {"x": 0, "y": 0}, ["Sales", "Region"])
    data_add = json.loads(res_add)
    assert data_add["visualId"] == "mock-visual-uuid-55555"
    assert data_add["type"] == "barChart"
    
    # test update
    res_up = update_visual(report_id, "mock-visual-uuid-55555", {"color": "Blue"})
    data_up = json.loads(res_up)
    assert data_up["visualId"] == "mock-visual-uuid-55555"
    assert data_up["updatedProperties"]["color"] == "Blue"
    
    # test delete
    res_del = delete_visual(report_id, "mock-visual-uuid-55555")
    data_del = json.loads(res_del)
    assert data_del["visualId"] == "mock-visual-uuid-55555"
    assert "Deleted" in data_del["status"]

def test_refresh_dataset_mock():
    dataset_id = "test-dataset"
    res = refresh_dataset(dataset_id)
    data = json.loads(res)
    assert data["datasetId"] == dataset_id
    assert "Mock Mode" in data["status"]

def test_manage_permissions_mock():
    workspace_id = "test-workspace"
    user_identity = "user@example.com"
    role = "Member"
    
    res = manage_permissions(workspace_id, user_identity, role)
    data = json.loads(res)
    assert data["workspaceId"] == workspace_id
    assert data["user"] == user_identity
    assert data["role"] == role
    assert "Mock Mode" in data["status"]
