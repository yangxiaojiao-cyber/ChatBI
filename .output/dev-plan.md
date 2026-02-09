# ChatBI 开发步骤清单

> **基于 PRD v1.0.0 制定**
> **策略**：按页面逻辑分阶段，每阶段包含前端 + 接口 + 后端，测试通过后进入下一阶段
> **状态标记**：⬜ 待开发 | 🔧 开发中 | ✅ 已完成 | ❌ 阻塞

---

## 阶段 0：项目基础设施搭建

> **目标**：搭建前后端项目骨架、数据库模型、公共配置，为所有页面开发打好地基。
> **此阶段无可测试的界面，完成后直接进入阶段 1。**

### 0.1 后端项目初始化

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 0.1.1 | 创建后端目录结构 | `backend/` 整体目录 | ⬜ |
| 0.1.2 | 编写 `requirements.txt` 依赖清单 | `backend/requirements.txt` | ⬜ |
| 0.1.3 | 编写应用配置类 `AppSettings` | `backend/src/config/settings.py` | ⬜ |
| 0.1.4 | 编写 TOML 配置文件（含 DeepSeek API Key 占位） | `backend/config/app.toml` | ⬜ |
| 0.1.5 | 编写 SQLAlchemy ORM 模型（5 张表：User、Conversation、Message、FileRecord、Rating） | `backend/src/db/models.py` | ⬜ |
| 0.1.6 | 编写数据库会话管理 | `backend/src/db/session.py` | ⬜ |
| 0.1.7 | 编写应用入口 `main.py`（初始化日志、数据库、CORS、健康检查） | `backend/src/main.py` | ⬜ |
| 0.1.8 | 创建 `uploads/` 文件存储目录 | `backend/uploads/` | ⬜ |
| 0.1.9 | 验证后端能正常启动，`/health` 接口返回 200 | — | ⬜ |

### 0.2 前端项目初始化

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 0.2.1 | 使用 Vite 创建 Vue 3 + TypeScript 项目 | `frontend/` 整体目录 | ⬜ |
| 0.2.2 | 安装依赖（Element Plus、Pinia、Axios、ECharts、vue-echarts、markdown-it、vue-router） | `frontend/package.json` | ⬜ |
| 0.2.3 | 配置 Vite 代理（`/api` → 后端 8000 端口） | `frontend/vite.config.ts` | ⬜ |
| 0.2.4 | 配置路由（登录页、对话页、看板页三个路由占位） | `frontend/src/router/index.ts` | ⬜ |
| 0.2.5 | 编写 Axios 封装（baseURL、拦截器、Token 注入） | `frontend/src/services/api.ts` | ⬜ |
| 0.2.6 | 编写根组件 `App.vue` + 入口 `main.ts`（注册 Element Plus、Pinia、Router） | `frontend/src/App.vue`、`main.ts` | ⬜ |
| 0.2.7 | 编写公共组件 `AppHeader.vue`（顶部导航栏：Logo + 对话/看板 Tab + 用户名） | `frontend/src/components/common/AppHeader.vue` | ⬜ |
| 0.2.8 | 验证前端能正常启动，显示空白页面 + 顶部导航栏 | — | ⬜ |

### 0.3 阶段 0 验收

- [ ] 后端 `uvicorn` 启动成功，`GET /health` 返回 `{"status": "healthy"}`
- [ ] 数据库表自动创建成功（5 张表）
- [ ] 前端 `npm run dev` 启动成功，页面显示 AppHeader
- [ ] 前端请求 `/api/health` 通过 Vite 代理正确转发到后端

---

## 阶段 1：登录页（界面 0）

> **目标**：实现简易登录功能，用户输入 `admin` 进入系统，未登录时自动跳转登录页。

### 1.1 接口设计

```
POST /api/auth/login
  请求体: { "username": "admin" }
  成功响应: {
    "success": true,
    "data": {
      "user_id": 1,
      "username": "admin",
      "token": "jwt-token-string"
    }
  }
  失败响应: {
    "success": false,
    "error": "用户名不能为空",
    "error_code": "VALIDATION_ERROR"
  }
```

### 1.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 1.2.1 | 编写 Pydantic 请求/响应模型（LoginRequest、LoginResponse） | `backend/src/models/auth.py` | ⬜ |
| 1.2.2 | 编写 UserRepository（get_by_username、create） | `backend/src/repositories/user.py` | ⬜ |
| 1.2.3 | 编写依赖注入（get_db、get_current_user） | `backend/src/api/deps.py` | ⬜ |
| 1.2.4 | 编写登录路由 `POST /api/auth/login`（查找或创建用户、生成 JWT Token） | `backend/src/api/routes/auth.py` | ⬜ |
| 1.2.5 | 在 `main.py` 注册 auth 路由 | `backend/src/main.py` | ⬜ |
| 1.2.6 | 使用 curl / httpie 测试登录接口 | — | ⬜ |

