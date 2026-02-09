"""文件上传路由。"""

from fastapi import Depends, File, HTTPException, UploadFile, Form
from sqlalchemy.ext.asyncio import AsyncSession

from pycore.api import APIRouter, success_response
from src.db.session import get_db
from src.db.models import User
from src.api.deps import get_current_user
from src.repositories.file import FileRepository
from src.services.file import FileService

router = APIRouter(prefix="/api", tags=["文件上传"])

# 全局服务实例（在 main.py 中注入）
_file_service: FileService = None


def set_file_service(service: FileService):
    global _file_service
    _file_service = service


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    conversation_id: int = Form(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传 Excel/CSV 文件。"""
    if _file_service is None:
        raise HTTPException(status_code=500, detail="文件服务未初始化")

    # 读取文件内容
    content = await file.read()
    file_size = len(content)

    # 校验文件
    is_valid, error_msg = _file_service.validate_file(file.filename, file_size)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    # 保存到磁盘
    stored_path, file_type = await _file_service.save_file(file.filename, content)

    # 解析文件数据
    try:
        data_summary = _file_service.parse_file(stored_path, file_type)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 保存文件记录
    file_repo = FileRepository(db)
    file_record = await file_repo.create(
        conversation_id=conversation_id,
        original_name=file.filename,
        stored_path=stored_path,
        file_size=file_size,
        file_type=file_type,
        data_summary=data_summary,
    )

    return success_response(
        data={
            "file_id": file_record.id,
            "original_name": file_record.original_name,
            "file_size": file_record.file_size,
            "file_type": file_record.file_type,
            "data_summary": data_summary,
        },
        message="文件上传成功",
    )
