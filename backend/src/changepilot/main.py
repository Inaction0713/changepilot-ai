# main.py 是当前后端应用的入口。
from fastapi import FastAPI

# 创建后端应用。
app = FastAPI(
    title="ChangePilot AI API",
    version="0.1.0",
)


# 把网址映射到 Python 函数。
@app.get("/api/v1/health", tags=["health"])
# Python 字典会被 FastAPI 自动转换成 JSON。
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