### 1.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 1.3.1 | 编写用户 Store（登录状态、token、用户信息） | `frontend/src/stores/user.ts` | ⬜ |
| 1.3.2 | 在 `api.ts` 中添加登录 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 1.3.3 | 编写 `LoginPage.vue`（居中卡片、用户名输入框、登录按钮、品牌标识） | `frontend/src/pages/LoginPage.vue` | ⬜ |
| 1.3.4 | 配置路由守卫（未登录跳转登录页，已登录跳转对话页） | `frontend/src/router/index.ts` | ⬜ |
| 1.3.5 | 在 `AppHeader.vue` 中显示当前用户名 + 退出登录 | `frontend/src/components/common/AppHeader.vue` | ⬜ |

### 1.4 阶段 1 验收

- [ ] 输入 `admin` 点击登录 → 成功跳转到对话页（空白占位）
- [ ] 刷新页面后仍保持登录状态（Token 持久化）
- [ ] 未登录直接访问 `/chat` → 自动跳转到 `/login`
- [ ] 点击退出登录 → 清除 Token → 跳转到登录页
- [ ] 顶部导航栏显示用户名 `admin`

---

## 阶段 2：智能对话页（界面 1）

> **目标**：实现完整的对话功能，包括会话管理、文本对话、文件上传分析、图表渲染、消息评价。
> **本阶段是核心，拆分为 4 个子步骤，每个子步骤独立可测。**

### 步骤 2A：会话管理（左侧边栏）

#### 2A.1 接口设计

```
GET    /api/conversations              → 获取会话列表（按 updated_at 倒序）
POST   /api/conversations              → 新建会话（返回空会话）
DELETE /api/conversations/{id}          → 删除会话（级联删除消息和评价）
```

```
GET /api/conversations
  请求头: Authorization: Bearer {token}
  成功响应: {
    "success": true,
    "data": [
      {"id": 1, "title": "销售数据分析", "created_at": "...", "updated_at": "..."},
      {"id": 2, "title": "用户增长统计", "created_at": "...", "updated_at": "..."}
    ]
  }

POST /api/conversations
  请求头: Authorization: Bearer {token}
  成功响应: {
    "success": true,
    "data": {"id": 3, "title": "新对话", "created_at": "...", "updated_at": "..."}
  }

DELETE /api/conversations/{id}
  请求头: Authorization: Bearer {token}
  成功响应: { "success": true, "message": "会话已删除" }
```

#### 2A.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2A.2.1 | 编写 Pydantic 模型（ConversationCreate、ConversationResponse、ConversationListResponse） | `backend/src/models/conversation.py` | ⬜ |
| 2A.2.2 | 编写 ConversationRepository（list_by_user、create、delete、get_by_id） | `backend/src/repositories/conversation.py` | ⬜ |
| 2A.2.3 | 编写会话路由（GET/POST/DELETE） | `backend/src/api/routes/conversation.py` | ⬜ |
| 2A.2.4 | 在 `main.py` 注册会话路由 | `backend/src/main.py` | ⬜ |
| 2A.2.5 | 测试会话 CRUD 接口 | — | ⬜ |

#### 2A.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2A.3.1 | 编写会话 Store（会话列表、当前选中会话、CRUD 操作） | `frontend/src/stores/conversation.ts` | ⬜ |
| 2A.3.2 | 在 `api.ts` 中添加会话相关 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 2A.3.3 | 编写 `ChatSidebar.vue`（新建对话按钮、会话列表、删除按钮、选中高亮） | `frontend/src/components/chat/ChatSidebar.vue` | ⬜ |
| 2A.3.4 | 编写 `ChatPage.vue`（左侧 Sidebar + 右侧聊天区域占位布局） | `frontend/src/pages/ChatPage.vue` | ⬜ |

#### 2A.4 步骤 2A 验收

- [ ] 点击"新建对话" → 列表中出现新会话
- [ ] 点击会话名称 → 高亮选中（右侧暂为空白占位）
- [ ] 点击删除按钮 → 确认后删除会话
- [ ] 刷新页面 → 会话列表保持不变
- [ ] 会话按更新时间倒序排列

