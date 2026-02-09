# ChatBI 产品需求文档 (PRD)

> **文档版本**：v1.0.0
> **创建日期**：2026-02-08
> **状态**：已确认，待开发

---

## 一、产品路线图 (Product Roadmap)

### 1.1 核心目标 (Mission)

> **让每个人都能通过自然语言对话，轻松完成数据分析与可视化——无需 SQL，无需编程，上传文件即出图表。**

### 1.2 用户画像 (Persona)

| 维度 | 描述 |
|------|------|
| **目标用户** | 业务分析师、运营人员、中小团队管理者 |
| **技术水平** | 不会写 SQL，不熟悉 BI 工具（如 Tableau、PowerBI） |
| **核心痛点** | 有数据但看不懂，想分析却要等数据团队排期；想出图表但不会用工具 |
| **期望体验** | 像和同事聊天一样，把 Excel 甩过去，直接问"帮我分析一下"，就能得到专业图表 |

### 1.3 V1: 最小可行产品 (MVP)

#### 界面 1 — 智能对话

| # | 功能 | 说明 |
|---|------|------|
| 1 | **简易登录** | 输入用户名 `admin` 直接进入，无密码 |
| 2 | **文件上传** | 支持 Excel (.xlsx/.xls) 和 CSV，单文件最大 20MB |
| 3 | **自动图表生成** | 上传文件后，AI 自动解析数据并生成可视化图表（柱状图、折线图、饼图、数据表格） |
| 4 | **多轮对话** | 用户可追问调整分析角度，如"按月份拆分"、"只看华东地区" |
| 5 | **历史会话管理** | 左侧边栏展示历史对话列表，支持点击切换、删除会话 |
| 6 | **新建对话** | 点击按钮开启新的对话会话 |
| 7 | **回复评价** | 对每条 AI 回复可点赞 👍 或点踩 👎 |
| 8 | **富文本渲染** | 支持 Markdown 格式（表格、加粗、列表）+ 内嵌 ECharts 图表 |

#### 界面 2 — 数据看板

| # | 功能 | 说明 |
|---|------|------|
| 1 | **文件分析看板** | 展示基于上传文件自动生成的图表集合 |
| 2 | **会话关联** | 可通过下拉选择不同会话，查看对应文件的分析图表 |
| 3 | **基础图表类型** | 柱状图、折线图、饼图、数据表格 |
| 4 | **看板布局** | 图表以卡片网格形式展示，自适应排列 |

#### 系统能力

| # | 功能 | 说明 |
|---|------|------|
| 1 | **DeepSeek 模型** | 使用 DeepSeek API 进行数据分析与对话 |
| 2 | **文件存储** | 文件存磁盘 `uploads/` 目录，元数据（文件名、大小、路径、关联会话）存 SQLite |
| 3 | **非流式响应** | 等待完整响应后一次性展示 |

### 1.4 V2 及以后版本 (Future Releases)

| 版本 | 功能 | 说明 |
|------|------|------|
| V2 | 流式输出 | 逐字打出 AI 回复，提升交互体感 |
| V2 | 会话重命名 | 用户自定义会话标题 |
| V2 | 会话搜索 | 搜索历史对话内容 |
| V2 | 图表导出 | 将图表导出为 PNG/PDF |
| V2 | 多文件上传 | 一次对话中上传多个文件进行联合分析 |
| V3 | 多用户系统 | 完整的注册/登录/权限管理 |
| V3 | 多模型切换 | 支持 GPT-4、通义千问等多模型 |
| V3 | 数据库直连 | 直接连接 MySQL/PostgreSQL 进行查询分析 |
| V3 | 看板自定义 | 用户自由拖拽、配置看板布局和图表 |
| V3 | 更多文件格式 | PDF、Word、图片 OCR |

---

## 二、关键业务逻辑 (Business Rules)

### 2.1 登录规则
- 用户输入用户名 `admin` 即可登录，无需密码
- 系统为该用户名创建/关联唯一的用户记录
- 用户标识存储在浏览器 Session 中

### 2.2 文件处理流程
1. 上传文件 → 校验格式（仅 xlsx/xls/csv）和大小（≤20MB）
2. 文件存储到服务器磁盘 `uploads/` 目录，以 UUID 重命名防止冲突
3. 解析文件内容（读取表头和数据行）→ 构建数据摘要（字段名、数据类型、行数、示例数据）
4. 将数据摘要 + 用户提问发送给 DeepSeek → 获取分析结果和图表配置（JSON）
5. 前端渲染 Markdown 文本 + ECharts 图表

