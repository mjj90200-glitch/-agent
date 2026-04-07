# AI 定时任务 Agent 系统 - Docker 部署指南

## 快速开始

### 1. 准备工作

确保你的服务器上已安装 Docker 和 Docker Compose：

```bash
# 检查 Docker 版本
docker --version
docker compose version
```

### 2. 配置环境变量

复制环境变量模板并修改配置：

```bash
cp .env.docker .env
```

编辑 `.env` 文件，**务必修改以下配置**：

```bash
# 数据库密码（重要：请修改为强密码）
DB_PASSWORD=YourSecurePassword2026!

# DashScope API Key（替换为你的有效密钥）
DASHSCOPE_API_KEY=sk-your-actual-api-key-here

# 服务器端口
SERVER_PORT=3000
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker compose up -d --build

# 查看日志
docker compose logs -f

# 检查服务状态
docker compose ps
```

### 4. 访问应用

- 前端页面：http://your-server-ip:3000/
- API 文档：http://your-server-ip:3000/docs
- 健康检查：http://your-server-ip:3000/api/health

## 常用命令

```bash
# 查看服务日志
docker compose logs -f app
docker compose logs -f mysql

# 重启服务
docker compose restart

# 停止服务
docker compose down

# 停止服务并删除数据卷（慎用！）
docker compose down -v

# 重新构建镜像
docker compose build --no-cache

# 进入应用容器
docker compose exec app bash

# 进入 MySQL 容器
docker compose exec mysql bash
```

## 数据库初始化

首次启动时，MySQL 会自动创建数据库。如需手动初始化：

```bash
# 进入 MySQL 容器
docker compose exec mysql mysql -u root -p

# 在 MySQL 中执行
USE agent_system;
SHOW TABLES;
```

## 故障排查

### 应用启动失败

```bash
# 查看详细日志
docker compose logs app

# 检查健康状态
docker compose ps
```

### 数据库连接失败

1. 检查 MySQL 是否启动成功：`docker compose logs mysql`
2. 确认 `.env` 中的密码配置正确
3. 等待 MySQL 完成初始化（约 30 秒）

### API Key 无效

1. 检查 `.env` 中 `DASHSCOPE_API_KEY` 配置
2. 访问 https://dashscope.console.aliyun.com/apiKey 获取新密钥
3. 重启应用：`docker compose restart app`

## 安全建议

1. **修改默认密码**：务必修改 `.env` 中的 `DB_PASSWORD`
2. **防火墙配置**：仅开放必要端口（3000）
3. **HTTPS**：生产环境建议使用 Nginx 反向代理配置 HTTPS
4. **API Key 保护**：不要将 `.env` 文件提交到 Git

## 备份与恢复

### 备份 MySQL 数据

```bash
docker compose exec mysql mysqldump -u root -p$DB_PASSWORD agent_system > backup.sql
```

### 恢复 MySQL 数据

```bash
docker compose exec -T mysql mysql -u root -p$DB_PASSWORD agent_system < backup.sql
```

## 更新部署

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker compose up -d --build
```

## 系统要求

- Docker 20.10+
- Docker Compose 2.0+
- 内存：至少 2GB
- 磁盘：至少 10GB 可用空间
