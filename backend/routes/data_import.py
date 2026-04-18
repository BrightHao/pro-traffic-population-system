"""数据导入路由"""
import os
import math
import numpy as np
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Vehicle, Population, DriverLicense, ImportLog

router = APIRouter()

class ParseError(Exception):
    """Excel cell parse error with row/column context."""
    def __init__(self, row_num: int, col_name: str, cell_value: str, message: str):
        self.row_num = row_num
        self.col_name = col_name
        self.cell_value = cell_value
        self.message = message

def _is_na(val):
    """Check if a value is None, NaN, or NaT (covers Python, numpy, and pandas types)."""
    if val is None:
        return True
    if isinstance(val, float) and math.isnan(val):
        return True
    if isinstance(val, np.floating) and np.isnan(val):
        return True
    # pandas NaT (pd.NaT) - use pd.isna which handles all pandas NA types
    if pd.isna(val):
        return True
    return False

def parse_date(val, row_num=None, col_name=None):
    if _is_na(val):
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, (int, float)):
        from datetime import timedelta
        try:
            result = datetime(1899, 12, 30) + timedelta(days=int(val))
            if result.year > 9999 or result.year < 1900:
                raise OverflowError("date value out of range")
            return result.date()
        except OverflowError:
            raise ParseError(row_num or 0, col_name or "", str(val), "日期值超出有效范围")
    s = str(val).strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ParseError(row_num or 0, col_name or "", s, "无法解析为有效日期")

def parse_datetime(val, row_num=None, col_name=None):
    if _is_na(val):
        return None
    if isinstance(val, datetime):
        return val
    d = parse_date(val, row_num, col_name)
    if d:
        return datetime(d.year, d.month, d.day)
    return None

def safe_str(val):
    if _is_na(val):
        return None
    if isinstance(val, np.integer):
        return str(val)
    s = str(val).strip()
    return s if s else None

def safe_int(val):
    if _is_na(val):
        return None
    if isinstance(val, np.integer):
        return int(val)
    try:
        return int(float(str(val).strip()))
    except (ValueError, TypeError):
        return None

