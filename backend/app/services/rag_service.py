import csv
import io
import logging
import os
import re
from typing import Any, Dict, List, Optional
from app.services.vector_db import vector_db

logger = logging.getLogger(__name__)

class RAGService:
    def parse_csv_schema(self, csv_content: str, filename: str = "UploadedTable") -> Dict[str, Any]:
        """
        Parses raw CSV content to extract headers, infer datatypes, and count rows.
        """
        # Clean up table name from filename
        table_name = re.sub(r"\.[^.]+$", "", filename)
        table_name = re.sub(r"[^a-zA-Z0-9_]", "_", table_name)
        
        f = io.StringIO(csv_content)
        reader = csv.reader(f)
        
        try:
            headers = next(reader)
        except StopIteration:
            return {"table_name": table_name, "columns": [], "row_count": 0}
            
        columns = [{"name": h.strip(), "dataType": "String"} for h in headers]
        
        # Read a sample of rows to infer types
        sample_rows: List[List[str]] = []
        row_count = 0
        for row in reader:
            row_count += 1
            if len(sample_rows) < 100:
                sample_rows.append(row)
        
        # Simple type inference logic
        for col_idx, col in enumerate(columns):
            inferred_type = "String"
            values = [row[col_idx].strip() for row in sample_rows if col_idx < len(row) and row[col_idx].strip()]
            
            if values:
                # Check if all values are numeric
                is_int = True
                is_double = True
                is_date = True
                
                for val in values:
                    # Int check
                    if not re.match(r"^-?\d+$", val):
                        is_int = False
                    # Double check
                    if not re.match(r"^-?\d+(\.\d+)?$", val):
                        is_double = False
                    # Date check (YYYY-MM-DD or MM/DD/YYYY or similar)
                    if not re.match(r"^\d{4}[-/]\d{2}[-/]\d{2}(\s\d{2}:\d{2}:\d{2})?$", val) and \
                       not re.match(r"^\d{1,2}[-/]\d{1,2}[-/]\d{2,4}(\s\d{2}:\d{2}:\d{2})?$", val):
                        is_date = False
                        
                if is_int:
                    inferred_type = "Int64"
                elif is_double:
                    inferred_type = "Double"
                elif is_date:
                    inferred_type = "DateTime"
                    
            col["dataType"] = inferred_type
            
        return {
            "table_name": table_name,
            "columns": columns,
            "row_count": row_count
        }

    def simulate_live_metadata(self, connection_link: str) -> Dict[str, Any]:
        """
        Simulates parsing schemas from a live database connection URL.
        """
        logger.info(f"Simulating connection query to: {connection_link}")
        # Returns standard mock metadata representing organization data
        return {
            "table_name": "Sales",
            "columns": [
                {"name": "OrderID", "dataType": "Int64"},
                {"name": "OrderDate", "dataType": "DateTime"},
                {"name": "CustomerID", "dataType": "Int64"},
                {"name": "Revenue", "dataType": "Double"},
                {"name": "Cost", "dataType": "Double"},
                {"name": "Profit", "dataType": "Double"},
                {"name": "Region", "dataType": "String"}
            ],
            "row_count": 25000
        }

    def retrieve_context(self, user_prompt: str, schema_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retrieves matching business glossary metrics and aggregates them with schema details.
        """
        # Query vector store for related KPIs
        vector_db.load()
        kpis = vector_db.query(user_prompt, top_k=3)
        
        # Format the schema context
        table_name = schema_metadata.get("table_name", "UnknownTable")
        cols_str = ", ".join([f"{col['name']} ({col['dataType']})" for col in schema_metadata.get("columns", [])])
        row_count = schema_metadata.get("row_count", 0)
        
        schema_context = (
            f"Table Name: {table_name}\n"
            f"Columns: {cols_str}\n"
            f"Total Rows: {row_count}\n"
        )
        
        # Format the matching KPIs context
        kpi_context = ""
        for idx, kpi in enumerate(kpis):
            kpi_context += (
                f"{idx+1}. KPI Name: {kpi.get('kpi_name')}\n"
                f"   Description: {kpi.get('description')}\n"
                f"   Recommended DAX: {kpi.get('dax_formula')}\n"
            )
            
        system_grounding_prompt = (
            "You are an expert BI consultant and Power BI dashboard developer.\n"
            "Ground your visual planning and calculation generation using the active dataset details below.\n\n"
            "### Target Database Schema Context:\n"
            f"{schema_context}\n"
            "### Relevant KPI & DAX Calculation Glossary:\n"
            f"{kpi_context if kpi_context else 'No matching KPI formulas found in knowledge base.'}\n"
            "Ensure that any DAX formulas you output strictly refer to the actual table names and column headers declared in the schema context above."
        )
        
        return {
            "system_grounding_prompt": system_grounding_prompt,
            "retrieved_kpis": kpis,
            "schema_metadata": schema_metadata
        }

rag_service = RAGService()
