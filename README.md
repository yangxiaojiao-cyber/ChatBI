# ChatBI - 智能数据分析对话系统

> 让每个人都能通过自然语言对话，轻松完成数据分析与可视化。

## 功能特性

- 💬 **智能对话**：基于 DeepSeek 大模型，自然语言交互式数据分析
- 📊 **自动图表**：上传 Excel/CSV 文件，AI 自动生成 ECharts 可视化图表
- 📈 **数据看板**：将对话中生成的图表汇总为数据看板
- 🔄 **多轮对话**：支持多轮追问，逐步深入分析数据
- 👍 **回复评价**：对 AI 回复进行点赞/点踩评价

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Element Plus + ECharts |
| 后端 | Python 3.11+ + FastAPI + PyCore 框架 |
| 数据库 | SQLite (aiosqlite) |
| AI 模型 | DeepSeek (OpenAI 兼容接口) |
| 文件解析 | pandas + openpyxl |

## 快速开始

### 1. 环境要求

- Python 3.11+
- Node.js 18+
- DeepSeek API Key

### 2. 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # macOS/Linux

# 安装依赖
pip install -r requirements.txt

# 修改配置文件（填入你的 DeepSeek API Key）
# 编辑 config/app.toml
# deepseek_api_key = "your-real-api-key"

# 启动服务
cd ..  # 回到项目根目录
python -m uvicorn backend.src.main:app --host 0.0.0.0 --port 8000 --reload
```

> 也可以在 `backend/` 目录下运行：`PYTHONPATH=.. uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload`

### 3. 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 4. 访问系统

- 前端页面：http://localhost:5173
- 后端 API 文档：http://localhost:8000/docs
- 默认用户名：`admin`

## 项目结构

```
ChatBI/
├── backend/                 # 后端代码
│   ├── config/app.toml      # 配置文件（⚠️ 需要填写 API Key）
│   ├── src/
│   │   ├── main.py          # 应用入口
│   │   ├── api/routes/      # API 路由
│   │   ├── services/        # 业务逻辑
│   │   ├── repositories/    # 数据访问
│   │   ├── models/          # Pydantic 模型
│   │   └── db/              # 数据库模型
│   └── uploads/             # 文件存储目录
├── frontend/                # 前端代码
│   └── src/
│       ├── pages/           # 页面组件
│       ├── components/      # UI 组件
│       ├── stores/          # Pinia 状态管理
│       └── services/        # API 调用
├── pycore/                  # PyCore 框架
└── docs/                    # 文档
    └── PRD.md               # 产品需求文档
```

## 配置说明

编辑 `backend/config/app.toml`：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `debug` | 调试模式 | `true` |
| `host` | 后端监听地址 | `0.0.0.0` |
| `port` | 后端监听端口 | `8000` |
| `database_url` | 数据库连接 URL | `sqlite+aiosqlite:///./chatbi.db` |
| `cors_origins` | CORS 允许的源 | `["http://localhost:5173"]` |
| `jwt_secret` | JWT 密钥（生产环境请修改） | `chatbi-secret-key...` |
| `deepseek_api_key` | **⚠️ 必填** DeepSeek API Key | `your-deepseek-api-key-here` |
| `deepseek_base_url` | DeepSeek API 地址 | `https://api.deepseek.com` |
| `deepseek_model` | DeepSeek 模型名称 | `deepseek-chat` |
| `upload_dir` | 文件上传目录 | `uploads` |
| `max_file_size` | 最大文件大小（字节） | `20971520` (20MB) |