### 2.3 图表生成规则
- DeepSeek 返回结构化的图表配置（ECharts option JSON 格式）
- 前端使用 ECharts 渲染图表
- AI 根据数据特征自动推荐图表类型：
  - 数值对比 → 柱状图
  - 时间趋势 → 折线图
  - 占比分布 → 饼图
  - 明细数据 → 数据表格

### 2.4 会话管理规则
- 每次"新建对话"创建一条新会话记录
- 会话标题默认取自第一条用户消息的前 20 个字符
- 删除会话同时删除关联的消息记录和评价记录（文件保留）
- 历史会话按更新时间倒序排列

### 2.5 评价规则
- 每条 AI 回复只能评价一次（点赞或点踩）
- 可以更改已有评价（从点赞改为点踩，反之亦然）
- 评价数据存储在后端，用于后续分析模型质量

---

## 三、数据契约 (Data Contract)

### 3.1 核心数据实体

```
User (用户)
├── id: Integer (PK, 自增)
├── username: String (unique, "admin")
├── created_at: DateTime
└── updated_at: DateTime

Conversation (会话)
├── id: Integer (PK, 自增)
├── user_id: Integer (FK → User)
├── title: String (默认截取首条消息前20字符)
├── created_at: DateTime
└── updated_at: DateTime

Message (消息)
├── id: Integer (PK, 自增)
├── conversation_id: Integer (FK → Conversation)
├── role: Enum ("user" | "assistant")
├── content: Text (文本内容, Markdown格式)
├── chart_data: JSON (图表配置, 仅 assistant 消息, 可为空)
├── created_at: DateTime
└── updated_at: DateTime

FileRecord (文件记录)
├── id: Integer (PK, 自增)
├── conversation_id: Integer (FK → Conversation)
├── message_id: Integer (FK → Message, nullable)
├── original_name: String (原始文件名)
├── stored_path: String (磁盘存储路径)
├── file_size: Integer (字节)
├── file_type: String ("xlsx" | "xls" | "csv")
├── data_summary: JSON (解析后的数据摘要)
├── created_at: DateTime
└── updated_at: DateTime

Rating (评价)
├── id: Integer (PK, 自增)
├── message_id: Integer (FK → Message, unique)
├── rating: Enum ("up" | "down")
├── created_at: DateTime
└── updated_at: DateTime
```

### 3.2 API 接口契约

#### 认证相关
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 登录（传入 username） |

#### 会话相关
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/conversations` | 获取当前用户的会话列表 |
| POST | `/api/conversations` | 新建会话 |
| GET | `/api/conversations/{id}` | 获取会话详情（含消息历史） |
| DELETE | `/api/conversations/{id}` | 删除会话 |

#### 消息与对话
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/conversations/{id}/messages` | 发送消息（文本/文件），获取 AI 回复 |
| GET | `/api/conversations/{id}/messages` | 获取会话的消息历史 |

#### 文件上传
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/upload` | 上传文件（multipart/form-data） |

#### 评价
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/messages/{id}/rating` | 对消息评价（up/down） |
| PUT | `/api/messages/{id}/rating` | 修改评价 |

