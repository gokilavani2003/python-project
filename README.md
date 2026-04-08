# Data Pipeline Technical Assessment

This is a complete solution for the Data Pipeline assessment. It consists of 3 services:
1. **Flask API (Mock Server)**: Serves customer data from a JSON file.
2. **FastAPI Pipeline Service**: Fetches paginated data from Flask, and upserts into PostgreSQL.
3. **PostgreSQL**: Stores the processed data.

## Prerequisites
- Docker & Docker Compose (running locally)

## How to Run

1. Start the application stack in detached mode:
   ```bash
   docker-compose up -d --build
   ```

2. Test the Flask Mock Server data output:
   ```bash
   curl "http://localhost:5000/api/customers?page=1&limit=5"
   ```

3. Trigger data ingestion via the FastAPI pipeline service:
   ```bash
   curl -X POST http://localhost:8000/api/ingest
   ```

4. Verify ingestion by fetching data from the database via FastAPI:
   ```bash
   curl "http://localhost:8000/api/customers?page=1&limit=5"
   ```
   
5. Verify single customer details:
   ```bash
   curl "http://localhost:8000/api/customers/CUST001"
   ```

6. To shut down the environment, run:
   ```bash
   docker-compose down
   ```
