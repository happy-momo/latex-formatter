"""FastAPI 应用主入口。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.convert import router as convert_router
from app.utils.file_storage import get_storage


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理。"""
    # 启动时
    print("LaTeX-Word 样式转换工具启动中...")
    yield
    # 关闭时
    print("清理临时文件...")
    storage = get_storage()
    storage.cleanup_all()


app = FastAPI(
    title="LaTeX-Word 样式转换工具",
    description="自动将 LaTeX 模板样式应用到 Word 文档",
    version="0.1.0",
    lifespan=lifespan,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(convert_router)


@app.get("/")
async def root():
    """根路由。"""
    return {
        "name": "LaTeX-Word 样式转换工具",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """健康检查。"""
    return {"status": "healthy"}