#### 看板
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/dashboard/{conversation_id}` | 获取指定会话的看板数据（图表集合） |

---

## 四、MVP 原型设计（选定方案 A「经典对话」）

### 4.1 设计理念

> 参照 ChatGPT 经典布局，用户零学习成本。左侧历史列表，中央对话区，简洁直觉。
> 图表内嵌在对话气泡中，让数据分析融入对话流，自然流畅。

### 4.2 界面 1 — 智能对话

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  🤖 ChatBI                                          [对话] [看板]   admin ▼ │
├────────────────────┬─────────────────────────────────────────────────────────┤
│                    │                                                         │
│  ＋ 新建对话       │                                                         │
│                    │     💬  请上传 Excel/CSV 文件，或直接输入问题            │
│  ─────────────     │                                                         │
│                    │  ┌─────────────────────────────────────────────────┐     │
│  📄 销售数据分析   │  │ 👤 请帮我分析这个文件的销售趋势                │     │
│     今天           │  │    📎 sales_2024.xlsx (2.3MB)                  │     │
│                    │  └─────────────────────────────────────────────────┘     │
│  📄 用户增长统计   │                                                         │
│     昨天           │  ┌─────────────────────────────────────────────────┐     │
│                    │  │ 🤖 根据分析，以下是销售趋势图：                │     │
│  📄 Q3财务报告     │  │                                                │     │
│     3天前          │  │  ┌──────────────────────────────┐              │     │
│                    │  │  │    📊 月度销售趋势            │              │     │
│                    │  │  │  ▐█                           │              │     │
│                    │  │  │  ▐█ ▐█                        │              │     │
│                    │  │  │  ▐█ ▐█ ▐█    ▐█               │              │     │
│                    │  │  │  ▐█ ▐█ ▐█ ▐█ ▐█ ▐█            │              │     │
│                    │  │  │  1月 2月 3月 4月 5月 6月       │              │     │
│                    │  │  └──────────────────────────────┘              │     │
│                    │  │                                                │     │
│                    │  │  华东地区销售额最高，占比 38%...               │     │
│                    │  │                                  👍  👎        │     │
│                    │  └─────────────────────────────────────────────────┘     │
│                    │                                                         │
│                    │  ┌─────────────────────────────────────────────────┐     │
│  历史对话 🗑️可删除 │  │                                                │     │
│                    │  │  📎 拖拽或点击上传文件        [发送]           │     │
│                    │  └─────────────────────────────────────────────────┘     │
├────────────────────┴─────────────────────────────────────────────────────────┤
│  Powered by DeepSeek                                                         │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 4.3 界面 2 — 数据看板

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  🤖 ChatBI                                          [对话] [看板]   admin ▼ │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  会话选择: [ 📄 销售数据分析 ▼ ]               文件: sales_2024.xlsx        │
│                                                                              │
│  ┌──────────────────────────┐  ┌──────────────────────────┐                  │
│  │   📊 月度销售趋势        │  │   🥧 地区销售占比         │                  │
│  │                          │  │                          │                  │
│  │  ▐█                      │  │      ╭───╮               │                  │
│  │  ▐█ ▐█                   │  │    ╭─┤38%├─╮             │                  │
│  │  ▐█ ▐█ ▐█    ▐█          │  │    │ ╰───╯ │             │                  │
│  │  ▐█ ▐█ ▐█ ▐█ ▐█ ▐█       │  │    │25% 22%│             │                  │
│  │  1  2  3  4  5  6        │  │    ╰───15%──╯             │                  │
│  └──────────────────────────┘  └──────────────────────────┘                  │
│                                                                              │
│  ┌──────────────────────────┐  ┌──────────────────────────┐                  │
│  │   📈 增长率变化           │  │   📋 数据明细表           │                  │
│  │       ╱╲                 │  │                          │                  │
│  │      ╱  ╲    ╱           │  │  地区  | 销售额 | 占比   │                  │
│  │  ───╱    ╲  ╱            │  │  华东  | 380万  | 38%    │                  │
│  │          ╲╱              │  │  华南  | 250万  | 25%    │                  │
│  │  1  2  3  4  5  6        │  │  华北  | 220万  | 22%    │                  │
│  └──────────────────────────┘  └──────────────────────────┘                  │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 4.4 界面 0 — 登录页

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                                                                              │
│                                                                              │
│                          🤖 ChatBI                                           │
│                     智能数据分析助手                                          │
│                                                                              │
│                   ┌──────────────────────┐                                   │
│                   │  请输入用户名         │                                   │
│                   ├──────────────────────┤                                   │
│                   │  admin               │                                   │
│                   └──────────────────────┘                                   │
│                                                                              │
│                   ┌──────────────────────┐                                   │
│                   │       登  录         │                                   │
│                   └──────────────────────┘                                   │
│                                                                              │
│                     Powered by DeepSeek                                      │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 4.5 设计规范

| 维度 | 规范 |
|------|------|
| **主色调** | 科技蓝 `#1890FF` |
| **背景色** | 浅灰 `#F5F5F5`，侧栏 `#FAFAFA` |
| **圆角** | 卡片 8px，按钮 6px，输入框 6px |
| **字体** | 系统字体栈，正文 14px，标题 16px |
| **间距** | 8px 基础网格，组件间距 16px |
| **图表配色** | ECharts 默认主题，主色 `#5470C6` |