---

### 步骤 2B：基础文本对话（聊天区域）

#### 2B.1 接口设计

```
GET  /api/conversations/{id}/messages   → 获取会话消息历史
POST /api/conversations/{id}/messages   → 发送消息并获取 AI 回复
```

```
GET /api/conversations/{id}/messages
  成功响应: {
    "success": true,
    "data": [
      {"id": 1, "role": "user", "content": "你好", "chart_data": null, "created_at": "..."},
      {"id": 2, "role": "assistant", "content": "你好！有什么可以帮你？", "chart_data": null, "created_at": "..."}
    ]
  }

POST /api/conversations/{id}/messages
  请求体: { "content": "你好", "file_id": null }
  成功响应: {
    "success": true,
    "data": {
      "user_message": {"id": 1, "role": "user", "content": "你好", ...},
      "assistant_message": {"id": 2, "role": "assistant", "content": "你好！...", "chart_data": null, ...}
    }
  }
```

#### 2B.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2B.2.1 | 编写 Pydantic 模型（MessageCreate、MessageResponse） | `backend/src/models/message.py` | ⬜ |
| 2B.2.2 | 编写 MessageRepository（list_by_conversation、create） | `backend/src/repositories/message.py` | ⬜ |
| 2B.2.3 | 编写 ChatService 基础版（构建 Prompt、调用 DeepSeek、解析响应） | `backend/src/services/chat.py` | ⬜ |
| 2B.2.4 | 配置 DeepSeek LLM Provider（OpenAIProvider + LLMConfig） | `backend/src/services/chat.py` | ⬜ |
| 2B.2.5 | 编写消息路由（GET 消息历史 + POST 发送消息） | `backend/src/api/routes/message.py` | ⬜ |
| 2B.2.6 | 在 `main.py` 注册消息路由 | `backend/src/main.py` | ⬜ |
| 2B.2.7 | 会话标题自动更新逻辑（取首条用户消息前 20 字符） | `backend/src/services/chat.py` | ⬜ |
| 2B.2.8 | 测试文本对话接口（纯文本问答，不涉及文件） | — | ⬜ |

#### 2B.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2B.3.1 | 编写消息 Store（消息列表、发送消息、加载历史） | `frontend/src/stores/message.ts` | ⬜ |
| 2B.3.2 | 在 `api.ts` 中添加消息相关 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 2B.3.3 | 编写 Markdown 渲染工具（markdown-it 初始化、自定义规则） | `frontend/src/utils/markdown.ts` | ⬜ |
| 2B.3.4 | 编写 `MessageBubble.vue`（区分 user/assistant 样式、Markdown 渲染、时间戳） | `frontend/src/components/chat/MessageBubble.vue` | ⬜ |
| 2B.3.5 | 编写 `ChatInput.vue` 基础版（文本输入框 + 发送按钮，暂不含文件上传） | `frontend/src/components/chat/ChatInput.vue` | ⬜ |
| 2B.3.6 | 编写 `ChatArea.vue`（消息列表渲染 + 自动滚动到底部 + 空状态提示） | `frontend/src/components/chat/ChatArea.vue` | ⬜ |
| 2B.3.7 | 完善 `ChatPage.vue`（集成 Sidebar + ChatArea + ChatInput） | `frontend/src/pages/ChatPage.vue` | ⬜ |
| 2B.3.8 | 发送消息时的 Loading 状态（显示"AI 正在思考..."） | `frontend/src/components/chat/ChatArea.vue` | ⬜ |

#### 2B.4 步骤 2B 验收

- [ ] 选中会话后，在输入框输入文字 → 点击发送 → 显示用户消息气泡
- [ ] 等待片刻 → 显示 AI 回复气泡（Markdown 格式正确渲染）
- [ ] 发送中显示 Loading 状态
- [ ] 切换到其他会话 → 加载该会话的历史消息
- [ ] 新建对话后发送第一条消息 → 左侧会话标题自动更新
- [ ] 消息列表自动滚动到最新消息

---

### 步骤 2C：文件上传与智能分析（核心功能）

#### 2C.1 接口设计

