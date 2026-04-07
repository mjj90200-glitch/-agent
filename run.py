"""
启动脚本 - AI 定时任务 Agent 系统
用法：python run.py
"""
import sys
import os

# 确保在虚拟环境中运行
venv_path = os.path.join(os.path.dirname(__file__), '.venv')
if os.path.exists(venv_path):
    # 激活虚拟环境
    if sys.platform == 'win32':
        # Windows 需要特殊处理
        pass

if __name__ == '__main__':
    import uvicorn
    from dotenv import load_dotenv

    # 加载环境变量
    load_dotenv()

    # 获取配置
    HOST = os.getenv('HOST', '127.0.0.1')
    PORT = int(os.getenv('PORT', '8000'))

    print("=" * 60)
    print("  AI 定时任务 Agent 系统 - Cyberpunk Edition")
    print("=" * 60)
    print(f"  服务器地址：http://{HOST}:{PORT}")
    print(f"  前端界面：http://{HOST}:{PORT}/")
    print(f"  API 文档：http://{HOST}:{PORT}/docs")
    print("=" * 60)
    print()

    # 启动服务器
    uvicorn.run(
        'main:app',
        host=HOST,
        port=PORT,
        reload=True,
        log_level='info'
    )
