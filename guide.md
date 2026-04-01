1. 项目概述
本项目是一个轻量级 LaTeX-Word 样式转换工具，核心目标是让用户上传 LaTeX 模板和 Word 文档后，自动将 LaTeX 模板的样式规范（章节层级、字体、页面设置等）应用到 Word 文档中，解决学术写作中「格式反复手动调整」的痛点。

2. MVP 阶段核心功能（最高优先级）
2.1 必须实现的功能

功能模块	具体描述	验收标准
文件上传与下载	支持用户上传 .tex（LaTeX 模板）和 .docx（Word 文档），转换完成后提供 .docx 下载	上传后文件正确存储，下载的 Word 可正常打开
LaTeX 模板解析（基础版）	仅支持标准 article 文档类，提取：1. 页面设置（页边距、纸张大小、行距）2. 章节层级样式（\section/\subsection 的字体、字号、加粗）3. 基础文本样式（\textbf/\textit）	解析后生成结构化的「样式配置 JSON」，关键字段无缺失
Word 样式应用（基础版）	根据样式配置 JSON，修改 Word 文档：1. 应用页面设置2. 重新映射章节层级（如 Word「标题 1」对应 LaTeX \section）3. 替换基础文本样式	转换后的 Word 样式与 LaTeX 模板一致，无明显格式错误
简单错误处理	对无效文件格式、解析失败给出友好提示	上传非 .tex/.docx 时提示错误，而非崩溃

3. 技术架构
3.1 整体架构图

┌─────────────────┐         ┌──────────────────────────┐
│   前端 (React)  │────────▶│   后端 (FastAPI + Python)│
│  - 文件上传     │  HTTP   │  - API 路由              │
│  - 结果下载     │         │  - LaTeX 解析模块        │
│  - 错误提示     │         │  - Word 处理模块         │
└─────────────────┘         │  - 样式映射引擎          │
                             └──────────────────────────┘
3.2 技术栈选型

层级	技术选型	版本要求	说明
前端	React + TypeScript + Ant Design	React 18+, Ant Design 5+	快速构建简洁的上传 / 下载界面
后端	Python + FastAPI	Python 3.10+, FastAPI 0.100+	轻量级 API 服务，支持异步处理
LaTeX 解析	TexSoup	0.3.0+	解析 .tex 文件结构与样式命令
Word 处理	python-docx	0.8.11+	读取 / 修改 .docx 样式与内容
部署	Docker	-	封装依赖，一键启动

3.3 项目目录结构

latex-word-style-tool/
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── components/      # 上传/下载组件
│   │   └── App.tsx
│   └── package.json
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/             # API 路由
│   │   ├── parsers/         # LaTeX 解析模块
│   │   ├── processors/      # Word 处理模块
│   │   └── models/          # 数据模型（样式配置）
│   ├── main.py              # 后端入口
│   └── requirements.txt
├── docs/                    # 文档
└── README.md

4. 核心模块设计
4.1 后端：LaTeX 解析模块

    输入：.tex 文件路径
    输出：StyleConfig 数据模型（Pydantic）
    核心逻辑：
        用 TexSoup 读取 .tex 文件
        提取 \documentclass{article} 确认文档类
        解析 \geometry{} 获取页边距，解析 \linespread{} 获取行距
        提取 \section/\subsection 的字体命令（如 \Large/\bfseries）
        映射为 StyleConfig 对象

4.2 后端：Word 处理模块

    输入：.docx 文件路径 + StyleConfig 对象
    输出：修改后的 .docx 文件路径
    核心逻辑：
        用 python-docx 打开 Word 文档
        修改 section 对象应用页面设置
        遍历段落，根据样式配置修改「标题 1」「标题 2」等样式
        保存修改后的文档

4.3 后端：API 路由

    POST /api/upload：接收上传的 .tex 和 .docx，返回 task_id
    GET /api/convert/{task_id}：触发转换，返回转换后的文件下载链接