```
POST /api/upload
  请求体: multipart/form-data { file: <binary>, conversation_id: 1 }
  校验: 格式仅 xlsx/xls/csv，大小 ≤ 20MB
  成功响应: {
    "success": true,
    "data": {
      "file_id": 1,
      "original_name": "sales_2024.xlsx",
      "file_size": 2400000,
      "file_type": "xlsx",
      "data_summary": {
        "row_count": 1200,
        "columns": ["日期", "地区", "产品", "销售额", "数量"],
        "column_types": {"日期": "datetime", "地区": "string", ...},
        "sample_data": [["2024-01", "华东", "产品A", 12500, 50], ...],
        "statistics": {"销售额": {"min": 100, "max": 50000, "mean": 4833}}
      }
    }
  }
  失败响应（格式错误）: {
    "success": false,
    "error": "不支持的文件格式，仅支持 xlsx、xls、csv",
    "error_code": "VALIDATION_ERROR"
  }
  失败响应（超大小）: {
    "success": false,
    "error": "文件大小超过 20MB 限制",
    "error_code": "VALIDATION_ERROR"
  }
```

#### 2C.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2C.2.1 | 编写 Pydantic 模型（FileUploadResponse、DataSummary） | `backend/src/models/file.py` | ⬜ |
| 2C.2.2 | 编写 FileRepository（create、get_by_id、get_by_conversation） | `backend/src/repositories/file.py` | ⬜ |
| 2C.2.3 | 编写 FileService（文件校验、存储到磁盘、解析 Excel/CSV、生成数据摘要） | `backend/src/services/file.py` | ⬜ |
| 2C.2.4 | 编写文件上传路由 `POST /api/upload` | `backend/src/api/routes/upload.py` | ⬜ |
| 2C.2.5 | 升级 ChatService（当消息携带 file_id 时，将数据摘要注入 Prompt） | `backend/src/services/chat.py` | ⬜ |
| 2C.2.6 | 编写数据分析 System Prompt（指导 DeepSeek 输出 Markdown + ECharts JSON） | `backend/src/services/chat.py` | ⬜ |
| 2C.2.7 | 编写响应解析器（从 LLM 输出中分离文本和 ```echarts JSON``` 代码块） | `backend/src/services/chat.py` | ⬜ |
| 2C.2.8 | 在 `main.py` 注册文件上传路由 | `backend/src/main.py` | ⬜ |
| 2C.2.9 | 测试文件上传接口（不同格式、超大文件、正常文件） | — | ⬜ |
| 2C.2.10 | 测试文件分析完整流程（上传文件 + 发送带 file_id 的消息 → 获取图表数据） | — | ⬜ |

#### 2C.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2C.3.1 | 在 `api.ts` 中添加文件上传 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 2C.3.2 | 升级 `ChatInput.vue`（添加文件上传按钮、拖拽上传区域、文件预览、上传进度） | `frontend/src/components/chat/ChatInput.vue` | ⬜ |
| 2C.3.3 | 编写 `FilePreview.vue`（文件名、大小、类型图标、移除按钮） | `frontend/src/components/common/FilePreview.vue` | ⬜ |
| 2C.3.4 | 编写图表配置处理工具（解析 chart_data JSON、校验、默认值） | `frontend/src/utils/chart.ts` | ⬜ |
| 2C.3.5 | 编写 `ChartRenderer.vue`（通用 ECharts 渲染组件，接收 option JSON） | `frontend/src/components/common/ChartRenderer.vue` | ⬜ |
| 2C.3.6 | 升级 `MessageBubble.vue`（支持渲染内嵌图表 + 文件附件标识） | `frontend/src/components/chat/MessageBubble.vue` | ⬜ |
| 2C.3.7 | 升级 Markdown 渲染工具（识别 ```echarts 代码块并替换为图表组件占位） | `frontend/src/utils/markdown.ts` | ⬜ |

#### 2C.4 步骤 2C 验收

- [ ] 在输入框区域拖拽/点击上传 Excel 文件 → 显示文件预览卡片
- [ ] 上传非法格式文件（如 .pdf）→ 显示格式错误提示
- [ ] 上传超过 20MB 文件 → 显示大小超限提示
- [ ] 上传合法 Excel + 输入"帮我分析这个数据" → AI 返回文字分析 + 图表
- [ ] 图表正确渲染在消息气泡内（柱状图/折线图/饼图）
- [ ] 上传 CSV 文件 → 同样能正常分析和生成图表
- [ ] 多轮追问："按地区拆分" → AI 基于原数据生成新的分析和图表

---

### 步骤 2D：消息评价

#### 2D.1 接口设计

```
POST /api/messages/{id}/rating
  请求体: { "rating": "up" }   // "up" 或 "down"
  成功响应（新建评价）: {
    "success": true,
    "data": {"message_id": 2, "rating": "up"},
    "message": "评价成功"
  }
  成功响应（更新评价）: {
    "success": true,
    "data": {"message_id": 2, "rating": "down"},
    "message": "评价已更新"
  }
