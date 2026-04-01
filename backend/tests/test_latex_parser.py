"""LaTeX 解析器单元测试。"""

import os
import tempfile
import pytest

from app.parsers.latex_parser import LaTeXParser, LaTeXParserError, parse_latex


class TestLaTeXParserNormal:
    """正常解析场景测试。"""

    def test_parse_minimal_article(self):
        """测试解析最小化的 article 文档。"""
        tex_content = r"""
\documentclass{article}
\begin{document}
Hello World!
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.document_class == "article"
            assert result.page_settings.left_margin == 2.54
            assert result.section_styles.section.bold == True
        finally:
            os.unlink(temp_path)

    def test_parse_with_geometry(self):
        """测试解析带 geometry 设置的文档。"""
        tex_content = r"""
\documentclass{article}
\usepackage{geometry}
\geometry{left=3cm,right=3cm,top=2.5cm,bottom=2.5cm}
\begin{document}
Test
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.page_settings.left_margin == 3.0
            assert result.page_settings.right_margin == 3.0
            assert result.page_settings.top_margin == 2.5
            assert result.page_settings.bottom_margin == 2.5
        finally:
            os.unlink(temp_path)

    def test_parse_with_linespread(self):
        """测试解析带 linespread 设置的文档。"""
        tex_content = r"""
\documentclass{article}
\linespread{1.2}
\begin{document}
Test
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.page_settings.line_spacing == 1.2
        finally:
            os.unlink(temp_path)

    def test_parse_with_sections(self):
        """测试解析带章节的文档。"""
        tex_content = r"""
\documentclass{article}
\begin{document}
\section{Introduction}
\subsection{Background}
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.document_class == "article"
            # 默认 section 样式应该是加粗
            assert result.section_styles.section.bold == True
        finally:
            os.unlink(temp_path)

    def test_parse_with_textbf(self):
        """测试解析带 textbf 命令的文档。"""
        tex_content = r"""
\documentclass{article}
\begin{document}
This is \textbf{bold} text.
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.text_styles.textbf == True
        finally:
            os.unlink(temp_path)

    def test_parse_with_textit(self):
        """测试解析带 textit 命令的文档。"""
        tex_content = r"""
\documentclass{article}
\begin{document}
This is \textit{italic} text.
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.text_styles.textit == True
        finally:
            os.unlink(temp_path)


class TestLaTeXParserExceptions:
    """异常输入场景测试。"""

    def test_unsupported_document_class(self):
        """测试不支持的文档类抛出 ValueError。"""
        tex_content = r"""
\documentclass{book}
\begin{document}
Test
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match="不支持的文档类"):
                parse_latex(temp_path)
        finally:
            os.unlink(temp_path)

    def test_file_not_found(self):
        """测试文件不存在时抛出 LaTeXParserError。"""
        with pytest.raises(LaTeXParserError, match="文件不存在"):
            parse_latex("/nonexistent/path/file.tex")

    def test_invalid_latex_syntax(self):
        """测试无效 LaTeX 语法时的处理。"""
        # TexSoup 通常能容忍一些语法错误，但这里测试严重损坏的内容
        tex_content = r"""
\documentclass{article}
\begin{document}
\textbf{unclosed
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            # TexSoup 可能会解析成功或失败，取决于其容错能力
            result = parse_latex(temp_path)
            # 如果解析成功，文档类应该是 article
            assert result.document_class == "article"
        except LaTeXParserError:
            # 解析失败也是可接受的结果
            pass
        finally:
            os.unlink(temp_path)

    def test_report_class_with_options(self):
        """测试带选项的文档类声明（如 \documentclass[12pt]{article}）。"""
        tex_content = r"""
\documentclass[12pt,a4paper]{article}
\begin{document}
Test
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.document_class == "article"
        finally:
            os.unlink(temp_path)


class TestLaTeXParserEdgeCases:
    """边界情况测试。"""

    def test_empty_file(self):
        """测试空文件的处理。"""
        tex_content = ""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            # 应该返回默认配置
            assert result.document_class == "article"
        finally:
            os.unlink(temp_path)

    def test_no_begin_end(self):
        """测试没有 document 环境的文件。"""
        tex_content = r"""
\documentclass{article}
\section{Test}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.document_class == "article"
        finally:
            os.unlink(temp_path)

    def test_geometry_without_units(self):
        """测试 geometry 选项不带单位的处理。"""
        tex_content = r"""
\documentclass{article}
\geometry{left=3,right=2.5}
\begin{document}
Test
\end{document}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False) as f:
            f.write(tex_content)
            temp_path = f.name

        try:
            result = parse_latex(temp_path)
            assert result.page_settings.left_margin == 3.0
            assert result.page_settings.right_margin == 2.5
        finally:
            os.unlink(temp_path)
