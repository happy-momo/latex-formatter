"""Word 处理器单元测试。"""

import os
import tempfile
import pytest

from docx import Document
from docx.shared import Cm, Pt

from app.processors.word_processor import (
    WordProcessor,
    WordProcessorError,
    process_word,
    convert_document,
)
from app.models.style_config import (
    StyleConfig,
    PageSettings,
    SectionStyle,
    SectionStyles,
    TextStyles,
)


class TestWordProcessorNormal:
    """正常场景测试。"""

    def test_process_basic_document(self):
        """测试处理基础 Word 文档。"""
        # 创建测试文档
        doc = Document()
        doc.add_paragraph("Test paragraph")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig()
            result_path = process_word(temp_path, style_config)

            # 验证输出文件存在
            assert os.path.exists(result_path)

            # 验证文件可以打开
            result_doc = Document(result_path)
            assert len(result_doc.paragraphs) == 1
        finally:
            # 清理文件
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_apply_page_settings(self):
        """测试应用页面设置。"""
        doc = Document()
        doc.add_paragraph("Test")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig(
                page_settings=PageSettings(
                    left_margin=3.0,
                    right_margin=2.0,
                    top_margin=2.5,
                    bottom_margin=2.5,
                )
            )
            result_path = process_word(temp_path, style_config)

            # 验证页面设置
            result_doc = Document(result_path)
            section = result_doc.sections[0]

            # 允许小数值误差
            assert abs(section.left_margin.cm - 3.0) < 0.1
            assert abs(section.right_margin.cm - 2.0) < 0.1
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_apply_section_styles(self):
        """测试应用章节样式。"""
        doc = Document()
        doc.add_heading("Title", level=1)
        doc.add_paragraph("Content")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig(
                section_styles=SectionStyles(
                    section=SectionStyle(font_size=14, bold=True, italic=False),
                    subsection=SectionStyle(font_size=12, bold=True),
                )
            )
            result_path = process_word(temp_path, style_config)

            # 验证文件可以打开
            result_doc = Document(result_path)
            assert len(result_doc.paragraphs) >= 1
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_output_file_naming(self):
        """测试输出文件命名规则。"""
        doc = Document()
        doc.add_paragraph("Test")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig()
            result_path = process_word(temp_path, style_config)

            # 验证输出文件名包含 _styled 后缀
            assert "_styled" in result_path
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)


class TestWordProcessorExceptions:
    """异常场景测试。"""

    def test_invalid_docx_file(self):
        """测试无效 DOCX 文件。"""
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            f.write(b"not a valid docx content")
            temp_path = f.name

        try:
            style_config = StyleConfig()
            with pytest.raises(WordProcessorError):
                process_word(temp_path, style_config)
        finally:
            os.unlink(temp_path)

    def test_nonexistent_file(self):
        """测试不存在的文件。"""
        style_config = StyleConfig()
        with pytest.raises(WordProcessorError):
            process_word("/nonexistent/path/file.docx", style_config)

    def test_file_with_wrong_extension(self):
        """测试错误扩展名的文件。"""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="wb") as f:
            f.write(b"text content")
            temp_path = f.name

        try:
            style_config = StyleConfig()
            # 应该抛出异常（不是有效的 docx）
            with pytest.raises(WordProcessorError):
                process_word(temp_path, style_config)
        finally:
            os.unlink(temp_path)


class TestWordProcessorEdgeCases:
    """边界情况测试。"""

    def test_empty_document(self):
        """测试空文档处理。"""
        doc = Document()
        # 不添加任何内容

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig()
            result_path = process_word(temp_path, style_config)

            # 验证输出文件存在
            assert os.path.exists(result_path)
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_document_with_multiple_sections(self):
        """测试多节文档处理。"""
        doc = Document()
        doc.add_section()
        doc.add_paragraph("Section 1")
        doc.add_section()
        doc.add_paragraph("Section 2")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig(
                page_settings=PageSettings(left_margin=4.0)
            )
            result_path = process_word(temp_path, style_config)

            # 验证文件可以打开
            result_doc = Document(result_path)
            assert len(result_doc.sections) >= 2
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_document_with_headings(self):
        """测试带标题的文档。"""
        doc = Document()
        doc.add_heading("Main Title", level=1)
        doc.add_heading("Subsection", level=2)
        doc.add_heading("Sub-subsection", level=3)
        doc.add_paragraph("Content text")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            doc.save(f.name)
            temp_path = f.name

        try:
            style_config = StyleConfig()
            result_path = process_word(temp_path, style_config)

            # 验证文件可以打开
            result_doc = Document(result_path)
            headings = [p for p in result_doc.paragraphs if p.style.name.startswith('Heading')]
            assert len(headings) >= 1
        finally:
            for path in [temp_path, result_path]:
                if os.path.exists(path):
                    os.unlink(path)


class TestConvertDocument:
    """完整转换流程测试（需要 LaTeX 文件）。"""

    def test_convert_with_sample_latex(self):
        """测试使用示例 LaTeX 文件的完整转换。"""
        # 创建简单的 LaTeX 文件
        tex_content = r"""
\documentclass{article}
\geometry{left=3cm,right=3cm}
\begin{document}
\section{Test Section}
Content here.
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as tex_f:
            tex_f.write(tex_content)
            tex_path = tex_f.name

        # 创建简单的 Word 文件
        doc = Document()
        doc.add_heading("My Title", level=1)
        doc.add_paragraph("Some content")

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as doc_f:
            doc.save(doc_f.name)
            docx_path = doc_f.name

        try:
            # 执行转换
            result_path = convert_document(tex_path, docx_path)

            # 验证结果
            assert os.path.exists(result_path)
            result_doc = Document(result_path)
            assert len(result_doc.paragraphs) >= 1
        finally:
            # 清理所有临时文件
            for path in [tex_path, docx_path]:
                if os.path.exists(path):
                    os.unlink(path)
            # 清理输出文件
            if 'result_path' in locals() and os.path.exists(result_path):
                os.unlink(result_path)
