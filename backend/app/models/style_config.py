"""Pydantic models for style configuration."""

from pydantic import BaseModel, Field
from typing import Optional


class PageSettings(BaseModel):
    """页面设置配置。"""

    left_margin: float = Field(default=2.54, description="左边距（厘米）")
    right_margin: float = Field(default=2.54, description="右边距（厘米）")
    top_margin: float = Field(default=2.54, description="上边距（厘米）")
    bottom_margin: float = Field(default=2.54, description="下边距（厘米）")
    paper_width: float = Field(default=21.0, description="纸张宽度（厘米）")
    paper_height: float = Field(default=29.7, description="纸张高度（厘米）")
    line_spacing: float = Field(default=1.5, description="行距倍数")


class SectionStyle(BaseModel):
    """章节样式配置。"""

    font_size: int = Field(default=12, description="字号（磅）")
    bold: bool = Field(default=True, description="是否加粗")
    italic: bool = Field(default=False, description="是否斜体")
    underline: bool = Field(default=False, description="是否下划线")


class SectionStyles(BaseModel):
    """各级章节样式。"""

    section: SectionStyle = Field(default_factory=SectionStyle, description="一级章节样式")
    subsection: SectionStyle = Field(
        default_factory=lambda: SectionStyle(font_size=11, bold=True),
        description="二级章节样式"
    )
    subsubsection: SectionStyle = Field(
        default_factory=lambda: SectionStyle(font_size=10, bold=False),
        description="三级章节样式"
    )


class TextStyles(BaseModel):
    """基础文本样式。"""

    textbf: bool = Field(default=False, description="是否加粗")
    textit: bool = Field(default=False, description="是否斜体")


class StyleConfig(BaseModel):
    """样式配置主模型。"""

    page_settings: PageSettings = Field(default_factory=PageSettings, description="页面设置")
    section_styles: SectionStyles = Field(default_factory=SectionStyles, description="章节样式")
    text_styles: TextStyles = Field(default_factory=TextStyles, description="文本样式")
    document_class: str = Field(default="article", description="LaTeX 文档类")
