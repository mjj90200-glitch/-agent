"""
数据库连接测试脚本
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import verify_db_connection, init_db


async def test_db():
    """测试数据库连接"""
    print("=" * 50)
    print("数据库连接测试")
    print("=" * 50)

    # 测试连接
    print("\n[1/2] 测试数据库连接...")
    is_connected = await verify_db_connection()

    if is_connected:
        print("✓ 数据库连接成功")
    else:
        print("✗ 数据库连接失败")
        print("\n请检查:")
        print("  1. MySQL 服务是否运行")
        print("  2. .env 文件中的数据库配置是否正确")
        print("  3. 数据库 'agent_system' 是否已创建")
        print("\n创建数据库命令:")
        print("  CREATE DATABASE agent_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        return False

    # 初始化表
    print("\n[2/2] 初始化数据库表...")
    await init_db()
    print("✓ 数据表创建成功")

    print("\n" + "=" * 50)
    print("数据库测试完成 ✓")
    print("=" * 50)
    return True


if __name__ == '__main__':
    success = asyncio.run(test_db())
    sys.exit(0 if success else 1)
