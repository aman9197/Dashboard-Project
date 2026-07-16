import json
from unittest.mock import patch
from app.services.rag_service import rag_service

def test_parse_csv_schema_integers_and_doubles():
    csv_data = (
        "OrderID,Quantity,Price,OrderDate,CustomerName\n"
        "1001,5,19.99,2026-07-15,Alice\n"
        "1002,12,89.50,2026-07-16,Bob\n"
    )
    schema = rag_service.parse_csv_schema(csv_data, "CustomerSales.csv")
    
    assert schema["table_name"] == "CustomerSales"
    assert schema["row_count"] == 2
    
    columns = {col["name"]: col["dataType"] for col in schema["columns"]}
    assert columns["OrderID"] == "Int64"
    assert columns["Quantity"] == "Int64"
    assert columns["Price"] == "Double"
    assert columns["OrderDate"] == "DateTime"
    assert columns["CustomerName"] == "String"

def test_simulate_live_metadata():
    schema = rag_service.simulate_live_metadata("sqlserver://salesprod.database.windows.net")
    assert schema["table_name"] == "Sales"
    assert len(schema["columns"]) == 7
    assert schema["row_count"] == 25000

@patch("app.services.vector_db.VectorDB.query")
def test_retrieve_context_prompt_formatting(mock_query):
    mock_query.return_value = [
        {
            "kpi_name": "Total Sales",
            "description": "Sum of sales revenue",
            "dax_formula": "Total Sales = SUM(Sales[Revenue])"
        }
    ]
    
    schema = {
        "table_name": "Sales",
        "columns": [
            {"name": "Revenue", "dataType": "Double"},
            {"name": "Region", "dataType": "String"}
        ],
        "row_count": 150
    }
    
    context = rag_service.retrieve_context("show sales", schema)
    
    assert "system_grounding_prompt" in context
    assert "Total Sales = SUM(Sales[Revenue])" in context["system_grounding_prompt"]
    assert "Revenue (Double)" in context["system_grounding_prompt"]
    assert "Region (String)" in context["system_grounding_prompt"]
    assert len(context["retrieved_kpis"]) == 1
