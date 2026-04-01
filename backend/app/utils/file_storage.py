"""文件存储工具模块。

提供临时文件存储、唯一文件名生成、自动清理功能。
"""

import os
import uuid
import shutil
import tempfile
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path


class FileStorage:
    """临时文件存储管理器。"""

    # 默认清理时间（1 小时）
    DEFAULT_CLEANUP_HOURS = 1

    def __init__(self, base_dir: Optional[str] = None):
        """初始化文件存储。

        Args:
            base_dir: 基础目录，默认使用系统临时目录
        """
        if base_dir:
            self.base_dir = Path(base_dir)
            self.base_dir.mkdir(parents=True, exist_ok=True)
        else:
            self.base_dir = Path(tempfile.gettempdir()) / "latex_word_tool"
            self.base_dir.mkdir(parents=True, exist_ok=True)

    def generate_unique_filename(self, original_filename: str) -> str:
        """生成唯一文件名。

        Args:
            original_filename: 原始文件名

        Returns:
            str: 唯一文件名
        """
        name, ext = os.path.splitext(original_filename)
        unique_id = uuid.uuid4().hex[:8]
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"{name}_{timestamp}_{unique_id}{ext}"

    def save_file(self, file_content: bytes, original_filename: str) -> str:
        """保存上传的文件。

        Args:
            file_content: 文件内容
            original_filename: 原始文件名

        Returns:
            str: 保存后的文件路径
        """
        unique_name = self.generate_unique_filename(original_filename)
        file_path = self.base_dir / unique_name

        with open(file_path, "wb") as f:
            f.write(file_content)

        return str(file_path)

    def get_file_path(self, filename: str) -> str:
        """获取文件完整路径。

        Args:
            filename: 文件名

        Returns:
            str: 完整文件路径
        """
        return str(self.base_dir / filename)

    def file_exists(self, filename: str) -> bool:
        """检查文件是否存在。

        Args:
            filename: 文件名

        Returns:
            bool: 是否存在
        """
        return (self.base_dir / filename).exists()

    def delete_file(self, filename: str) -> bool:
        """删除文件。

        Args:
            filename: 文件名

        Returns:
            bool: 是否删除成功
        """
        file_path = self.base_dir / filename
        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def cleanup_old_files(self, hours: Optional[int] = None) -> int:
        """清理旧文件。

        Args:
            hours: 清理超过多少小时的文件，默认 1 小时

        Returns:
            int: 清理的文件数量
        """
        if hours is None:
            hours = self.DEFAULT_CLEANUP_HOURS

        cutoff_time = datetime.now() - timedelta(hours=hours)
        cleaned_count = 0

        for file_path in self.base_dir.iterdir():
            if file_path.is_file():
                try:
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if mtime < cutoff_time:
                        file_path.unlink()
                        cleaned_count += 1
                except (OSError, IOError):
                    # 文件可能被锁定或删除中，跳过
                    pass

        return cleaned_count

    def cleanup_all(self) -> int:
        """清理所有文件。

        Returns:
            int: 清理的文件数量
        """
        cleaned_count = 0
        for file_path in self.base_dir.iterdir():
            if file_path.is_file():
                try:
                    file_path.unlink()
                    cleaned_count += 1
                except (OSError, IOError):
                    pass
        return cleaned_count


# 全局存储实例
_storage: Optional[FileStorage] = None


def get_storage(base_dir: Optional[str] = None) -> FileStorage:
    """获取全局存储实例。

    Args:
        base_dir: 基础目录（可选）

    Returns:
        FileStorage: 存储实例
    """
    global _storage
    if _storage is None:
        _storage = FileStorage(base_dir)
    return _storage


def save_uploaded_file(content: bytes, filename: str) -> str:
    """便捷函数：保存上传文件。

    Args:
        content: 文件内容
        filename: 文件名

    Returns:
        str: 保存后的文件路径
    """
    return get_storage().save_file(content, filename)


def get_stored_file_path(filename: str) -> str:
    """便捷函数：获取文件路径。

    Args:
        filename: 文件名

    Returns:
        str: 文件路径
    """
    return get_storage().get_file_path(filename)
