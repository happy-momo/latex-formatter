# LaTeX-Word 样式转换工具 - 项目开发规范
本文档是 Claude Code 开发本项目的核心指南，所有代码生成、架构决策需严格遵循。

## 1. 项目简介
轻量级工具，帮助用户将 LaTeX 模板的样式自动应用到 Word 文档，解决学术格式调整痛点。

## 2. 技术栈与版本约束
### 2.1 后端技术栈
- **语言**：Python 3.10+，必须使用类型提示（Type Hints）
- **Web 框架**：FastAPI 0.100+，使用 Pydantic 2.0+ 定义数据模型
- **核心库**：
  - TexSoup 0.3.0+（LaTeX 解析）
  - python-docx 0.8.11+（Word 处理）
- **代码规范**：遵循 PEP 8，使用 `black` 格式化代码，`mypy` 做类型检查

### 2.2 前端技术栈
- **语言**：TypeScript 5.0+
- **框架**：React 18+，使用函数式组件 + Hooks
- **UI 组件库**：Ant Design 5+
- **代码规范**：使用 ESLint + Prettier 格式化

### 2.3 工具与部署
- **依赖管理**：后端用 `pip` + `requirements.txt`，前端用 `npm`
- **部署**：Docker，必须编写 `Dockerfile` 和 `docker-compose.yml`

## 3. 项目目录结构（严格遵循）
latex-word-style-tool/├── frontend/│ ├── public/│ ├── src/│ │ ├── components/ # 纯 UI 组件（Uploader/Downloader）│ │ ├── services/ # API 调用封装│ │ ├── types/ # TypeScript 类型定义│ │ ├── App.tsx│ │ └── main.tsx│ ├── package.json│ └── tsconfig.json├── backend/│ ├── app/│ │ ├── api/ # FastAPI 路由（router 拆分）│ │ │ ├── init.py│ │ │ └── convert.py # 转换相关 API│ │ ├── parsers/ # LaTeX 解析模块│ │ │ ├── init.py│ │ │ └── latex_parser.py│ │ ├── processors/ # Word 处理模块│ │ │ ├── init.py│ │ │ └── word_processor.py│ │ ├── models/ # Pydantic 数据模型│ │ │ ├── init.py│ │ │ └── style_config.py│ │ └── utils/ # 工具函数（文件存储、错误处理）│ ├── tests/ # 单元测试（pytest）│ │ ├── test_latex_parser.py│ │ └── test_word_processor.py│ ├── main.py # FastAPI 入口│ └── requirements.txt├── docs/ # 项目文档├── .gitignore├── Dockerfile├── docker-compose.yml└── README.md


## 4. 核心模块开发规范
### 4.1 后端：LaTeX 解析模块
- **文件位置**：`backend/app/parsers/latex_parser.py`
- **输入输出约束**：
  - 输入：`.tex` 文件路径（`str`）
  - 输出：`StyleConfig` 对象（定义在 `models/style_config.py`）
- **核心要求**：
  - 仅支持 `article` 文档类，其他文档类抛出 `ValueError`
  - 解析失败时返回明确的错误信息，不静默失败
  - 必须编写单元测试，覆盖「正常解析」和「异常输入」场景

### 4.2 后端：Word 处理模块
- **文件位置**：`backend/app/processors/word_processor.py`
- **输入输出约束**：
  - 输入：`.docx` 文件路径（`str`） + `StyleConfig` 对象
  - 输出：修改后的 `.docx` 文件路径（`str`）
- **核心要求**：
  - 保留 Word 文档的文本内容，仅修改样式
  - 修改前备份原文件（存储在临时目录）
  - 必须编写单元测试，验证样式应用正确性

### 4.3 后端：API 路由
- **文件位置**：`backend/app/api/convert.py`
- **核心路由**：
  - `POST /api/convert`：接收 `tex_file` 和 `docx_file`（FormData），返回 `{"download_url": "..."}`
  - 错误响应：使用 `HTTPException`，状态码 + 明确错误信息
- **核心要求**：
  - 文件存储在临时目录，转换完成后 1 小时自动清理
  - 不保存用户上传的文件，仅用于转换

## 6. 常用命令（Claude Code 可直接执行）
### 6.1 后端命令
  - 安装依赖：cd backend && pip install -r requirements.txt
  - 启动开发服务器：cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000
  - 运行单元测试：cd backend && pytest tests/ -v
  - 格式化代码：cd backend && black app/ tests/
  - 类型检查：cd backend && mypy app/

### 6.2 前端命令

  - 安装依赖：cd frontend && npm install
  - 启动开发服务器：cd frontend && npm run dev
  - 格式化代码：cd frontend && npm run lint:fix

### 6.3 Docker 命令

- 构建镜像：docker-compose build
- 启动服务：docker-compose up -d
- 查看日志：docker-compose logs -f

## 7. 开发流程约束

- 先写测试，再实现功能：核心模块（LaTeX 解析、Word 处理）必须先写单元测试，再写实现代码
- 小步提交：每个功能点单独提交，Commit Message 格式：[模块] 简要描述（如 [parser] 支持解析 \section 样式）
- 代码审查：提交前运行 black/mypy/pytest，确保无错误
- 文档同步：修改架构或新增功能时，同步更新本文档和 README.md

## 8. 注意事项

- 安全第一：不保存用户上传的文件，临时文件及时清理
- 错误友好：所有错误返回明确的中文提示，避免技术术语
- MVP 优先：严格按照开发文档的 MVP 功能开发，不提前实现非核心功能
- 依赖稳定：新增依赖时必须指定版本号，更新到 requirements.txt 或 package.json

