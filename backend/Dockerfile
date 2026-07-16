FROM python:3.11-slim

WORKDIR /app

# Copy requirement definitions
COPY backend/requirements.txt /app/backend/
COPY mcp-server/requirements.txt /app/mcp-server/

# Install combined dependencies
RUN pip install --no-cache-dir -r /app/backend/requirements.txt -r /app/mcp-server/requirements.txt

# Copy monorepo application modules
COPY backend /app/backend
COPY mcp-server /app/mcp-server
COPY frontend /app/frontend

WORKDIR /app/backend
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
