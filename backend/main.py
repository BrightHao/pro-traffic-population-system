"""FastAPI 主应用"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import init_db

app = FastAPI(title="车辆人口驾驶证关联分析系统")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
os.makedirs("./data", exist_ok=True)
os.makedirs("./uploads", exist_ok=True)
init_db()

from routes import data_import, person, search, export, logs

app.include_router(data_import.router, prefix="/api", tags=["导入"])
app.include_router(person.router, prefix="/api", tags=["人员"])
app.include_router(search.router, prefix="/api", tags=["搜索"])
app.include_router(export.router, prefix="/api", tags=["导出"])
app.include_router(logs.router, prefix="/api", tags=["日志"])

static_path = os.path.join(os.path.dirname(__file__), "frontend_dist")
if os.path.exists(static_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(static_path, "assets")))

@app.get("/")
async def root():
    p = os.path.join(static_path, "index.html")
    return FileResponse(p) if os.path.exists(p) else {"message": "API 正常", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
