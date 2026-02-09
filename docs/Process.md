# ChatBI 开发过程记录

## 2026-02-08 v1.0.0 初始开发

### 产品设计阶段
- 完成产品路线图：核心目标、用户画像、MVP 功能列表、V2+ 规划
- 完成 3 套 UI 原型设计，最终选定方案 A「经典对话」
- 完成架构设计蓝图：系统架构图、4 个核心流程序列图、技术选型与风险分析
- PRD 文档存档于 `.output/PRD.md` 和 `docs/PRD.md`

### 开发阶段
- 按页面分阶段开发策略（dev-plan.md）
- 阶段 0：后端基础设施（配置、数据库、日志）+ 前端脚手架（Vue 3 + TypeScript + Element Plus）
- 阶段 1：登录页（简易用户名登录，JWT Token）
- 阶段 2A：会话管理（CRUD、左侧边栏）
- 阶段 2B：基础文本对话（DeepSeek LLM 集成、Markdown 渲染）
- 阶段 2C：文件上传与智能分析（Excel/CSV 解析、ECharts 图表生成）
- 阶段 2D：消息评价（点赞/点踩）
- 阶段 3：数据看板页（图表聚合展示）
- 阶段 4：全局集成与收尾

### 关键技术决策
1. **不使用 Plugin 层**：MVP 阶段 LLM 不需要 function calling，ChatService 直接调用 OpenAIProvider
2. **图表渲染方案**：LLM 输出 ```echarts 代码块 → 后端提取 JSON 存为 chart_data → 前端解析并用 ECharts 渲染
3. **文件存储**：磁盘存文件 + SQLite 存元数据，简单高效
4. **数据摘要策略**：仅读取前 1000 行，生成字段类型 + 统计信息 + 示例数据，控制 Prompt Token
