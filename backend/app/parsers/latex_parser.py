"""LaTeX 文件解析模块。

使用 TexSoup 解析 LaTeX 文件，提取样式配置信息。
"""

import re
from typing import Optional

from TexSoup import TexSoup

from app.models.style_config import (
    StyleConfig,
    PageSettings,
    SectionStyle,
    SectionStyles,
    TextStyles,
)


class LaTeXParserError(Exception):
    """LaTeX 解析异常。"""

    pass


class LaTeXParser:
    """LaTeX 文件解析器。"""

    # 文档类白名单（支持中文文档类）
    SUPPORTED_DOCUMENT_CLASSES = {
        "article", "ctexart",  # 文章类
        "ctexbook", "ctexrep",  # 书籍/报告类
    }

    # 字号映射（LaTeX 命令 -> 磅值）
    FONT_SIZE_MAP = {
        "tiny": 5,
        "scriptsize": 7,
        "footnotesize": 8,
        "small": 9,
        "normalsize": 10,
        "large": 11,
        "Large": 12,
        "LARGE": 14,
        "huge": 18,
        "Huge": 20,
    }

    def __init__(self):
        self._soup = None
        self._document_class: Optional[str] = None

    def parse(self, tex_path: str) -> StyleConfig:
        """解析 LaTeX 文件并返回样式配置。

        Args:
            tex_path: .tex 文件路径

        Returns:
            StyleConfig: 样式配置对象

        Raises:
            LaTeXParserError: 解析失败时抛出
            ValueError: 不支持的文档类时抛出
        """
        try:
            with open(tex_path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            raise LaTeXParserError(f"文件不存在：{tex_path}")
        except UnicodeDecodeError:
            raise LaTeXParserError(f"文件编码错误，请使用 UTF-8 编码：{tex_path}")

        # 预处理：尝试修复常见的语法错误
        content = self._preprocess_latex(content)

        try:
            self._soup = TexSoup(content)
        except Exception as e:
            raise LaTeXParserError(f"TexSoup 解析失败：{str(e)}")

        self._document_class = self._parse_document_class()
        self._validate_document_class()

        return StyleConfig(
            document_class=self._document_class,
            page_settings=self._parse_page_settings(),
            section_styles=self._parse_section_styles(),
            text_styles=self._parse_text_styles(),
        )

    def _preprocess_latex(self, content: str) -> str:
        """预处理 LaTeX 内容，尝试修复常见语法错误。

        包括：
        1. 移除未正确闭合的环境（如 spacing, singlespacing 等）
        2. 移除导致解析失败的问题命令
        """
        # 环境列表，这些环境经常忘记闭合
        envs_to_fix = [
            'spacing', 'singlespacing', 'onehalfspacing', 'doublespacing',
            'itemize', 'enumerate', 'description',
            'quote', 'quotation', 'verse',
            'center', 'flushleft', 'flushright',
            'minipage', 'tabular', 'table', 'figure',
        ]

        for env in envs_to_fix:
            # 匹配 \begin{env} 或 \begin{env}{...}
            begin_pattern = r'\\begin\{' + env + r'\}(?:\{[^}]*\})?'
            end_pattern = r'\\end\{' + env + r'\}'

            begins = len(re.findall(begin_pattern, content, re.MULTILINE))
            ends = len(re.findall(end_pattern, content, re.MULTILINE))

            # 如果 begin 比 end 多，在 \end{document} 前添加缺失的 end
            if begins > ends:
                missing = begins - ends
                end_tag = '\\end{' + env + '}'
                # 在 \end{document} 之前插入缺失的闭合标签
                for _ in range(missing):
                    content = content.replace('\\end{document}', end_tag + '\n\\end{document}')

        return content

    def _parse_document_class(self) -> str:
        """解析文档类声明。"""
        documentclass = self._soup.find("documentclass")
        if documentclass:
            args = documentclass.args
            if args:
                # 获取最后一个参数（文档类名称）
                # 例如：\documentclass[12pt,a4paper]{article} -> article
                doc_class = str(args[-1]).strip("{}")
                return doc_class
        return "article"

    def _validate_document_class(self) -> None:
        """验证文档类是否支持。"""
        if self._document_class not in self.SUPPORTED_DOCUMENT_CLASSES:
            raise ValueError(
                f"不支持的文档类：'{self._document_class}'。"
                f"本工具仅支持 article 文档类。"
            )

    def _parse_page_settings(self) -> PageSettings:
        """解析页面设置（geometry 宏包）。"""
        settings = PageSettings()

        geometry = self._soup.find("geometry")
        if geometry:
            settings = self._parse_geometry_options(str(geometry))

        # 解析 linespread
        linespread = self._soup.find("linespread")
        if linespread:
            try:
                value = str(linespread.args[0]).strip("{}")
                settings.line_spacing = float(value)
            except (IndexError, ValueError):
                pass

        return settings

    def _parse_geometry_options(self, geometry_str: str) -> PageSettings:
        """解析 geometry 宏包选项。"""
        settings = PageSettings()

        # 提取选项内容：\geometry{left=3cm,right=3cm,...}
        match = re.search(r"\{([^}]*)\}", geometry_str)
        if not match:
            return settings

        options = match.group(1).split(",")
        for option in options:
            option = option.strip()
            if "=" not in option:
                continue

            key, value = option.split("=", 1)
            key = key.strip()
            value = value.strip()

            # 移除单位（cm）
            value_num = re.sub(r"[^\d.]", "", value)
            try:
                value_float = float(value_num)
            except ValueError:
                continue

            if key == "left":
                settings.left_margin = value_float
            elif key == "right":
                settings.right_margin = value_float
            elif key == "top":
                settings.top_margin = value_float
            elif key == "bottom":
                settings.bottom_margin = value_float
            elif key == "paperwidth":
                settings.paper_width = value_float
            elif key == "paperheight":
                settings.paper_height = value_float

        return settings

    def _parse_section_styles(self) -> SectionStyles:
        """解析章节样式。"""
        return SectionStyles(
            section=self._parse_section_style("section"),
            subsection=self._parse_section_style("subsection"),
            subsubsection=self._parse_section_style("subsubsection"),
        )

    def _parse_section_style(self, section_type: str) -> SectionStyle:
        """解析特定级别章节的样式。

        查找文档中的 \section{...} 等命令，分析其周围的格式命令。
        由于 LaTeX 中样式通常通过命令作用于后续内容，这里基于常见约定返回默认值。
        """
        style = SectionStyle()

        # 尝试查找 section 相关命令，分析样式
        sections = self._soup.find_all(section_type)
        for section in sections:
            # 检查 section 标题中是否包含样式命令
            section_str = str(section)
            style = self._extract_style_from_string(section_str, style)

        return style

    def _extract_style_from_string(self, text: str, style: SectionStyle) -> SectionStyle:
        """从字符串中提取样式信息。"""
        if r"\bf" in text or r"\bfseries" in text or r"\textbf{" in text:
            style.bold = True
        if r"\it" in text or r"\itshape" in text or r"\textit{" in text:
            style.italic = True
        if r"\ul{" in text:
            style.underline = True

        # 字号提取
        for cmd, size in self.FONT_SIZE_MAP.items():
            if f"\\{cmd}" in text:
                style.font_size = size
                break

        return style

    def _parse_text_styles(self) -> TextStyles:
        """解析基础文本样式。"""
        styles = TextStyles()

        # 检查是否存在 textbf 命令
        if self._soup.find("textbf"):
            styles.textbf = True

        # 检查是否存在 textit 命令
        if self._soup.find("textit"):
            styles.textit = True

        return styles


def parse_latex(tex_path: str) -> StyleConfig:
    """便捷函数：解析 LaTeX 文件。

    Args:
        tex_path: .tex 文件路径

    Returns:
        StyleConfig: 样式配置对象
    """
    parser = LaTeXParser()
    return parser.parse(tex_path)
