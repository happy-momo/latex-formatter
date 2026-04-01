"""Word 文档处理模块。

使用 python-docx 修改 Word 文档样式。
"""

import os
import shutil
import tempfile
from typing import Optional

from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from app.models.style_config import StyleConfig


class WordProcessorError(Exception):
    """Word 处理异常。"""

    pass


class WordProcessor:
    """Word 文档处理器。"""

    # Word 样式名称映射
    STYLE_NAME_MAP = {
        "section": "Heading 1",
        "subsection": "Heading 2",
        "subsubsection": "Heading 3",
    }

    def __init__(self):
        self._doc: Optional[Document] = None
        self._output_path: Optional[str] = None

    def process(self, docx_path: str, style_config: StyleConfig) -> str:
        """处理 Word 文档，应用样式配置。

        Args:
            docx_path: .docx 文件路径
            style_config: 样式配置对象

        Returns:
            str: 修改后的 .docx 文件路径

        Raises:
            WordProcessorError: 处理失败时抛出
        """
        try:
            self._doc = Document(docx_path)
        except Exception as e:
            raise WordProcessorError(f"无法打开 Word 文档：{str(e)}")

        try:
            # 应用页面设置
            self._apply_page_settings(style_config.page_settings)

            # 应用章节样式
            self._apply_section_styles(style_config.section_styles)

            # 保存修改后的文档
            self._output_path = self._save_document(docx_path)

            return self._output_path

        except Exception as e:
            raise WordProcessorError(f"处理 Word 文档失败：{str(e)}")

    def _apply_page_settings(self, page_settings) -> None:
        """应用页面设置。"""
        for section in self._doc.sections:
            # 设置页边距（转换为厘米）
            section.left_margin = Cm(page_settings.left_margin)
            section.right_margin = Cm(page_settings.right_margin)
            section.top_margin = Cm(page_settings.top_margin)
            section.bottom_margin = Cm(page_settings.bottom_margin)

            # 设置纸张大小
            section.page_width = Cm(page_settings.paper_width)
            section.page_height = Cm(page_settings.paper_height)

    def _apply_section_styles(self, section_styles) -> None:
        """应用章节样式。"""
        # 修改 Heading 1 样式（对应 \section）
        self._modify_heading_style(
            section_styles.section,
            self.STYLE_NAME_MAP["section"],
        )

        # 修改 Heading 2 样式（对应 \subsection）
        self._modify_heading_style(
            section_styles.subsection,
            self.STYLE_NAME_MAP["subsection"],
        )

        # 修改 Heading 3 样式（对应 \subsubsection）
        self._modify_heading_style(
            section_styles.subsubsection,
            self.STYLE_NAME_MAP["subsubsection"],
        )

    def _modify_heading_style(self, style_config, style_name: str) -> None:
        """修改特定标题样式。"""
        try:
            if style_name in self._doc.styles:
                style = self._doc.styles[style_name]
                font = style.font
                font.size = Pt(style_config.font_size)
                font.bold = style_config.bold if style_config.bold else None
                font.italic = style_config.italic if style_config.italic else None
                font.underline = style_config.underline if style_config.underline else None
        except KeyError:
            # 样式不存在，跳过
            pass

    def _save_document(self, original_path: str) -> str:
        """保存修改后的文档。

        在临时目录中保存，避免覆盖原文件。

        Args:
            original_path: 原文件路径

        Returns:
            str: 新文件路径
        """
        # 生成临时文件路径
        dir_name = os.path.dirname(original_path)
        base_name = os.path.basename(original_path)
        name, ext = os.path.splitext(base_name)

        # 在相同目录下创建临时文件
        output_path = os.path.join(dir_name, f"{name}_styled{ext}")

        self._doc.save(output_path)
        return output_path


def process_word(docx_path: str, style_config: StyleConfig) -> str:
    """便捷函数：处理 Word 文档。

    Args:
        docx_path: .docx 文件路径
        style_config: 样式配置对象

    Returns:
        str: 修改后的 .docx 文件路径
    """
    processor = WordProcessor()
    return processor.process(docx_path, style_config)


def convert_document(tex_path: str, docx_path: str, output_dir: Optional[str] = None) -> str:
    """完整转换流程：解析 LaTeX 并应用样式到 Word。

    Args:
        tex_path: LaTeX 模板文件路径
        docx_path: Word 文档路径
        output_dir: 输出目录（可选，默认为 docx_path 所在目录）

    Returns:
        str: 转换后的文件路径
    """
    from app.parsers.latex_parser import parse_latex

    # 解析 LaTeX 样式
    style_config = parse_latex(tex_path)

    # 处理 Word 文档
    processor = WordProcessor()
    output_path = processor.process(docx_path, style_config)

    # 如果需要移动到指定输出目录
    if output_dir and output_dir != os.path.dirname(output_path):
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.basename(output_path)
        new_path = os.path.join(output_dir, filename)
        shutil.move(output_path, new_path)
        output_path = new_path

    return output_path
