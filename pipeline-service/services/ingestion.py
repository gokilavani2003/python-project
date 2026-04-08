import logging
import requests
import os
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from models.customer import Customer

# Setup robust logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingestion")

MOCK_SERVER_URL = os.environ.get("MOCK_SERVER_URL", "http://mock-server:5000")

def fetch_and_upsert_data(db: Session):
    page = 1
    limit = 50
    processed_count = 0
    
    logger.info("Starting customer data ingestion process")
    
    while True:
        logger.info(f"Fetching page {page} with limit {limit}")
        try:
            # Enforce strict sensible timeouts gracefully
            response = requests.get(
                f"{MOCK_SERVER_URL}/api/customers", 
                params={"page": page, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch data from mock server: {e}")
            raise Exception(f"Failed to fetch data from mock server: {e}")
        
        customers = data.get("data", [])
        if not customers:
            logger.info("No more customers found. Exiting ingestion loop.")
            break
            
        upsert_data = []
        for c in customers:
            # Parse dates safely
            dob = c.get("date_of_birth")
            if dob:
                c["date_of_birth"] = datetime.strptime(dob, "%Y-%m-%d").date()
            
            created_at = c.get("created_at")
            if created_at:
                c["created_at"] = datetime.fromisoformat(created_at.replace("Z", "+00:00")).replace(tzinfo=None)
            
            upsert_data.append(c)

        if upsert_data:
            # Proper PostgreSQL Upsert implementation (Idempotency)
            stmt = insert(Customer).values(upsert_data)
            
            # Map out which columns to update, excluding the primary key itself on conflict
            update_dict = {
                c.name: c 
                for c in stmt.excluded 
                if c.name != 'customer_id' 
            }
            
            on_conflict_stmt = stmt.on_conflict_do_update(
                index_elements=['customer_id'],
                set_=update_dict
            )
            
            # Safe Database Transaction Block
            try:
                db.execute(on_conflict_stmt)
                db.commit()
                processed_count += len(upsert_data)
                logger.info(f"Successfully upserted {len(upsert_data)} records for page {page}.")
            except Exception as e:
                db.rollback()
                logger.error(f"Transaction failed, rolling back DB state. Error: {e}")
                raise Exception(f"Database error during upsert process: {e}")

        # Check total remaining pagination elements natively via target count
        total = data.get("total", 0)
        start = (page - 1) * limit
        
        if (start + len(customers)) >= total:
            logger.info("Reached end of data based on total count.")
            break
            
        page += 1

    logger.info(f"Ingestion fully completed. Total records processed: {processed_count}")
    return processed_count