---

## 五、架构设计蓝图

### 5.1 系统架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Vue 3)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ LoginPage│  │ ChatPage │  │Dashboard │  │ ECharts  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                        │ Axios HTTP                         │
└────────────────────────┼────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────┼────────────────────────────────────┐
│                   Backend (FastAPI + PyCore)                 │
│                        │                                    │
│  ┌─────────────────────┼──────────────────────────────┐     │
│  │              API Layer (Routes)                     │     │
│  │  /auth  /conversations  /messages  /upload  /dashboard   │
│  └─────────────────────┼──────────────────────────────┘     │
│                        │                                    │
│  ┌─────────────────────┼──────────────────────────────┐     │
│  │           Service Layer (业务逻辑)                  │     │
│  │  ChatService  FileService  DashboardService        │     │
│  └─────────────────────┼──────────────────────────────┘     │
│                        │                                    │
│  ┌─────────────────────┼──────────────────────────────┐     │
│  │         Plugin Layer (LLM 工具)                    │     │
│  │  DataAnalysisPlugin   ChartGenerationPlugin        │     │
│  └─────────────────────┼──────────────────────────────┘     │
│                        │                                    │
│  ┌─────────────────────┼──────────────────────────────┐     │
│  │        Repository Layer (数据访问)                  │     │
│  │  UserRepo  ConversationRepo  MessageRepo  FileRepo │     │
│  └─────────────────────┼──────────────────────────────┘     │
│                        │                                    │
│  ┌─────────────────────┼──────────────────────────────┐     │
│  │     Infrastructure                                 │     │
│  │  SQLite (aiosqlite)  │  DeepSeek API  │  Disk I/O  │     │
│  └──────────────────────┴────────────────┴────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 核心流程图

#### 5.2.1 用户登录流程

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant F as 前端 Vue
    participant B as 后端 FastAPI
    participant DB as SQLite

    U->>F: 输入用户名 "admin"
    F->>B: POST /api/auth/login {username: "admin"}
    B->>DB: 查询 User(username="admin")
    alt 用户存在
        DB-->>B: 返回 User 记录
    else 用户不存在
        B->>DB: 创建 User(username="admin")
        DB-->>B: 返回新 User 记录
    end
    B-->>F: {user_id, username, token}
    F->>F: 存储 token 到 localStorage
    F-->>U: 跳转到对话页面
```

#### 5.2.2 文件上传与智能分析流程（核心流程）

```mermaid
sequenceDiagram
    participant U as 用户
    participant F as 前端
    participant API as API Layer
    participant FS as FileService
    participant CS as ChatService
    participant LLM as DeepSeek API
    participant DB as SQLite
    participant Disk as 磁盘存储

    U->>F: 上传文件 + 输入问题
    F->>API: POST /api/upload (multipart)
    API->>FS: 校验文件(格式/大小)
    alt 校验失败
        FS-->>API: 返回错误
        API-->>F: 400 错误提示
    else 校验通过
        FS->>Disk: 存储文件(UUID重命名)
        FS->>FS: 解析 Excel/CSV 数据
        FS->>DB: 保存 FileRecord(元数据+数据摘要)
        FS-->>API: 返回 file_id + data_summary
    end

    F->>API: POST /api/conversations/{id}/messages
    Note right of F: {content: "分析销售趋势", file_id: 123}
    API->>CS: 处理消息
    CS->>DB: 保存用户消息
    CS->>DB: 获取文件数据摘要
    CS->>CS: 构建 Prompt(数据摘要 + 用户问题)
    CS->>LLM: 调用 DeepSeek API
    Note right of CS: System Prompt 指导输出格式:<br/>1. Markdown 文本分析<br/>2. ECharts 图表配置 JSON
    LLM-->>CS: 返回分析结果
    CS->>CS: 解析响应(分离文本和图表JSON)
    CS->>DB: 保存 AI 消息(content + chart_data)
    CS-->>API: 返回完整消息
    API-->>F: AI 回复(文本 + 图表配置)
    F->>F: 渲染 Markdown + ECharts 图表
    F-->>U: 展示分析结果
