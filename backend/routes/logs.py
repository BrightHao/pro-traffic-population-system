"""导入日志路由"""
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import ImportLog

router = APIRouter()

@router.get("/logs")
async def get_logs(
    import_type: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(ImportLog)
    if import_type:
        query = query.filter(ImportLog.import_type == import_type)
    query = query.order_by(ImportLog.import_time.desc())
    total = query.count()
    logs = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "id": log.id,
                "filename": log.filename,
                "import_type": log.import_type,
                "record_count": log.record_count,
                "import_time": log.import_time.strftime("%Y-%m-%d %H:%M:%S") if log.import_time else None,
            }
            for log in logs
        ],
    }

@router.get("/logs/stats")
async def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(ImportLog.id)).scalar()
    vehicle_count = db.query(func.sum(ImportLog.record_count)).filter(ImportLog.import_type == "vehicle").scalar() or 0
    population_count = db.query(func.sum(ImportLog.record_count)).filter(ImportLog.import_type == "population").scalar() or 0
    driver_count = db.query(func.sum(ImportLog.record_count)).filter(ImportLog.import_type == "driver_license").scalar() or 0
    return {
        "total_imports": total or 0,
        "vehicle_records": vehicle_count,
        "population_records": population_count,
        "driver_license_records": driver_count,
    }