```

#### 2D.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2D.2.1 | 编写 Pydantic 模型（RatingRequest、RatingResponse） | `backend/src/models/rating.py` | ⬜ |
| 2D.2.2 | 编写 RatingRepository（create_or_update、get_by_message） | `backend/src/repositories/rating.py` | ⬜ |
| 2D.2.3 | 编写评价路由 `POST /api/messages/{id}/rating` | `backend/src/api/routes/rating.py` | ⬜ |
| 2D.2.4 | 在消息查询中附带评价状态（MessageResponse 增加 rating 字段） | `backend/src/models/message.py`、`backend/src/repositories/message.py` | ⬜ |
| 2D.2.5 | 在 `main.py` 注册评价路由 | `backend/src/main.py` | ⬜ |
| 2D.2.6 | 测试评价接口（新建、更新、查询） | — | ⬜ |

#### 2D.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 2D.3.1 | 在 `api.ts` 中添加评价 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 2D.3.2 | 编写 `RatingButtons.vue`（👍 👎 按钮、选中高亮、切换逻辑） | `frontend/src/components/chat/RatingButtons.vue` | ⬜ |
| 2D.3.3 | 在 `MessageBubble.vue` 中集成 RatingButtons（仅 assistant 消息显示） | `frontend/src/components/chat/MessageBubble.vue` | ⬜ |

#### 2D.4 步骤 2D 验收

- [ ] AI 回复消息下方显示 👍 👎 按钮
- [ ] 用户消息不显示评价按钮
- [ ] 点击 👍 → 按钮高亮，再点击 👎 → 切换为 👎 高亮
- [ ] 刷新页面 → 评价状态保持不变
- [ ] 切换会话再切回 → 评价状态正确显示

---

### 阶段 2 整体验收

> **在所有 4 个子步骤通过后，进行完整流程验收**

- [ ] **完整流程**：登录 → 新建对话 → 上传 Excel → AI 生成图表 → 多轮追问 → 评价回复
- [ ] **会话切换**：创建多个会话 → 自由切换 → 每个会话独立
- [ ] **历史持久化**：刷新页面 → 所有会话、消息、评价保持不变
- [ ] **错误处理**：网络异常、文件格式错误等场景有友好提示
- [ ] **界面美观**：布局合理、配色一致、交互流畅

---

## 阶段 3：数据看板页（界面 2）

> **目标**：实现数据看板页面，展示指定会话中所有 AI 生成的图表集合。
> **前置条件**：阶段 2 通过验收（需要有带图表的对话数据）。

### 3.1 接口设计

```
GET /api/conversations                    → 复用阶段 2A 已有接口
GET /api/dashboard/{conversation_id}      → 获取看板数据

GET /api/dashboard/{conversation_id}
  请求头: Authorization: Bearer {token}
  成功响应: {
    "success": true,
    "data": {
      "conversation": {"id": 1, "title": "销售数据分析"},
      "file_info": {
        "original_name": "sales_2024.xlsx",
        "file_size": 2400000,
        "row_count": 1200,
        "columns": ["日期", "地区", "产品", "销售额", "数量"]
      },
      "charts": [
        {
          "message_id": 2,
          "title": "月度销售趋势",
          "chart_data": { /* ECharts option JSON */ },
          "created_at": "..."
        },
        {
          "message_id": 4,
          "title": "地区销售占比",
          "chart_data": { /* ECharts option JSON */ },
          "created_at": "..."
        }
      ]
    }
  }
  无图表响应: {
    "success": true,
    "data": {
      "conversation": {"id": 1, "title": "新对话"},
      "file_info": null,
      "charts": []
    }
  }
