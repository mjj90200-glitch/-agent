"""
APScheduler 定时任务模块
负责管理和触发定时任务
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from datetime import datetime
from typing import Callable, Any, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TaskScheduler:
    """异步任务调度器"""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self._task_callbacks: Dict[int, Callable] = {}

    def start(self):
        """启动调度器"""
        self.scheduler.start()
        logger.info("任务调度器已启动")

    def stop(self):
        """停止调度器"""
        self.scheduler.shutdown(wait=False)
        logger.info("任务调度器已停止")

    def add_task(
        self,
        task_id: int,
        trigger_time: datetime,
        callback: Callable,
        callback_args: tuple = ()
    ):
        """
        添加定时任务

        Args:
            task_id: 任务 ID
            trigger_time: 触发时间
            callback: 回调函数
            callback_args: 回调函数参数
        """
        # 创建日期触发器
        trigger = DateTrigger(run_date=trigger_time)

        # 存储回调函数引用
        self._task_callbacks[task_id] = callback

        # 添加任务
        self.scheduler.add_job(
            self._execute_callback,
            trigger=trigger,
            id=f"task_{task_id}",
            args=[task_id, callback, callback_args],
            replace_existing=True,
            misfire_grace_time=None  # 不允许错过执行时间
        )
        logger.info(f"任务 {task_id} 已添加，触发时间：{trigger_time}")

    async def _execute_callback(
        self,
        task_id: int,
        callback: Callable,
        args: tuple
    ):
        """执行回调函数"""
        try:
            logger.info(f"正在执行任务 {task_id}")
            if callback:
                await callback(task_id, *args)
        except Exception as e:
            logger.error(f"任务 {task_id} 执行失败：{e}")
        finally:
            # 清理回调引用
            if task_id in self._task_callbacks:
                del self._task_callbacks[task_id]

    def remove_task(self, task_id: int):
        """移除任务"""
        job_id = f"task_{task_id}"
        try:
            self.scheduler.remove_job(job_id)
            logger.info(f"任务 {task_id} 已移除")
        except KeyError:
            logger.warning(f"任务 {task_id} 不存在")

    def get_task(self, task_id: int):
        """获取任务信息"""
        job_id = f"task_{task_id}"
        return self.scheduler.get_job(job_id)

    def get_all_jobs(self):
        """获取所有任务"""
        return self.scheduler.get_jobs()


# 全局调度器实例
scheduler = TaskScheduler()
