from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from database import get_db, engine, Base, wait_for_db
from models.customer import Customer
from services.ingestion import fetch_and_upsert_data

def init_db():
    wait_for_db()
    Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables on startup
    init_db()
    yield

app = FastAPI(title="Pipeline Service", lifespan=lifespan)

@app.post("/api/ingest")
def ingest_data(db: Session = Depends(get_db)):
    try:
        processed = fetch_and_upsert_data(db)
        return {"status": "success", "records_processed": processed}
    except Exception as e:
        # Return 502 Bad Gateway if ingestion integration failed
        raise HTTPException(status_code=502, detail=f"Ingestion failed: {str(e)}")

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number must be >= 1"), 
    limit: int = Query(10, gt=0, le=100, description="Items per page must be > 0 and <=100"), 
    db: Session = Depends(get_db)
):
    skip = (page - 1) * limit
    customers = db.query(Customer).offset(skip).limit(limit).all()
    total = db.query(Customer).count()
    
    return {
        "data": customers,
        "total": total,
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
    return customer
