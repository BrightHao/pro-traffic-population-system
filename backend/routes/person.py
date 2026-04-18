"""人员详情路由"""
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models import Vehicle, Population, DriverLicense

router = APIRouter()

def calculate_age(birth_date) -> Optional[int]:
    if birth_date is None:
        return None
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

@router.get("/person/{id_card}")
async def get_person(id_card: str, db: Session = Depends(get_db)):
    # 基本信息从 Population 获取
    person = db.query(Population).filter(Population.id_card == id_card).first()

    # 如果人口表中没有，尝试从车辆或驾证获取姓名
    name = person.name if person else None
    if name is None:
        v = db.query(Vehicle).filter(Vehicle.id_card == id_card).first()
        if v:
            name = v.name
    if name is None:
        d = db.query(DriverLicense).filter(DriverLicense.id_card == id_card).first()
        if d:
            name = d.name

    # 车辆信息
    vehicles = db.query(Vehicle).filter(Vehicle.id_card == id_card).all()

    # 驾证信息
    driver_license = db.query(DriverLicense).filter(DriverLicense.id_card == id_card).first()

    # 手机号聚合
    phones = set()
    if person and person.phone: phones.add(person.phone)
    if person and person.guardian_1_phone: phones.add(person.guardian_1_phone)
    if person and person.guardian_2_phone: phones.add(person.guardian_2_phone)
    for v in vehicles:
        if v.phone_1: phones.add(v.phone_1)
        if v.phone_2: phones.add(v.phone_2)
    if driver_license:
        if driver_license.phone: phones.add(driver_license.phone)
        if driver_license.contact_phone: phones.add(driver_license.contact_phone)

    # 地址聚合
    addresses = set()
    if person and person.address: addresses.add(person.address)
    for v in vehicles:
        if v.address: addresses.add(v.address)
        if v.temp_address: addresses.add(v.temp_address)
    if driver_license:
        if driver_license.address: addresses.add(driver_license.address)
        if driver_license.reg_address: addresses.add(driver_license.reg_address)

    # 家庭成员
    family_members = []

    # 找父母
    if person:
        if person.father_id_card:
            father = db.query(Population).filter(Population.id_card == person.father_id_card).first()
            family_members.append({
                "relation": "父亲",
                "id_card": person.father_id_card,
                "name": person.father_name or (father.name if father else None),
                "exists_in_db": father is not None,
                "gender": "男",
            })
        if person.mother_id_card:
            mother = db.query(Population).filter(Population.id_card == person.mother_id_card).first()
            family_members.append({
                "relation": "母亲",
                "id_card": person.mother_id_card,
                "name": person.mother_name or (mother.name if mother else None),
                "exists_in_db": mother is not None,
                "gender": "女",
            })

    # 找子女
    children = db.query(Population).filter(
        or_(
            Population.father_id_card == id_card,
            Population.mother_id_card == id_card,
        )
    ).all()
    for c in children:
        family_members.append({
            "relation": "子女",
            "id_card": c.id_card,
            "name": c.name,
            "exists_in_db": True,
            "gender": c.gender,
        })

    person_info = None
    if person:
        person_info = {
            "id_card": person.id_card,
            "name": person.name,
            "gender": person.gender,
            "birth_date": str(person.birth_date) if person.birth_date else None,
            "age": calculate_age(person.birth_date),
            "nation": person.nation,
            "education": person.education,
            "marital_status": person.marital_status,
            "employer": person.employer,
            "address": person.address,
            "native_place": person.native_place,
            "household_type": person.household_type,
            "police_station": person.police_station,
        }
    elif vehicles:
        # Vehicle-only owner: build person_info from vehicle data
        first_v = vehicles[0]
        person_info = {
            "id_card": id_card,
            "name": first_v.name,
            "gender": "其他",
            "birth_date": None,
            "age": None,
            "nation": None,
            "education": None,
            "marital_status": None,
            "employer": None,
            "address": first_v.address,
            "native_place": None,
            "household_type": None,
            "police_station": None,
        }
    elif driver_license:
        # Driver-license-only person: build person_info from driver license data
        person_info = {
            "id_card": id_card,
            "name": driver_license.name,
            "gender": driver_license.gender,
            "birth_date": str(driver_license.birth_date) if driver_license.birth_date else None,
            "age": calculate_age(driver_license.birth_date),
            "nation": None,
            "education": None,
            "marital_status": None,
            "employer": None,
            "address": driver_license.address or driver_license.reg_address,
            "native_place": None,
            "household_type": None,
            "police_station": None,
        }

    driver_info = None
    if driver_license:
        driver_info = {
            "name": driver_license.name,
            "id_card": driver_license.id_card,
            "license_type": driver_license.license_type,
            "core_no": driver_license.core_no,
            "first_issue_date": str(driver_license.first_issue_date) if driver_license.first_issue_date else None,
            "d_birth_date": str(driver_license.birth_date) if driver_license.birth_date else None,
            "valid_period": driver_license.valid_period,
            "phone": driver_license.phone,
            "id_name": driver_license.id_name,
            "intern_flag": driver_license.intern_flag,
            "gender": driver_license.gender,
            "school_bus_qual": driver_license.school_bus_qual,
            "admin_region": driver_license.admin_region,
            "valid_start": str(driver_license.valid_start) if driver_license.valid_start else None,
            "status": driver_license.status,
            "points": driver_license.points,
            "first_issue_org": driver_license.first_issue_org,
            "issue_org": driver_license.issue_org,
            "issue_date": str(driver_license.issue_date) if driver_license.issue_date else None,
            "driver_source": driver_license.driver_source,
            "next_clear_date": str(driver_license.next_clear_date) if driver_license.next_clear_date else None,
            "next_verify_date": str(driver_license.next_verify_date) if driver_license.next_verify_date else None,
            "verify_valid_end": str(driver_license.verify_valid_end) if driver_license.verify_valid_end else None,
            "study_notify_date": str(driver_license.study_notify_date) if driver_license.study_notify_date else None,
            "update_time": str(driver_license.update_time) if driver_license.update_time else None,
            "file_no": driver_license.file_no,
            "reg_address": driver_license.reg_address,
            "address": driver_license.address,
            "contact_phone": driver_license.contact_phone,
        }

    vehicle_list = []
    for v in vehicles:
        vehicle_list.append({
            "id": v.id,
            "plate_number": v.plate_number,
            "brand": v.brand,
            "model": v.model,
            "color": v.color,
            "status": v.status,
            "plate_type": v.plate_type,
            "vin": v.vin,
            "engine_no": v.engine_no,
            "operation_type": v.operation_type,
            "vehicle_usage": v.vehicle_usage,
            "energy_type": v.energy_type,
            "vehicle_type": v.vehicle_type,
            "displacement": v.displacement,
            "vehicle_source": v.vehicle_source,
            "address": v.address,
            "reg_date": str(v.reg_date) if v.reg_date else None,
            "insurance_expire_date": str(v.insurance_expire_date) if v.insurance_expire_date else None,
            "phone2": v.phone_2,
        })

    return {
        "person_info": person_info,
        "driver_info": driver_info,
        "vehicles": vehicle_list,
        "phones": sorted(phones),
        "addresses": sorted(addresses),
        "family_members": family_members,
    }
