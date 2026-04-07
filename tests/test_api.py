"""
API 连接测试脚本
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_logic import generate_response, verify_api_connection


async def test_api():
    """测试 AI API 连接"""
    print("=" * 50)
    print("AI API 连接测试")
    print("=" * 50)

    # 测试连接
    print("\n[1/2] 测试 API 连接...")
    is_connected = await verify_api_connection()

    if is_connected:
        print("✓ API 连接成功")
    else:
        print("✗ API 连接失败")
        print("\n请检查:")
        print("  1. .env 文件中的 DASHSCOPE_API_KEY 是否正确")
        print("  2. 网络连接是否正常")
        print("  3. API 服务是否可用")
        return False

    # 测试生成
    print("\n[2/2] 测试 AI 生成...")
    response = await generate_response("你好，请介绍一下你自己", "Makima")
    print(f"AI 回复：{response}")

    if response.startswith("[系统错误]"):
        print("✗ AI 生成失败")
        return False

    print("✓ AI 生成成功")

    print("\n" + "=" * 50)
    print("API 测试完成 ✓")
    print("=" * 50)
    return True


if __name__ == '__main__':
    success = asyncio.run(test_api())
    sys.exit(0 if success else 1)
