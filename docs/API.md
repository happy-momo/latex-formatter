# API 开发文档

## 接口列表

### 1. 转换接口

**端点**: `POST /api/convert`

**描述**: 上传 LaTeX 模板和 Word 文档，返回转换后的文件下载链接。

**请求格式**: `multipart/form-data`

**请求参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| tex_file | File | 是 | LaTeX 模板文件 (.tex) |
| docx_file | File | 是 | Word 文档文件 (.docx) |

**成功响应 (200)**:
```json
{
  "success": true,
  "download_url": "/api/download/document_20240101120000_abc123_styled.docx",
  "filename": "document_20240101120000_abc123_styled.docx"
}
```

**错误响应**:

| 状态码 | 描述 |
|--------|------|
| 400 | 文件格式错误、LaTeX 解析失败、Word 处理失败 |
| 404 | 文件不存在 |
| 500 | 服务器内部错误 |

**错误响应示例**:
```json
{
  "detail": "不支持的文档类：'book'。本工具仅支持 article 文档类。"
}
```

---

### 2. 下载接口

**端点**: `GET /api/download/{filename}`

**描述**: 下载转换后的 Word 文档。

**路径参数**:
- `filename`: 转换后的文件名

**响应**: 文件流 (`application/vnd.openxmlformats-officedocument.wordprocessingml.document`)

---

### 3. 清理接口

**端点**: `POST /api/cleanup`

**描述**: 手动触发清理超时的临时文件。

**查询参数**:
- `hours`: 清理超过多少小时的文件（可选，默认 1）

**响应示例**:
```json
{
  "success": true,
  "cleaned_files": 5
}
```

---

## 数据模型

### StyleConfig

LaTeX 样式配置模型。

```json
{
  "document_class": "article",
  "page_settings": {
    "left_margin": 2.54,
    "right_margin": 2.54,
    "top_margin": 2.54,
    "bottom_margin": 2.54,
    "paper_width": 21.0,
    "paper_height": 29.7,
    "line_spacing": 1.5
  },
  "section_styles": {
    "section": {
      "font_size": 12,
      "bold": true,
      "italic": false,
      "underline": false
    },
    "subsection": {
      "font_size": 11,
      "bold": true,
      "italic": false,
      "underline": false
    }
  },
  "text_styles": {
    "textbf": false,
    "textit": false
  }
}
```
