"""导出路由"""
import io
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List
from database import get_db
from models import Vehicle, Population, DriverLicense

router = APIRouter()

class BatchExportRequest(BaseModel):
    id_cards: List[str]
    fields: List[str]

# 字段映射（用于批量导出）
BATCH_FIELD_MAP = {
    "name": ("姓名", Population.name),
    "id_card": ("身份证号", Population.id_card),
    "gender": ("性别", Population.gender),
    "birth_date": ("出生日期", Population.birth_date),
    "nation": ("民族", Population.nation),
    "education": ("学历", Population.education),
    "phone": ("联系电话", Population.phone),
    "address": ("地址", Population.address),
    "employer": ("从业单位", Population.employer),
    "license_type": ("准驾车型", DriverLicense.license_type),
    "license_status": ("驾驶证状态", DriverLicense.status),
    "vehicle_count": ("车辆数", None),  # 特殊计算字段
    "plate_number": ("车牌号", Vehicle.plate_number),
    "vehicle_brand": ("车辆品牌", Vehicle.brand),
}

FIELD_MAP = {
    "vehicle": {
        "姓名": Vehicle.name,
        "身份证号": Vehicle.id_card,
        "电话1": Vehicle.phone_1,
        "电话2": Vehicle.phone_2,
        "车辆号牌": Vehicle.plate_number,
        "号牌种类": Vehicle.plate_type,
        "车辆识别代号": Vehicle.vin,
        "发动机号": Vehicle.engine_no,
        "保险到期日期": Vehicle.insurance_expire_date,
        "初次登记日期": Vehicle.reg_date,
        "发行驶证日期": Vehicle.issue_date,
        "营运类型": Vehicle.operation_type,
        "车辆用途": Vehicle.vehicle_usage,
        "油电类型": Vehicle.energy_type,
        "机动车状态": Vehicle.status,
        "车辆类型": Vehicle.vehicle_type,
        "排量": Vehicle.displacement,
        "车辆来源": Vehicle.vehicle_source,
        "车辆型号": Vehicle.model,
        "中文品牌": Vehicle.brand,
        "住所详细地址": Vehicle.address,
        "暂住详细地址": Vehicle.temp_address,
        "环保达标情况": Vehicle.eco_standard,
        "轮胎规格": Vehicle.tire_specs,
        "车身颜色": Vehicle.color,
        "待定1": Vehicle.tbd_1,
        "待定2": Vehicle.tbd_2,
        "待定3": Vehicle.tbd_3,
        "待定4": Vehicle.tbd_4,
        "待定5": Vehicle.tbd_5,
        "待定6": Vehicle.tbd_6,
        "待定7": Vehicle.tbd_7,
        "待定8": Vehicle.tbd_8,
        "待定9": Vehicle.tbd_9,
    },
    "population": {
        "公民身份号码": Population.id_card,
        "姓名": Population.name,
        "性别名称": Population.gender,
        "出生日期": Population.birth_date,
        "婚姻状况名称": Population.marital_status,
        "民族名称": Population.nation,
        "文化程度名称": Population.education,
        "宗教信仰名称": Population.religion,
        "兵役状况名称": Population.military_status,
        "从业状况_单位名称": Population.employer,
        "从业状况_职业类别名称": Population.job_category,
        "出生地_国家（地区）名称": Population.birth_country,
        "出生地_省市县（区）名称": Population.birth_province,
        "持有居民身份证情况_有效期起始日期": Population.id_valid_start,
        "持有居民身份证情况_有效期截止日期": Population.id_valid_end,
        "户籍地址_区划内详细地址": Population.address,
        "籍贯_省市县（区）名称": Population.native_place,
        "联系电话": Population.phone,
        "户类型名称": Population.household_type,
        "所属派出所名称": Population.police_station,
        "父亲_公民身份号码": Population.father_id_card,
        "父亲_姓名": Population.father_name,
        "母亲_公民身份号码": Population.mother_id_card,
        "母亲_姓名": Population.mother_name,
        "监护人一_联系电话": Population.guardian_1_phone,
        "监护人二_联系电话": Population.guardian_2_phone,
    },
    "driver_license": {
        "姓名": DriverLicense.name,
        "身份证明号码": DriverLicense.id_card,
        "准驾车型名称": DriverLicense.license_type,
        "证芯编号": DriverLicense.core_no,
        "初次领证日期": DriverLicense.first_issue_date,
        "出生日期": DriverLicense.birth_date,
        "驾证期限": DriverLicense.valid_period,
        "手机号码": DriverLicense.phone,
        "身份证明名称中文": DriverLicense.id_name,
        "实习期考试标记名称": DriverLicense.intern_flag,
        "性别名称": DriverLicense.gender,
        "校车驾驶资格名称": DriverLicense.school_bus_qual,
        "行政区划名称": DriverLicense.admin_region,
        "有效期始": DriverLicense.valid_start,
        "驾驶证状态名称": DriverLicense.status,
        "累积记分": DriverLicense.points,
        "初次发证机关名称": DriverLicense.first_issue_org,
        "发证机关名称": DriverLicense.issue_org,
        "发证日期": DriverLicense.issue_date,
        "驾驶人来源名称": DriverLicense.driver_source,
        "下一清分日期": DriverLicense.next_clear_date,
        "下一审验日期": DriverLicense.next_verify_date,
        "审验有效期止": DriverLicense.verify_valid_end,
        "学习通知日期": DriverLicense.study_notify_date,
        "更新时间": DriverLicense.update_time,
        "登记住所详细地址": DriverLicense.reg_address,
        "档案编号": DriverLicense.file_no,
        "联系电话": DriverLicense.contact_phone,
        "联系住所详细地址": DriverLicense.address,
    },
    # Union export: population + first driver license + vehicle count + family
    "union": None,  # special case
}

