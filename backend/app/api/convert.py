"""转换相关 API 路由。"""

import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.models.style_config import StyleConfig
from app.parsers.latex_parser import parse_latex, LaTeXParserError
from app.processors.word_processor import process_word, WordProcessorError
from app.utils.file_storage import get_storage, save_uploaded_file

router = APIRouter(prefix="/api", tags=["conversion"])


@router.post("/convert")
async def convert_document(
    tex_file: UploadFile = File(..., description="LaTeX 模板文件"),
    docx_file: UploadFile = File(..., description="Word 文档文件"),
):
    """转换接口：将 LaTeX 样式应用到 Word 文档。

    Args:
        tex_file: 上传的 LaTeX 文件
        docx_file: 上传的 Word 文件

    Returns:
        dict: 包含下载 URL 的响应

    Raises:
        HTTPException: 各种错误情况
    """
    # 验证文件扩展名
    if not tex_file.filename.lower().endswith(".tex"):
        raise HTTPException(
            status_code=400,
            detail="请上传 .tex 格式的 LaTeX 文件（文件名应以.tex 结尾）"
        )

    if not docx_file.filename.lower().endswith(".docx"):
        raise HTTPException(
            status_code=400,
            detail="请上传 .docx 格式的 Word 文件（文件名应以.docx 结尾）"
        )

    storage = get_storage()

    try:
        # 保存上传的文件
        tex_content = await tex_file.read()
        docx_content = await docx_file.read()

        tex_path = save_uploaded_file(tex_content, tex_file.filename)
        docx_path = save_uploaded_file(docx_content, docx_file.filename)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"文件保存失败：{str(e)}"
        )

    try:
        # 解析 LaTeX 样式
        style_config = parse_latex(tex_path)

    except ValueError as e:
        # 不支持的文档类
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except LaTeXParserError as e:
        raise HTTPException(
            status_code=400,
            detail=f"LaTeX 解析失败：{str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"意外错误：{str(e)}"
        )

    try:
        # 处理 Word 文档
        output_path = process_word(docx_path, style_config)
        output_filename = os.path.basename(output_path)

    except WordProcessorError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Word 处理失败：{str(e)}。请确保上传的是有效的 Word 文档（.docx 格式），而不是仅将扩展名改为.docx 的文件。"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"意外错误：{str(e)}"
        )

    # 返回下载链接
    # 注意：实际生产中应该返回完整的 URL
    return {
        "success": True,
        "download_url": f"/api/download/{output_filename}",
        "filename": output_filename,
    }


@router.get("/download/{filename}")
async def download_file(filename: str):
    """下载转换后的文件。

    Args:
        filename: 文件名

    Returns:
        FileResponse: 文件响应

    Raises:
        HTTPException: 文件不存在时
    """
    storage = get_storage()
    file_path = storage.get_file_path(filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="文件不存在或已过期删除"
        )

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@router.post("/cleanup")
async def cleanup_files(hours: int = 1):
    """手动触发清理旧文件。

    Args:
        hours: 清理超过多少小时的文件

    Returns:
        dict: 清理结果
    """
    storage = get_storage()
    cleaned_count = storage.cleanup_old_files(hours)

    return {
        "success": True,
        "cleaned_files": cleaned_count,
    }