```

#### 5.2.3 数据看板加载流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant F as 前端
    participant API as API Layer
    participant DS as DashboardService
    participant DB as SQLite

    U->>F: 切换到看板页面
    F->>API: GET /api/conversations (获取会话列表)
    API->>DB: 查询用户会话
    DB-->>API: 返回会话列表
    API-->>F: 会话列表

    U->>F: 选择会话
    F->>API: GET /api/dashboard/{conversation_id}
    API->>DS: 获取看板数据
    DS->>DB: 查询该会话所有带 chart_data 的消息
    DS->>DB: 查询关联文件信息
    DS-->>API: {file_info, charts: [...]}
    API-->>F: 看板数据
    F->>F: 渲染 ECharts 图表网格
    F-->>U: 展示数据看板
```

#### 5.2.4 消息评价流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant F as 前端
    participant API as API Layer
    participant DB as SQLite

    U->>F: 点击 👍 或 👎
    F->>API: POST /api/messages/{id}/rating {rating: "up"}
    API->>DB: 查询是否已有评价
    alt 无评价
        API->>DB: 创建 Rating 记录
    else 已有评价
        API->>DB: 更新 Rating 记录
    end
    API-->>F: {success: true}
    F-->>U: 更新按钮高亮状态
```

### 5.3 组件交互说明

#### 5.3.1 后端模块结构与职责

```
backend/
├── config/
│   └── app.toml                  # 应用配置（DeepSeek API Key、数据库路径等）
├── src/
│   ├── main.py                   # 应用入口，组装所有模块
│   ├── config/
│   │   └── settings.py           # 配置类定义 (BaseSettings)
│   ├── api/
│   │   ├── deps.py               # 依赖注入（get_db, get_current_user）
│   │   └── routes/
│   │       ├── auth.py           # 登录路由
│   │       ├── conversation.py   # 会话 CRUD 路由
│   │       ├── message.py        # 消息发送路由
│   │       ├── upload.py         # 文件上传路由
│   │       ├── rating.py         # 评价路由
│   │       └── dashboard.py      # 看板数据路由
│   ├── models/
│   │   ├── auth.py               # 登录请求/响应模型
│   │   ├── conversation.py       # 会话请求/响应模型
│   │   ├── message.py            # 消息请求/响应模型
│   │   ├── file.py               # 文件请求/响应模型
│   │   ├── rating.py             # 评价请求/响应模型
│   │   └── dashboard.py          # 看板响应模型
│   ├── db/
│   │   ├── models.py             # SQLAlchemy ORM 模型（5 张表）
│   │   └── session.py            # 数据库会话管理
│   ├── repositories/
│   │   ├── user.py               # 用户 CRUD
│   │   ├── conversation.py       # 会话 CRUD
│   │   ├── message.py            # 消息 CRUD
│   │   ├── file.py               # 文件记录 CRUD
│   │   └── rating.py             # 评价 CRUD
│   ├── services/
│   │   ├── chat.py               # 聊天业务逻辑（核心：构建 Prompt、调用 LLM）
│   │   ├── file.py               # 文件处理（上传、解析 Excel/CSV）
│   │   └── dashboard.py          # 看板数据聚合
│   └── plugins/
│       ├── data_analysis.py      # 数据分析插件（LLM 工具）
│       └── chart_generation.py   # 图表生成插件（LLM 工具）
└── uploads/                      # 文件存储目录
```

#### 5.3.2 前端模块结构与职责

```
frontend/
├── src/
│   ├── App.vue                   # 根组件
│   ├── main.ts                   # 入口文件
│   ├── router/
│   │   └── index.ts              # 路由配置（登录、对话、看板）
│   ├── stores/
│   │   ├── user.ts               # 用户状态（登录信息、token）
│   │   ├── conversation.ts       # 会话状态（会话列表、当前会话）
│   │   └── message.ts            # 消息状态（消息列表）
│   ├── services/
│   │   └── api.ts                # Axios 封装 + 所有 API 调用函数
│   ├── pages/
│   │   ├── LoginPage.vue         # 登录页面
│   │   ├── ChatPage.vue          # 聊天页面（界面 1 主容器）
│   │   └── DashboardPage.vue     # 数据看板页面（界面 2）
│   ├── components/
│   │   ├── chat/
│   │   │   ├── ChatSidebar.vue   # 左侧历史会话列表
│   │   │   ├── ChatArea.vue      # 中央聊天消息区域
│   │   │   ├── MessageBubble.vue # 单条消息气泡（区分用户/AI）
│   │   │   ├── ChatInput.vue     # 底部输入框 + 文件上传
│   │   │   └── RatingButtons.vue # 点赞/点踩按钮
│   │   ├── dashboard/
│   │   │   ├── ChartCard.vue     # 单个图表卡片
│   │   │   └── ChartGrid.vue     # 图表网格布局
│   │   └── common/
│   │       ├── AppHeader.vue     # 顶部导航栏
│   │       ├── ChartRenderer.vue # ECharts 图表渲染器（通用）
│   │       └── FilePreview.vue   # 文件预览卡片
│   └── utils/
│       ├── markdown.ts           # Markdown 渲染工具
│       └── chart.ts              # 图表配置处理工具
├── package.json
├── vite.config.ts
└── tsconfig.json
```

#### 5.3.3 模块调用关系

```
前端调用链:
  页面(Page) → 状态管理(Store) → API服务(Service) → 后端路由(Route)