@router.get("/export/{export_type}")
async def export_data(
    export_type: str,
    db: Session = Depends(get_db),
):
    if export_type not in FIELD_MAP:
        raise HTTPException(status_code=400, detail="不支持的导出类型")

    if export_type == "union":
        return _export_union(db)

    model_cls = {"vehicle": Vehicle, "population": Population, "driver_license": DriverLicense}[export_type]
    fields = FIELD_MAP[export_type]
    rows = db.query(model_cls).all()

    import pandas as pd
    data = []
    for row in rows:
        item = {}
        for label, col in fields.items():
            val = getattr(row, col.key, None)
            if val is not None:
                item[label] = str(val)
            else:
                item[label] = ""
        data.append(item)

    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=export_{export_type}.xlsx"},
    )


def _export_union(db: Session):
    """导出人口关联驾证/车辆/家属的完整宽表"""
    import pandas as pd

    pops = db.query(Population).all()
    id_cards = [p.id_card for p in pops if p.id_card]

    # Batch driver licenses (first per person)
    dl_rows = db.query(DriverLicense).filter(DriverLicense.id_card.in_(id_cards)).all() if id_cards else []
    dl_map = {}
    for dl in dl_rows:
        if dl.id_card not in dl_map:
            dl_map[dl.id_card] = dl

    # Batch vehicles (all per person)
    veh_rows = db.query(Vehicle).filter(Vehicle.id_card.in_(id_cards)).all() if id_cards else []
    veh_map = defaultdict(list)
    for v in veh_rows:
        veh_map[v.id_card].append(v)

    # Batch children
    child_rows = db.query(Population).filter(
        Population.father_id_card.in_(id_cards) | Population.mother_id_card.in_(id_cards)
    ).all() if id_cards else []
    children_map = defaultdict(list)
    for child in child_rows:
        if child.father_id_card and child.father_id_card in id_cards:
            children_map[child.father_id_card].append(f"{child.name}")
        if child.mother_id_card and child.mother_id_card in id_cards:
            children_map[child.mother_id_card].append(f"{child.name}")

    # Resolve parent names from population table
    pop_map = {p.id_card: p.name for p in pops}

    headers = [
        # 人口基础
        "姓名", "身份证号", "性别", "出生日期", "年龄", "民族", "学历", "婚姻状况",
        "联系电话", "户籍地址", "籍贯", "从业单位", "户类型", "所属派出所",
        # 父母
        "父亲姓名", "父亲身份证号",
        "母亲姓名", "母亲身份证号",
        # 子女
        "子女姓名",
        # 驾证
        "准驾车型", "初次领证日期", "驾证状态", "累积记分", "驾证期限",
        "发证机关", "驾驶人来源", "下一清分日期", "下一审验日期",
        # 车辆
        "名下车辆数", "车辆号牌", "车辆品牌", "车辆型号", "车牌号列表",
        # 其他联系方式
        "手机号2", "监护人一电话", "监护人二电话",
    ]

    data = []
    for p in pops:
        dl = dl_map.get(p.id_card)
        vehicles = veh_map.get(p.id_card, [])
        children = children_map.get(p.id_card, [])

        # Calculate age
        age = ""
        if p.birth_date:
            from datetime import date
            today = date.today()
            age = today.year - p.birth_date.year - (
                (today.month, today.day) < (p.birth_date.month, p.birth_date.day)
            )

        row = {
            "姓名": p.name or "",
            "身份证号": p.id_card or "",
            "性别": p.gender or "",
            "出生日期": str(p.birth_date) if p.birth_date else "",
            "年龄": age,
            "民族": p.nation or "",
            "学历": p.education or "",
            "婚姻状况": p.marital_status or "",
            "联系电话": p.phone or "",
            "户籍地址": p.address or "",
            "籍贯": p.native_place or "",
            "从业单位": p.employer or "",
            "户类型": p.household_type or "",
            "所属派出所": p.police_station or "",
            "父亲姓名": p.father_name or "",
            "父亲身份证号": p.father_id_card or "",
            "母亲姓名": p.mother_name or "",
            "母亲身份证号": p.mother_id_card or "",
            "子女姓名": "、".join(set(children)) if children else "",
            "准驾车型": dl.license_type if dl else "",
            "初次领证日期": str(dl.first_issue_date) if dl and dl.first_issue_date else "",
            "驾证状态": dl.status if dl else "",
            "累积记分": dl.points if dl else "",
            "驾证期限": dl.valid_period if dl else "",
            "发证机关": dl.issue_org if dl else "",
            "驾驶人来源": dl.driver_source if dl else "",
            "下一清分日期": str(dl.next_clear_date) if dl and dl.next_clear_date else "",
            "下一审验日期": str(dl.next_verify_date) if dl and dl.next_verify_date else "",
            "名下车辆数": len(vehicles),
            "车辆号牌": vehicles[0].plate_number if vehicles else "",
            "车辆品牌": vehicles[0].brand if vehicles else "",
            "车辆型号": vehicles[0].model if vehicles else "",
            "车牌号列表": "、".join(v.plate_number for v in vehicles if v.plate_number),
            "手机号2": "",
            "监护人一电话": p.guardian_1_phone or "",
            "监护人二电话": p.guardian_2_phone or "",
        }
        data.append(row)

    df = pd.DataFrame(data, columns=headers)
    output = io.BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=export_union.xlsx"},
    )


