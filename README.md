# AI 定时任务 Agent 系统 - Cyberpunk Edition

一个赛博朋克风格的全栈 AI 定时任务系统，支持多角色人格的二次元监督 Agent。

## 功能特性

- ⏰ **定时任务** - 设置倒计时，在指定时间触发 AI 响应
- 🎭 **多角色支持** - 玛奇玛、约尔、蕾姆等多种角色人格
- 🔄 **实时推送** - WebSocket 实时更新任务状态
- 💻 **赛博朋克界面** - 玻璃拟态、霓虹灯效、终端风格
- 🚀 **异步架构** - FastAPI + SQLAlchemy 异步数据库

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy (异步) |
| 数据库 | MySQL 8.0 (aiomysql) |
| AI | DashScope (qwen-plus) |
| 实时 | WebSocket |
| 前端 | 原生 HTML5 + Tailwind CSS |

## 快速开始

### 1. 环境要求

- Python 3.10+
- MySQL 8.0
- 虚拟环境

### 2. 安装依赖

```bash
# 进入项目目录
cd scheduled-agent

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Unix:
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
# MySQL 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password    # 修改为你的密码
DB_NAME=agent_system

# DashScope API 配置
# 获取 API Key: https://dashscope.console.aliyun.com/apiKey
DASHSCOPE_API_KEY=sk-xxx     # 请替换为你的有效 API Key
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen-turbo
```

**重要：** 请确保使用有效的 DashScope API Key，否则 AI 功能将无法正常工作。

### 4. 创建数据库

```sql
CREATE DATABASE agent_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. 运行测试

```bash
# 数据库连接测试
.venv/Scripts/python tests/test_db.py

# API 连接测试
.venv/Scripts/python tests/test_api.py

# 完整自检
.venv/Scripts/python test_startup.py
```

### 6. 启动服务

```bash
# 方式 1: 使用启动脚本
python run.py

# 方式 2: 直接使用 uvicorn
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

访问 http://127.0.0.1:8000/ 查看前端界面

## 项目结构

```
scheduled-agent/
├── .venv/                  # 虚拟环境
├── .env                    # 环境变量配置
├── .env.example            # 环境变量示例
├── requirements.txt        # Python 依赖
├── run.py                  # 启动脚本
├── main.py                 # FastAPI 主应用
├── database.py             # 数据库连接模块
├── models.py               # SQLAlchemy 模型
├── agent_logic.py          # AI 逻辑模块
├── scheduler.py            # 定时任务调度器
├── test_startup.py         # 系统自检脚本
├── static/
│   └── index.html          # 前端页面
└── tests/
    ├── __init__.py
    ├── test_db.py          # 数据库测试
    └── test_api.py         # API 测试
```

## API 接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 前端页面 |
| `/api/health` | GET | 健康检查 |
| `/api/tasks` | GET | 获取任务列表 |
| `/api/tasks` | POST | 创建新任务 |
| `/api/tasks/{id}` | DELETE | 删除任务 |
| `/ws/tasks` | WebSocket | 实时消息推送 |

## WebSocket 消息格式

### 服务器 → 客户端

```json
{
  "type": "task_created",
  "task": {
    "id": 1,
    "content": "任务内容",
    "role": "Makima",
    "status": "pending",
    "target_time": "2026-04-06T15:00:00"
  }
}
```

消息类型：
- `task_created` - 任务已创建
- `task_started` - 任务开始执行
- `ai_thinking` - AI 正在思考
- `ai_response` - 收到 AI 回复
- `task_deleted` - 任务已删除

## 角色列表

| 角色 | 描述 |
|------|------|
| Makima (玛奇玛) | 冷静、优雅、掌控欲强 |
| Yor (约尔) | 天然呆、温柔、有点笨拙 |
| Rem (蕾姆) | 忠诚、温柔、有点傲娇 |
| Elsa (艾尔莎) | 病娇、优雅、喜欢内脏 |
| Makoto (真琴) | 温柔、亲切、大哥哥 |

## 故障排查

### 数据库连接失败 (1045 错误)

```
sqlalchemy.exc.OperationalError: (1045, "Access denied for user 'root'@'localhost'")
```

解决方法：
1. 检查 `.env` 文件中的 `DB_PASSWORD` 是否正确
2. 确保没有多余的空格
3. 确认 MySQL 服务正在运行

### API 连接失败

```
[错误] API 请求失败：401
```

解决方法：
1. 检查 `DASHSCOPE_API_KEY` 配置
2. 确认 API Key 有效且未过期
3. 检查网络连接

## 常见问题

**Q: 如何添加新角色？**

编辑 `agent_logic.py` 中的 `ROLE_PERSONAS` 字典，添加新的人格定义。

**Q: 如何修改倒计时默认值？**

在前端 `index.html` 中修改 `currentDelay` 变量的初始值。

**Q: WebSocket 连接不上？**

检查防火墙设置，确保端口 8000 已开放。

## License

MIT