后端调用链:
  路由(Route) → 依赖注入(Deps) → 服务(Service) → 仓储(Repository) → 数据库(DB)
                                      ↓
                               插件(Plugin) → DeepSeek API

核心依赖:
  ChatService 依赖 → MessageRepository（消息存取）
                   → FileRepository（文件信息查询）
                   → OpenAIProvider（调用 DeepSeek）
                   → PluginRegistry（数据分析/图表生成工具）

  FileService 依赖 → FileRepository（文件记录存取）
                   → pandas/openpyxl（Excel/CSV 解析）

  DashboardService 依赖 → MessageRepository（查询图表数据）
                        → FileRepository（查询文件信息）
```

### 5.4 技术选型与风险

#### 5.4.1 关键技术选型

| 领域 | 选型 | 理由 |
|------|------|------|
| **后端框架** | FastAPI + PyCore | 异步高性能，已有框架基础 |
| **LLM** | DeepSeek API (via OpenAI 兼容接口) | PyCore 已有 OpenAIProvider 支持 |
| **数据库** | SQLite + aiosqlite | 轻量级，适合 MVP，无需额外部署 |
| **文件解析** | pandas + openpyxl | 成熟稳定，支持 Excel 和 CSV |
| **前端框架** | Vue 3 + TypeScript | 技术栈要求 |
| **状态管理** | Pinia | Vue 3 官方推荐 |
| **HTTP 客户端** | Axios | 主流方案，拦截器机制强大 |
| **图表库** | ECharts 5 | 功能丰富，中文生态好 |
| **Markdown 渲染** | markdown-it | 轻量、可扩展 |
| **UI 组件库** | Element Plus | Vue 3 生态最成熟的组件库 |
| **构建工具** | Vite | 极速开发体验 |

#### 5.4.2 潜在技术风险

| 风险 | 等级 | 影响 | 应对策略 |
|------|------|------|---------|
| **LLM 输出格式不稳定** | 🔴 高 | DeepSeek 可能返回非标准 JSON，导致图表渲染失败 | 1. 精心设计 System Prompt 约束输出格式<br/>2. 后端做 JSON 解析容错<br/>3. 前端对 chart_data 做校验后再渲染 |
| **大文件解析性能** | 🟡 中 | 20MB Excel 可能有几十万行，解析耗时 | 1. 只读取前 N 行（如 1000 行）做摘要<br/>2. 异步解析，避免阻塞请求 |
| **Prompt Token 超限** | 🟡 中 | 数据摘要过长导致 DeepSeek Token 超限 | 1. 控制数据摘要大小（最多 2000 token）<br/>2. 智能截断策略（保留表头 + 统计摘要 + 少量示例行） |
| **SQLite 并发限制** | 🟢 低 | MVP 阶段单用户，影响有限 | V2+ 迁移到 PostgreSQL |
| **文件存储磁盘空间** | 🟢 低 | 大量上传可能占满磁盘 | V2+ 添加存储空间监控和清理策略 |
| **DeepSeek API 不可用** | 🟡 中 | 网络问题或 API 限流导致服务不可用 | 1. 重试机制（已内置于 PyCore OpenAIProvider）<br/>2. 友好的错误提示<br/>3. V2+ 支持多模型容灾 |

#### 5.4.3 Prompt 工程策略

核心 System Prompt 需要引导 DeepSeek 输出结构化格式：

```
你是一个专业的数据分析助手。用户会上传数据文件，你需要：
1. 分析数据内容，给出文字洞察
2. 推荐合适的可视化图表
3. 输出格式要求：
   - 文字分析部分使用 Markdown 格式
   - 图表部分使用如下 JSON 标记输出：
     ```echarts
     {ECharts option JSON}
     ```
   - 可以输出多个图表