@router.delete("/clear-data")
async def clear_data(db: Session = Depends(get_db)):
    """清空所有数据，需要前端二次确认"""
    db.query(DriverLicense).delete()
    db.query(Vehicle).delete()
    db.query(Population).delete()
    db.query(ImportLog).delete()
    db.commit()
    return {"message": "数据已清空"}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    import_type: str = Form(...),
    db: Session = Depends(get_db),
):
    filename = file.filename
    tmp_path = f"./uploads/{filename}"
    with open(tmp_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        import pandas as pd
        df = pd.read_excel(tmp_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Excel 解析失败: {e}")

    count = 0

    if import_type == "vehicle":
        try:
            records = []
            for idx, row in df.iterrows():
                row_num = idx + 2
                records.append(Vehicle(
                    name=safe_str(row.get("姓名")),
                    id_card=safe_str(row.get("身份证号")),
                    phone_1=safe_str(row.get("手机号1")),
                    phone_2=safe_str(row.get("手机号2")),
                    plate_number=safe_str(row.get("车辆号牌")),
                    plate_type=safe_str(row.get("号牌种类")),
                    vin=safe_str(row.get("车辆识别代号")),
                    engine_no=safe_str(row.get("发动机号")),
                    insurance_expire_date=parse_date(row.get("保险到期日期"), row_num, "保险到期日期"),
                    reg_date=parse_date(row.get("初次登记日期"), row_num, "初次登记日期"),
                    issue_date=parse_date(row.get("发行驶证日期"), row_num, "发行驶证日期"),
                    operation_type=safe_str(row.get("营运类型")),
                    vehicle_usage=safe_str(row.get("车辆用途")),
                    energy_type=safe_str(row.get("油电类型")),
                    status=safe_str(row.get("机动车状态")),
                    vehicle_type=safe_str(row.get("车辆类型")),
                    displacement=safe_str(row.get("排量")),
                    vehicle_source=safe_str(row.get("车辆来源")),
                    model=safe_str(row.get("车辆型号")),
                    brand=safe_str(row.get("中文品牌")),
                    address=safe_str(row.get("住所详细地址")),
                    temp_address=safe_str(row.get("暂住详细地址")),
                    eco_standard=safe_str(row.get("环保达标情况")),
                    tire_specs=safe_str(row.get("轮胎规格")),
                    color=safe_str(row.get("车身颜色")),
                    tbd_1=safe_str(row.get("待定1")),
                    tbd_2=safe_str(row.get("待定2")),
                    tbd_3=safe_str(row.get("待定3")),
                    tbd_4=safe_str(row.get("待定4")),
                    tbd_5=safe_str(row.get("待定5")),
                    tbd_6=safe_str(row.get("待定6")),
                    tbd_7=safe_str(row.get("待定7")),
                    tbd_8=safe_str(row.get("待定8")),
                    tbd_9=safe_str(row.get("待定9")),
                ))
            if records:
                db.bulk_save_objects(records)
                count = len(records)
        except ParseError as e:
            raise HTTPException(
                status_code=400,
                detail=f"第 {e.row_num} 行，列「{e.col_name}」解析失败：{e.message}，原始值：{e.cell_value}"
            )

    elif import_type == "population":
        try:
            records = []
            for idx, row in df.iterrows():
                row_num = idx + 2
                records.append(Population(
                    id_card=safe_str(row.get("公民身份号码")),
                    name=safe_str(row.get("姓名")),
                    gender=safe_str(row.get("性别名称")),
                    birth_date=parse_date(row.get("出生日期"), row_num, "出生日期"),
                    marital_status=safe_str(row.get("婚姻状况名称")),
                    nation=safe_str(row.get("民族名称")),
                    education=safe_str(row.get("文化程度名称")),
                    religion=safe_str(row.get("宗教信仰名称")),
                    military_status=safe_str(row.get("兵役状况名称")),
                    employer=safe_str(row.get("从业状况_单位名称")),
                    job_category=safe_str(row.get("从业状况_职业类别名称")),
                    birth_country=safe_str(row.get("出生地_国家（地区）名称")),
                    birth_province=safe_str(row.get("出生地_省市县（区）名称")),
                    id_valid_start=parse_date(row.get("持有居民身份证情况_有效期起始日期"), row_num, "持有居民身份证情况_有效期起始日期"),
                    id_valid_end=parse_date(row.get("持有居民身份证情况_有效期截止日期"), row_num, "持有居民身份证情况_有效期截止日期"),
                    address=safe_str(row.get("户籍地址_区划内详细地址")),
                    native_place=safe_str(row.get("籍贯_省市县（区）名称")),
                    phone=safe_str(row.get("联系电话")),
                    household_type=safe_str(row.get("户类型名称")),
                    police_station=safe_str(row.get("所属派出所名称")),
                    father_id_card=safe_str(row.get("父亲_公民身份号码")),
                    father_name=safe_str(row.get("父亲_姓名")),
                    mother_id_card=safe_str(row.get("母亲_公民身份号码")),
                    mother_name=safe_str(row.get("母亲_姓名")),
                    guardian_1_phone=safe_str(row.get("监护人一_联系电话")),
                    guardian_2_phone=safe_str(row.get("监护人二_联系电话")),
                ))
            if records:
                db.bulk_save_objects(records, return_defaults=True)
                count = len(records)
        except ParseError as e:
            raise HTTPException(
                status_code=400,
                detail=f"第 {e.row_num} 行，列「{e.col_name}」解析失败：{e.message}，原始值：{e.cell_value}"
            )

    elif import_type == "driver_license":
        try:
            records = []
            for idx, row in df.iterrows():
                row_num = idx + 2
                records.append(DriverLicense(
                    name=safe_str(row.get("姓名")),
                    id_card=safe_str(row.get("身份证明号码")),
                    license_type=safe_str(row.get("准驾车型名称")),
                    core_no=safe_str(row.get("证芯编号")),
                    first_issue_date=parse_date(row.get("初次领证日期"), row_num, "初次领证日期"),
                    birth_date=parse_date(row.get("出生日期"), row_num, "出生日期"),
                    valid_period=safe_str(row.get("驾证期限")),
                    phone=safe_str(row.get("手机号码")),
                    address=safe_str(row.get("联系住所详细地址")),
                    id_name=safe_str(row.get("身份证明名称中文")),
                    intern_flag=safe_str(row.get("实习期考试标记名称")),
                    gender=safe_str(row.get("性别名称")),
                    school_bus_qual=safe_str(row.get("校车驾驶资格名称")),
                    admin_region=safe_str(row.get("行政区划名称")),
                    valid_start=parse_date(row.get("有效期始"), row_num, "有效期始"),
                    status=safe_str(row.get("驾驶证状态名称")),
                    first_issue_org=safe_str(row.get("初次发证机关名称")),
                    issue_org=safe_str(row.get("发证机关名称")),
                    issue_date=parse_date(row.get("发证日期"), row_num, "发证日期"),
                    points=safe_int(row.get("累积记分")),
                    driver_source=safe_str(row.get("驾驶人来源名称")),
                    next_clear_date=parse_date(row.get("下一清分日期"), row_num, "下一清分日期"),
                    next_verify_date=parse_date(row.get("下一审验日期"), row_num, "下一审验日期"),
                    verify_valid_end=parse_date(row.get("审验有效期止"), row_num, "审验有效期止"),
                    study_notify_date=parse_date(row.get("学习通知日期"), row_num, "学习通知日期"),
                    update_time=parse_datetime(row.get("更新时间"), row_num, "更新时间"),
                    reg_address=safe_str(row.get("登记住所详细地址")),
                    file_no=safe_str(row.get("档案编号")),
                    contact_phone=safe_str(row.get("联系电话")),
                ))
            if records:
                db.bulk_save_objects(records)
                count = len(records)
        except ParseError as e:
            raise HTTPException(
                status_code=400,
                detail=f"第 {e.row_num} 行，列「{e.col_name}」解析失败：{e.message}，原始值：{e.cell_value}"
            )
    else:
        raise HTTPException(status_code=400, detail="不支持的导入类型")

    db.add(ImportLog(
        filename=filename,
        import_type=import_type,
        record_count=count,
    ))
    db.commit()

    os.remove(tmp_path)
    return {"message": "导入成功", "record_count": count, "import_type": import_type}
