"""
FastAPI 主应用
包含 REST API 和 WebSocket 接口
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import List, Optional
import asyncio
import json

from database import get_db, init_db, verify_db_connection, async_session_maker
from models import Task
from agent_logic import generate_response, verify_api_connection
from scheduler import scheduler

app = FastAPI(
    title="AI 定时任务 Agent 系统",
    description="赛博朋克风格的定时任务 AI 响应系统",
    version="1.0.0"
)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")

# WebSocket 连接管理器
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WebSocket] 新连接，当前连接数：{len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"[WebSocket] 连接断开，当前连接数：{len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """广播消息给所有连接的客户端"""
        data = json.dumps(message)
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(data)
            except Exception as e:
                print(f"[WebSocket] 发送失败：{e}")
                disconnected.append(connection)
        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn)

    async def send_to(self, websocket: WebSocket, message: dict):
        """发送消息给指定客户端"""
        data = json.dumps(message)
        await websocket.send_text(data)


manager = ConnectionManager()


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    print("[启动] 正在初始化系统...")

    # 验证数据库连接
    db_ok = await verify_db_connection()
    if db_ok:
        print("[启动] 数据库连接正常 [OK]")
        await init_db()
        print("[启动] 数据库表已创建 [OK]")
    else:
        print("[启动] 数据库连接失败 [FAIL]")

    # 验证 API 连接
    api_ok = await verify_api_connection()
    if api_ok:
        print("[启动] AI API 连接正常 [OK]")
    else:
        print("[启动] AI API 连接失败 [FAIL]")

    # 启动任务调度器
    scheduler.start()
    print("[启动] 任务调度器已启动 [OK]")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时清理"""
    scheduler.stop()
    print("[关闭] 任务调度器已停止")


@app.get("/", response_class=HTMLResponse)
async def root():
    """返回前端页面 - 禁用缓存"""
    from fastapi.responses import HTMLResponse

    with open("static/index.html", "r", encoding="utf-8") as f:
        content = f.read()

    return HTMLResponse(
        content=content,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    db_ok = await verify_db_connection()
    api_ok = await verify_api_connection()
    return {
        "status": "ok" if db_ok and api_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "ai_api": "connected" if api_ok else "disconnected"
    }


@app.get("/api/tasks", response_model=List[dict])
async def get_tasks(db: AsyncSession = Depends(get_db)):
    """获取所有任务"""
    result = await db.execute(select(Task).order_by(Task.created_at.desc()))
    tasks = result.scalars().all()
    return [
        {
            "id": t.id,
            "content": t.content,
            "role": t.role,
            "status": t.status,
            "target_time": t.target_time.isoformat() if t.target_time else None,
            "ai_response": t.ai_response,
            "created_at": t.created_at.isoformat() if t.created_at else None
        }
        for t in tasks
    ]


@app.post("/api/tasks", response_model=dict)
async def create_task(
    task_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """创建新任务"""
    content = task_data.get("content", "")
    role = task_data.get("role", "Makima")
    delay_seconds = task_data.get("delay_seconds", 60)

    # 调试日志：打印接收到的参数
    print(f"[DEBUG] create_task - content: {content[:20]}..., role: {role}, delay: {delay_seconds}")

    if not content:
        raise HTTPException(status_code=400, detail="任务内容不能为空")

    # 计算目标时间
    target_time = datetime.now() + timedelta(seconds=delay_seconds)

    # 创建任务记录
    task = Task(
        content=content,
        role=role,
        status="pending",
        target_time=target_time
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    # 添加到调度器 - 不需要传递参数，task_id 会通过 scheduler 的内部机制传递
    scheduler.add_task(
        task_id=task.id,
        trigger_time=target_time,
        callback=execute_task,
        callback_args=()
    )

    # 通知客户端
    await manager.broadcast({
        "type": "task_created",
        "task": {
            "id": task.id,
            "content": task.content,
            "role": task.role,
            "status": task.status,
            "target_time": target_time.isoformat(),
            "delay_seconds": delay_seconds
        }
    })

    return {
        "id": task.id,
        "content": task.content,
        "role": task.role,
        "status": task.status,
        "target_time": target_time.isoformat()
    }


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """删除任务"""
    task = await db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 从调度器移除
    scheduler.remove_task(task_id)

    # 删除数据库记录
    await db.delete(task)
    await db.commit()

    await manager.broadcast({
        "type": "task_deleted",
        "task_id": task_id
    })

    return {"message": "任务已删除"}


async def execute_task(task_id: int):
    """执行定时任务"""
    print(f"[任务执行] >>> 开始执行任务 {task_id}")

    # 获取新的数据库会话
    async with async_session_maker() as db:
        try:
            # 通知客户端任务开始
            await manager.broadcast({
                "type": "task_started",
                "task_id": task_id,
                "message": "任务已开始执行"
            })

            # 更新任务状态
            task = await db.get(Task, task_id)
            if not task:
                print(f"[任务执行] 任务 {task_id} 不存在")
                return

            print(f"[任务执行] >>> 任务 {task_id} 的角色：{task.role}")
            task.status = "running"
            await db.commit()

            # 通知客户端 AI 正在思考
            await manager.broadcast({
                "type": "ai_thinking",
                "task_id": task_id,
                "role": task.role,
                "message": f"{task.role} 正在思考..."
            })

            # 调用 AI 生成回复 - 使用 flush=True 确保立即输出
            print(f"[任务执行] >>> 调用 generate_response, role={task.role}", flush=True)
            print(f"[任务执行] >>> task.content={task.content}", flush=True)
            print(f"[任务执行] >>> task.role={task.role}", flush=True)

            # 直接导入并调用，确保使用最新代码
            import importlib
            import agent_logic
            importlib.reload(agent_logic)

            ai_response = await agent_logic.generate_response(task.content, task.role)
            print(f"[任务执行] >>> AI 回复：{ai_response[:50]}...", flush=True)

            # 更新任务记录
            task.ai_response = ai_response
            task.status = "completed"
            await db.commit()

            # 通知客户端收到回复
            await manager.broadcast({
                "type": "ai_response",
                "task_id": task_id,
                "role": task.role,
                "content": ai_response,
                "message": f"收到 {task.role} 的回复"
            })

            print(f"[任务执行] 任务 {task_id} 完成")
        except Exception as e:
            print(f"[任务执行] 任务 {task_id} 执行失败：{e}")
            await db.rollback()


@app.websocket("/ws/tasks")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 连接"""
    await manager.connect(websocket)
    try:
        while True:
            # 接收客户端消息（目前不需要处理）
            data = await websocket.receive_text()
            print(f"[WebSocket] 收到消息：{data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print(f"[WebSocket] 客户端断开连接")
    except Exception as e:
        print(f"[WebSocket] 错误：{e}")
        manager.disconnect(websocket)
