# LaTeX-Word 样式转换工具

一个轻量级的 Web 应用，自动将 LaTeX 模板的样式应用到 Word 文档中，解决学术写作中格式反复手动调整的痛点。

## ✨ 特性

- 🚀 **自动转换** - 解析 LaTeX 模板样式，自动应用到 Word 文档
- 📐 **页面设置** - 支持页边距、纸张大小、行距等设置
- 📝 **章节样式** - 支持 \section/\subsection 等级联样式映射
- 🔒 **安全** - 临时文件 1 小时自动清理，不保存用户上传的内容
- 🐳 **一键部署** - Docker 容器化，快速启动

## 📦 快速开始

### 使用 Docker Compose（推荐）

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

访问 http://localhost:3000 使用前端界面。

### 本地开发

#### 后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
pytest tests/ -v

# 代码格式化
black app/ tests/

# 类型检查
mypy app/
```

后端 API 文档：http://localhost:8000/docs

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 代码检查
npm run lint:fix
```

## 📖 使用说明

1. 上传 LaTeX 模板文件（.tex）
2. 上传 Word 文档文件（.docx）
3. 点击「开始转换」
4. 下载转换后的 Word 文档

### 支持的 LaTeX 命令

| 类别 | 命令 | 说明 |
|------|------|------|
| 文档类 | `\documentclass{article}` | 仅支持 article 类 |
| 页面设置 | `\geometry{left=3cm,right=3cm,...}` | 页边距、纸张大小 |
| 行距 | `\linespread{1.5}` | 行距倍数 |
| 章节 | `\section`, `\subsection` | 章节层级样式 |
| 文本格式 | `\textbf{}`, `\textit{}` | 加粗、斜体 |

## 🏗️ 技术架构

```
┌─────────────────┐         ┌──────────────────────────┐
│   前端 (React)  │────────▶│   后端 (FastAPI)         │
│  - 文件上传     │  HTTP   │  - API 路由              │
│  - 结果下载     │         │  - LaTeX 解析 (TexSoup)  │
│  - 错误提示     │         │  - Word 处理 (python-docx)│
└─────────────────┘         └──────────────────────────┘
```

### 技术栈

- **前端**: React 18 + TypeScript 5 + Ant Design 5
- **后端**: Python 3.11 + FastAPI 0.100
- **核心库**: TexSoup 0.3, python-docx 0.8.11
- **部署**: Docker + Docker Compose

## 📁 项目结构

```
latex-word-style-tool/
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── components/      # React 组件
│   │   ├── services/        # API 调用
│   │   ├── types/           # TypeScript 类型
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/             # API 路由
│   │   ├── parsers/         # LaTeX 解析
│   │   ├── processors/      # Word 处理
│   │   ├── models/          # 数据模型
│   │   └── utils/           # 工具函数
│   ├── tests/               # 单元测试
│   ├── main.py              # 入口
│   └── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔌 API 文档

### POST /api/convert

上传文件并触发转换。

**请求参数**:
- `tex_file`: LaTeX 模板文件（multipart/form-data）
- `docx_file`: Word 文档文件（multipart/form-data）

**响应示例**:
```json
{
  "success": true,
  "download_url": "/api/download/xxx_styled.docx",
  "filename": "xxx_styled.docx"
}
```

### GET /api/download/{filename}

下载转换后的文件。

### POST /api/cleanup?hours=1

手动触发清理旧文件。

## ⚠️ 注意事项

1. 本工具仅支持 `article` 文档类
2. 上传的文件会在 1 小时后自动清理
3. 转换后的文件名会添加 `_styled` 后缀

## 📝 开发规范

- 后端代码遵循 PEP 8，使用 black 格式化
- 前端代码使用 ESLint + Prettier 格式化
- 核心模块必须编写单元测试
- Commit Message 格式：`[模块] 简要描述`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