@router.post("/export/batch")
async def export_batch(
    request: BatchExportRequest,
    db: Session = Depends(get_db),
):
    """批量导出选中的人员数据"""
    import pandas as pd
    from datetime import date

    if not request.id_cards:
        raise HTTPException(status_code=400, detail="未选择导出数据")

    # 查询人口基础信息
    pops = db.query(Population).filter(Population.id_card.in_(request.id_cards)).all()
    pop_map = {p.id_card: p for p in pops}

    # 查询驾证信息
    dl_rows = db.query(DriverLicense).filter(DriverLicense.id_card.in_(request.id_cards)).all()
    dl_map = {dl.id_card: dl for dl in dl_rows}

    # 查询车辆信息
    veh_rows = db.query(Vehicle).filter(Vehicle.id_card.in_(request.id_cards)).all()
    veh_map = defaultdict(list)
    for v in veh_rows:
        veh_map[v.id_card].append(v)

    # 构建字段映射
    field_map = {}
    for field_key in request.fields:
        if field_key in BATCH_FIELD_MAP:
            label, _ = BATCH_FIELD_MAP[field_key]
            field_map[field_key] = label

    # 生成数据
    data = []
    for id_card in request.id_cards:
        p = pop_map.get(id_card)
        dl = dl_map.get(id_card)
        vehicles = veh_map.get(id_card, [])

        if not p:
            continue

        # 计算年龄
        age = ""
        if p.birth_date:
            today = date.today()
            age = today.year - p.birth_date.year - (
                (today.month, today.day) < (p.birth_date.month, p.birth_date.day)
            )

        row = {}
        for field_key in request.fields:
            label = field_map.get(field_key, field_key)
            val = ""

            if field_key == "name":
                val = p.name or ""
            elif field_key == "id_card":
                val = p.id_card or ""
            elif field_key == "gender":
                val = p.gender or ""
            elif field_key == "birth_date":
                val = str(p.birth_date) if p.birth_date else ""
            elif field_key == "nation":
                val = p.nation or ""
            elif field_key == "education":
                val = p.education or ""
            elif field_key == "phone":
                val = p.phone or ""
            elif field_key == "address":
                val = p.address or ""
            elif field_key == "employer":
                val = p.employer or ""
            elif field_key == "license_type":
                val = dl.license_type if dl else ""
            elif field_key == "license_status":
                val = dl.status if dl else ""
            elif field_key == "vehicle_count":
                val = len(vehicles)
            elif field_key == "plate_number":
                val = vehicles[0].plate_number if vehicles else ""
            elif field_key == "vehicle_brand":
                val = vehicles[0].brand if vehicles else ""

            row[label] = val
        data.append(row)

    headers = [field_map.get(k, k) for k in request.fields]
    df = pd.DataFrame(data, columns=headers)
    output = io.BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue()),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=batch_export.xlsx"},
    )
