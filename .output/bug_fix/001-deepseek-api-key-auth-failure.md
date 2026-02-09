# BUG-001: DeepSeek API Key 认证失败

## 用户原话
> 错误: [LLM_ERROR] Error code: 401 - {'error': {'message': 'Authentication Fails, Your api key: ****5617 is invalid', 'type': 'authentication_error', 'param': None, 'code': 'invalid_request_error'}} - {'integration': 'llm', 'provider': 'openai', 'model': 'deepseek-chat'}
> 聊天对话框报错，请帮我解决一下

## 问题分析

### 错误类型
HTTP 401 Authentication Error — DeepSeek API Key 认证失败

### 根本原因
配置文件 `backend/config/app.toml` 中的 `deepseek_api_key` 值 (`ysk-ca1ea3149fd442f080c2231acde15617`) 不是有效的 DeepSeek API Key：
- DeepSeek 官方 API Key 通常以 `sk-` 开头
- 当前 Key 以 `ysk-` 开头，可能为其他平台的 Key 或已过期

### 附带问题
- `deepseek_base_url` 配置为 `https://api.deepseek.com`，缺少 `/v1` 路径后缀
- LLM 调用失败时，前端展示的错误信息包含原始技术堆栈，用户体验差

## 修复方案

### 1. 改进 LLM 错误处理 (`backend/src/services/chat.py`)
- 针对 401 认证错误：展示明确的 API Key 配置指引
- 针对 429 频率限制：提示稍后重试
- 针对 timeout 超时：提示服务响应慢
- 针对余额不足：提示检查账户余额
- 其他错误：展示简化的错误详情

### 2. 修正 base_url 配置
- `backend/config/app.toml`: `https://api.deepseek.com` → `https://api.deepseek.com/v1`
- `backend/src/config/settings.py`: 默认值同步修改

### 3. 用户操作（需用户手动执行）
替换 `backend/config/app.toml` 中的 `deepseek_api_key` 为有效的 Key

## 修改的文件
| 文件 | 修改内容 |
|------|---------|
| `backend/src/services/chat.py` | 改进 LLM 错误处理，分类展示友好错误提示 |
| `backend/config/app.toml` | 修正 base_url 为 `/v1` 后缀，添加 Key 格式说明 |
| `backend/src/config/settings.py` | 同步更新 base_url 默认值 |

## 状态
- [x] 代码修复已完成
- [ ] 等待用户更换有效的 DeepSeek API Key
