"""搜索路由 - 人口主表 + 车辆表车主聚合,支持仅录入车辆数据时首页也能显示"""
from datetime import date
from collections import defaultdict
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from database import get_db
from models import Vehicle, Population, DriverLicense

router = APIRouter()


def _build_person_row(p: Population, veh_count_map, veh_first_map, dl_map, children_map) -> dict:
    """Build a search result row from a Population record."""
    ic = p.id_card
    first_dl = dl_map.get(ic)
    vh = veh_first_map.get(ic)
    v_count = veh_count_map.get(ic, 0)

    family = []
    if p.father_id_card or p.father_name:
        family.append(f"父:{p.father_name or '未知'}")
    if p.mother_id_card or p.mother_name:
        family.append(f"母:{p.mother_name or '未知'}")
    for child_name in children_map.get(ic, [])[:3]:
        if child_name:
            family.append(f"子女:{child_name}")

    return {
        "id_card": ic,
        "name": p.name,
        "gender": p.gender,
        "birth_date": str(p.birth_date) if p.birth_date else None,
        "nation": p.nation or "-",
        "education": p.education or "-",
        "phone": p.phone or "-",
        "address": p.address or "-",
        "employer": p.employer or "-",
        "police_station": p.police_station or "-",
        "vehicle_count": v_count,
        "has_license": first_dl is not None,
        "license_type": first_dl.license_type if first_dl else None,
        "license_status": first_dl.status if first_dl else None,
        "license_points": first_dl.points if first_dl else None,
        "license_org": first_dl.issue_org if first_dl else None,
        "vehicle_plate": vh["plate"] if vh else None,
        "vehicle_brand": vh["brand"] if vh else None,
        "vehicle_model": vh["model"] if vh else None,
        "vehicle_color": vh["color"] if vh else None,
        "vehicle_status": vh["status"] if vh else None,
        "family_summary": "、".join(family) if family else "-",
    }


def _build_driver_only_row(ic: str, db: Session, veh_count_map, veh_first_map, dl_map) -> dict:
    """Build a search result row from driver-license-only person (not in population or vehicle table)."""
    first_dl = dl_map.get(ic)
    vh = veh_first_map.get(ic)
    v_count = veh_count_map.get(ic, 0)

    # Fallback to a fresh query in case dl_map doesn't have it
    if first_dl is None:
        first_dl = db.query(DriverLicense).filter(DriverLicense.id_card == ic).first()

    nm = first_dl.name if first_dl else None
    gd = first_dl.gender if first_dl else None
    bd = first_dl.birth_date if first_dl else None
    ph = None
    addr = None
    if first_dl:
        ph = first_dl.phone or first_dl.contact_phone
        addr = first_dl.address or first_dl.reg_address

    return {
        "id_card": ic,
        "name": nm,
        "gender": gd,
        "birth_date": str(bd) if bd else None,
        "nation": "-",
        "education": "-",
        "phone": ph or "-",
        "address": addr or "-",
        "employer": "-",
        "police_station": "-",
        "vehicle_count": v_count,
        "has_license": first_dl is not None,
        "license_type": first_dl.license_type if first_dl else None,
        "license_status": first_dl.status if first_dl else None,
        "license_points": first_dl.points if first_dl else None,
        "license_org": first_dl.issue_org if first_dl else None,
        "vehicle_plate": vh["plate"] if vh else None,
        "vehicle_brand": vh["brand"] if vh else None,
        "vehicle_model": vh["model"] if vh else None,
        "vehicle_color": vh["color"] if vh else None,
        "vehicle_status": vh["status"] if vh else None,
        "family_summary": "-",
    }


def _build_vehicle_owner_row(ic: str, db: Session, veh_count_map, veh_first_map, dl_map) -> dict:
    """Build a search result row from vehicle-only owner (not in population table)."""
    first_dl = dl_map.get(ic)
    v_count = veh_count_map.get(ic, 0)

    # Get first vehicle record directly (more reliable than veh_first_map for type safety)
    v_rec = db.query(Vehicle).filter(Vehicle.id_card == ic).first()
    nm = v_rec.name if v_rec else None
    addr = v_rec.address if v_rec else None
    plate = v_rec.plate_number if v_rec else None
    brand = v_rec.brand if v_rec else None
    ph = None
    if v_rec:
        if v_rec.phone_1:
            ph = v_rec.phone_1
        elif v_rec.phone_2:
            ph = v_rec.phone_2

    # Vehicle owner without population: gender is "其他" (treat company as person)
    return {
        "id_card": ic,
        "name": nm,
        "gender": "其他",
        "birth_date": None,
        "nation": "-",
        "education": "-",
        "phone": ph or "-",
        "address": addr or "-",
        "employer": "-",
        "police_station": "-",
        "vehicle_count": v_count,
        "has_license": first_dl is not None,
        "license_type": first_dl.license_type if first_dl else None,
        "license_status": first_dl.status if first_dl else None,
        "license_points": first_dl.points if first_dl else None,
        "license_org": first_dl.issue_org if first_dl else None,
        "vehicle_plate": plate,
        "vehicle_brand": brand,
        "vehicle_model": v_rec.model if v_rec else None,
        "vehicle_color": v_rec.color if v_rec else None,
        "vehicle_status": v_rec.status if v_rec else None,
        "family_summary": "-",
    }