```

### 3.2 后端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 3.2.1 | 编写 Pydantic 模型（DashboardResponse、ChartItem、FileInfo） | `backend/src/models/dashboard.py` | ⬜ |
| 3.2.2 | 编写 DashboardService（聚合会话图表数据 + 文件信息） | `backend/src/services/dashboard.py` | ⬜ |
| 3.2.3 | 编写看板路由 `GET /api/dashboard/{conversation_id}` | `backend/src/api/routes/dashboard.py` | ⬜ |
| 3.2.4 | 在 `main.py` 注册看板路由 | `backend/src/main.py` | ⬜ |
| 3.2.5 | 测试看板接口（有图表的会话、无图表的会话、不存在的会话） | — | ⬜ |

### 3.3 前端开发

| # | 任务 | 涉及文件 | 状态 |
|---|------|---------|------|
| 3.3.1 | 在 `api.ts` 中添加看板 API 函数 | `frontend/src/services/api.ts` | ⬜ |
| 3.3.2 | 编写 `ChartCard.vue`（单个图表卡片：标题 + ECharts 图表 + 生成时间） | `frontend/src/components/dashboard/ChartCard.vue` | ⬜ |
| 3.3.3 | 编写 `ChartGrid.vue`（图表网格布局：响应式 2 列排列） | `frontend/src/components/dashboard/ChartGrid.vue` | ⬜ |
| 3.3.4 | 编写 `DashboardPage.vue`（会话选择下拉框 + 文件信息栏 + 图表网格 + 空状态） | `frontend/src/pages/DashboardPage.vue` | ⬜ |
| 3.3.5 | 在顶部导航栏"看板" Tab 链接到看板页面 | `frontend/src/components/common/AppHeader.vue` | ⬜ |

### 3.4 阶段 3 验收

- [ ] 点击顶部"看板" Tab → 跳转到数据看板页
- [ ] 看板页显示会话选择下拉框，列出所有会话
- [ ] 选择有图表的会话 → 显示文件信息 + 图表卡片网格
- [ ] 图表正确渲染（柱状图、折线图、饼图等）
- [ ] 选择无图表的会话 → 显示"暂无分析数据"空状态
- [ ] 图表卡片自适应排列（宽屏 2 列，窄屏 1 列）
- [ ] 点击"对话" Tab → 返回聊天页面，状态保持

---

## 阶段 4：全局集成与收尾

> **目标**：端到端完整测试、UI 打磨、错误处理完善。

### 4.1 全局功能验证

| # | 任务 | 状态 |
|---|------|------|
| 4.1.1 | 端到端完整流程测试：登录 → 新建对话 → 上传文件 → AI 分析 → 查看看板 | ⬜ |
| 4.1.2 | 多会话切换测试：创建 3+ 个会话，各含不同文件，验证数据隔离 | ⬜ |
| 4.1.3 | 页面间导航测试：对话 ↔ 看板自由切换，状态不丢失 | ⬜ |
| 4.1.4 | 异常场景测试：后端关闭时前端提示、DeepSeek API 超时处理 | ⬜ |

### 4.2 UI 打磨

| # | 任务 | 状态 |
|---|------|------|
| 4.2.1 | 全局样式统一检查（配色、间距、圆角按设计规范） | ⬜ |
| 4.2.2 | 响应式适配（最小宽度 1024px） | ⬜ |
| 4.2.3 | Loading 状态统一（按钮 loading、页面骨架屏、AI 思考中动画） | ⬜ |
| 4.2.4 | 错误提示统一（使用 Element Plus Message/Notification） | ⬜ |
| 4.2.5 | 空状态设计（无会话、无消息、无图表的友好提示） | ⬜ |

### 4.3 收尾

| # | 任务 | 状态 |
|---|------|------|
| 4.3.1 | 编写 README.md（项目说明、启动方法、配置说明） | ⬜ |
| 4.3.2 | 检查 `app.toml` 配置项完整性，标注必填项 | ⬜ |
| 4.3.3 | 更新 CHANGELOG.md | ⬜ |

### 4.4 阶段 4 验收（最终验收）

- [ ] 所有功能正常工作，无 console 报错
- [ ] UI 美观、交互流畅
- [ ] 配置说明清晰，新用户能在 5 分钟内启动项目
- [ ] DeepSeek API Key 配置后，完整功能可用

---

## 开发节奏总结

```
阶段 0 (基础设施)     ──→  无需用户测试，直接进入阶段 1
      │
阶段 1 (登录页)       ──→  用户验收 ✓ ──→ 进入阶段 2
      │
阶段 2A (会话管理)    ──→  用户验收 ✓ ──→ 进入 2B
阶段 2B (文本对话)    ──→  用户验收 ✓ ──→ 进入 2C
阶段 2C (文件分析)    ──→  用户验收 ✓ ──→ 进入 2D
阶段 2D (消息评价)    ──→  用户验收 ✓ ──→ 阶段 2 整体验收
      │
阶段 3 (数据看板)     ──→  用户验收 ✓ ──→ 进入阶段 4
      │
阶段 4 (集成收尾)     ──→  最终验收 ✓ ──→ 🎉 项目交付
```

**总计**：4 个阶段，7 个用户验收节点，约 80 个开发任务。