4. 图表类型选择原则：
   - 数值对比 → bar（柱状图）
   - 时间趋势 → line（折线图）
   - 占比分布 → pie（饼图）
   - 明细展示 → table（数据表格）
```

---

## 六、项目开发文件结构（完整）

```
ChatBI/
├── .output/
│   └── PRD.md                    # 本文档
├── backend/
│   ├── config/
│   │   └── app.toml
│   ├── src/
│   │   ├── main.py
│   │   ├── config/
│   │   │   └── settings.py
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   └── routes/
│   │   │       ├── auth.py
│   │   │       ├── conversation.py
│   │   │       ├── message.py
│   │   │       ├── upload.py
│   │   │       ├── rating.py
│   │   │       └── dashboard.py
│   │   ├── models/
│   │   │   ├── auth.py
│   │   │   ├── conversation.py
│   │   │   ├── message.py
│   │   │   ├── file.py
│   │   │   ├── rating.py
│   │   │   └── dashboard.py
│   │   ├── db/
│   │   │   ├── models.py
│   │   │   └── session.py
│   │   ├── repositories/
│   │   │   ├── user.py
│   │   │   ├── conversation.py
│   │   │   ├── message.py
│   │   │   ├── file.py
│   │   │   └── rating.py
│   │   ├── services/
│   │   │   ├── chat.py
│   │   │   ├── file.py
│   │   │   └── dashboard.py
│   │   └── plugins/
│   │       ├── data_analysis.py
│   │       └── chart_generation.py
│   ├── uploads/
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.ts
│   │   ├── router/
│   │   │   └── index.ts
│   │   ├── stores/
│   │   │   ├── user.ts
│   │   │   ├── conversation.ts
│   │   │   └── message.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── pages/
│   │   │   ├── LoginPage.vue
│   │   │   ├── ChatPage.vue
│   │   │   └── DashboardPage.vue
│   │   ├── components/
│   │   │   ├── chat/
│   │   │   │   ├── ChatSidebar.vue
│   │   │   │   ├── ChatArea.vue
│   │   │   │   ├── MessageBubble.vue
│   │   │   │   ├── ChatInput.vue
│   │   │   │   └── RatingButtons.vue
│   │   │   ├── dashboard/
│   │   │   │   ├── ChartCard.vue
│   │   │   │   └── ChartGrid.vue
│   │   │   └── common/
│   │   │       ├── AppHeader.vue
│   │   │       ├── ChartRenderer.vue
│   │   │       └── FilePreview.vue
│   │   └── utils/
│   │       ├── markdown.ts
│   │       └── chart.ts
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── docs/
│   ├── PRD.md                    # 正式 PRD（开发模式触发用）
│   └── Process.md                # 开发过程记录
├── pycore/                       # 框架代码（已有，不修改）
└── .cursorrules                  # 开发规则（已有）
```

---

## 七、附录

### 7.1 Python 依赖清单

```
# 基础框架
pydantic>=2.0
fastapi>=0.100.0
uvicorn[standard]>=0.20.0
loguru>=0.7.0

# 数据库
sqlalchemy[asyncio]>=2.0
aiosqlite>=0.19.0

# 文件解析
pandas>=2.0
openpyxl>=3.1.0

# AI
openai>=1.0.0
httpx>=0.24.0

# 认证
python-jose[cryptography]>=3.3.0

# 工具
python-multipart>=0.0.6
```

### 7.2 前端依赖清单

```
# 核心
vue@^3.4
typescript@^5.0
vite@^5.0

# UI 组件
element-plus@^2.5

# 状态管理
pinia@^2.1

# HTTP
axios@^1.6

# 图表
echarts@^5.5
vue-echarts@^6.6

# Markdown
markdown-it@^14.0

# 路由
vue-router@^4.3
```