@router.get("/search")
async def search(
    keyword: str = Query(None),
    name: str = Query(None),
    id_card: str = Query(None),
    gender: str = Query(None),
    plate_number: str = Query(None),
    vehicle_brand: str = Query(None),
    age_min: int = Query(None),
    age_max: int = Query(None),
    vehicle_count_min: int = Query(None),
    vehicle_count_max: int = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    # Step 1: Collect all unique id_cards from Population, Vehicle, and DriverLicense tables
    pop_ids = set()
    for row in db.query(Population.id_card).filter(Population.id_card.isnot(None)).all():
        if row[0]:
            pop_ids.add(row[0])
    veh_ids = set()
    for row in db.query(Vehicle.id_card).filter(Vehicle.id_card.isnot(None)).all():
        if row[0]:
            veh_ids.add(row[0])
    dl_ids = set()
    for row in db.query(DriverLicense.id_card).filter(DriverLicense.id_card.isnot(None)).all():
        if row[0]:
            dl_ids.add(row[0])
    all_ids = sorted(pop_ids | veh_ids | dl_ids)

    if not all_ids:
        return {"total": 0, "page": page, "page_size": page_size, "items": []}

    # Step 2: Batch queries for all data
    pop_rows = db.query(Population).filter(Population.id_card.in_(all_ids)).all()
    pop_map = {p.id_card: p for p in pop_rows}

    veh_counts = db.query(Vehicle.id_card, func.count(Vehicle.id)).filter(
        Vehicle.id_card.in_(all_ids)
    ).group_by(Vehicle.id_card).all()
    veh_count_map = {ic: cnt for ic, cnt in veh_counts}

    veh_first = (
        db.query(
            Vehicle.id_card,
            func.max(Vehicle.plate_number).label("plate"),
            func.max(Vehicle.brand).label("brand"),
            func.max(Vehicle.model).label("model"),
            func.max(Vehicle.color).label("color"),
            func.max(Vehicle.status).label("status"),
        )
        .filter(Vehicle.id_card.in_(all_ids))
        .group_by(Vehicle.id_card)
        .all()
    )
    veh_first_map = {
        r[0]: {
            "plate": r[1],
            "brand": r[2],
            "model": r[3],
            "color": r[4],
            "status": r[5],
        }
        for r in veh_first
    }

    dl_rows = db.query(DriverLicense).filter(DriverLicense.id_card.in_(all_ids)).all()
    dl_map = {}
    for dl in dl_rows:
        if dl.id_card not in dl_map:
            dl_map[dl.id_card] = dl

    # Children mapping
    child_rows = db.query(Population.father_id_card, Population.mother_id_card, Population.name).filter(
        or_(
            Population.father_id_card.in_(all_ids),
            Population.mother_id_card.in_(all_ids),
        )
    ).all()
    children_map = defaultdict(list)
    for cid in child_rows:
        if cid[0] and cid[0] in all_ids:
            children_map[cid[0]].append(cid[2])
        if cid[1] and cid[1] in all_ids:
            children_map[cid[1]].append(cid[2])

    # Step 3: Build rows and apply filters
    items = []
    for ic in all_ids:
        p = pop_map.get(ic)
        vh = veh_first_map.get(ic)
        v_count = veh_count_map.get(ic, 0)

        # Build row data
        if p:
            row = _build_person_row(p, veh_count_map, veh_first_map, dl_map, children_map)
            gd = p.gender
            nm = p.name
            bd = p.birth_date
        elif ic in veh_ids:
            # Vehicle-only owner (not in population)
            row = _build_vehicle_owner_row(ic, db, veh_count_map, veh_first_map, dl_map)
            gd = row["gender"]
            nm = row["name"]
            bd = None
        else:
            # Driver-license-only person (not in population or vehicle)
            row = _build_driver_only_row(ic, db, veh_count_map, veh_first_map, dl_map)
            gd = row["gender"]
            nm = row["name"]
            bd = None

        # Apply filters
        if name and (nm is None or name not in nm):
            continue
        if id_card and id_card not in ic:
            continue
        if gender and gd != gender:
            continue
        if age_min is not None or age_max is not None:
            if bd is None:
                continue
            today = date.today()
            if age_min is not None:
                max_year = today.year - age_min
                if bd > date(max_year, today.month, today.day):
                    continue
            if age_max is not None:
                min_year = today.year - age_max
                if bd < date(min_year, today.month, today.day):
                    continue
        if vehicle_count_min is not None and v_count < vehicle_count_min:
            continue
        if vehicle_count_max is not None and v_count > vehicle_count_max:
            continue
        if plate_number:
            if vh is None or vh["plate"] is None or plate_number not in vh["plate"]:
                continue
        if vehicle_brand:
            if vh is None or vh["brand"] is None or vehicle_brand not in vh["brand"]:
                continue
        if keyword:
            kw = f"%{keyword}%"
            found = False
            if p:
                if (p.name and keyword in p.name) or (p.id_card and keyword in p.id_card) or \
                   (p.address and keyword in p.address) or (p.phone and keyword in p.phone):
                    found = True
            if not found:
                v_match = db.query(Vehicle.id_card).filter(
                    Vehicle.id_card == ic,
                    or_(
                        Vehicle.name.like(kw), Vehicle.id_card.like(kw), Vehicle.plate_number.like(kw),
                        Vehicle.brand.like(kw), Vehicle.vin.like(kw),
                    )
                ).first()
                if v_match:
                    found = True
            if not found:
                dl_match = db.query(DriverLicense.id_card).filter(
                    DriverLicense.id_card == ic,
                    or_(
                        DriverLicense.name.like(kw), DriverLicense.id_card.like(kw),
                    )
                ).first()
                if dl_match:
                    found = True
            if not found:
                continue

        items.append(row)

    # Pagination
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    paged_items = items[start:end]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": paged_items,
    }
