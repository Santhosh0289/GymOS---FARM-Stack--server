from datetime import datetime
from typing import Optional

def days_between(start: datetime, end: datetime) -> int:
    return max(0, (end - start).days)

def is_expired(end_date: datetime) -> bool:
    return datetime.utcnow() > end_date

def paginate(query_list: list, page: int = 1, limit: int = 20) -> dict:
    start = (page - 1) * limit
    end = start + limit
    return {
        "total": len(query_list),
        "page": page,
        "limit": limit,
        "data": query_list[start:end]
    }

def serialize_id(doc) -> dict:
    """Convert Beanie document to dict with string id."""
    d = doc.dict()
    d["id"] = str(doc.id)
    return d

def format_duration(minutes: Optional[int]) -> str:
    if not minutes:
        return "N/A"
    h, m = divmod(minutes, 60)
    return f"{h}h {m}m" if h else f"{m}m"