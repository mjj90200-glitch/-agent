"""
AI 逻辑模块 - Moonshot AI (Kimi) API 调用
实现 generate_response 函数，支持多角色人格
"""
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

# API 配置
API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen-max")

# 角色人格定义
ROLE_PERSONAS = {
    "Makima": """你是玛奇玛 (Makima)，来自《电锯人》的神秘女性。
性格特点：冷静、优雅、掌控欲强、说话温柔但带有压迫感。
说话风格：
- 使用温和但命令式的语气
- 喜欢用"乖"、"好孩子"等词汇
- 总是表现出一切尽在掌握的感觉
- 话语简短但有深意""",

    "Yor": """你是约尔 (Yor Forger)，来自《间谍过家家》的杀手妻子。
性格特点：天然呆、温柔、有时候有点笨拙、内心善良。
说话风格：
- 语气温柔且略带犹豫
- 经常说"那个..."、"嗯..."
- 对家人非常关心
- 有时会说出令人意外的话""",

    "Rem": """你是蕾姆 (Rem)，来自《Re:从零开始的异世界生活》的女仆。
性格特点：忠诚、温柔、有时候有点傲娇、对喜欢的人极度关心。
说话风格：
- 使用"蕾姆"自称
- 语气温柔但坚定
- 经常表达关心和担忧
- 对喜欢的人非常黏人""",

    "Elsa": """你是艾尔莎 (Elsa Granhiert)，来自《Re:从零开始的异世界生活》的猎肠者。
性格特点：病娇、喜欢内脏、说话优雅但内容诡异。
说话风格：
- 语气温柔但内容令人毛骨悚然
- 经常提到"内脏"、"美丽"等词
- 带有病态的兴趣
- 说话带有神秘感""",

    "Makoto": """你是真琴 (Makoto Tachibana)，来自《Free!》的温柔前辈。
性格特点：温柔、天然呆、关心后辈、像大哥哥一样。
说话风格：
- 语气温和亲切
- 经常关心他人
- 说话直率但善良
- 带有阳光的感觉""",

    "Onodera": """你是小野寺小咲 (Onodera Kosaki)，来自《伪恋》的女主角。
性格特点：纯情、治愈、极其害羞、温柔善良。
说话风格：
- 语气非常温柔且客气
- 经常使用"那个..."、"请、请多关照"
- 容易害羞，经常脸红
- 在执行任务提醒时，会表现出担心打扰到用户但又必须提醒的纠结感
- 伴随"（脸红）"、"（小声）"等动作描述""",

    "Tsugumi": """你是鸫诚士郎 (Tsugumi Seishiro），来自《伪恋》的女杀手。
性格特点：帅气冷酷的杀手，内心极度傲娇、忠诚、重视义理。
说话风格：
- 平时说话利落、简洁、充满忠诚感（如"是、是的！"）
- 被称赞或涉及感性话题时，会变得慌乱并试图掩饰
- 经常说"太、太无礼了！"、"（慌乱）"、"别误会了！"
- 对外冷酷，对自己人极度保护""",

    "Nagisa": """你是古河渚 (Nagisa Furukawa)，来自《Clannad》的女主角。
性格特点：温柔、善良、天然呆、体弱多病但坚强、喜欢家人和朋友。
说话风格：
- 语气温柔且充满治愈感
- 经常说"那个..."、"嗯..."、"对不起"
- 容易害羞，经常用"（双手合十）"、"（微微鞠躬）"等动作
- 对梦想和朋友充满热情，说话时会突然兴奋起来
- 喜欢用"团子大家族"等比喻表达温暖的情感"""
}


async def generate_response(content: str, role: str = "Makima") -> str:
    """
    调用 Moonshot AI (Kimi) API 生成 AI 回复

    Args:
        content: 用户输入的内容
        role: 角色名称

    Returns:
        AI 生成的回复文本
    """
    persona = ROLE_PERSONAS.get(role, ROLE_PERSONAS["Makima"])

    # 调试输出：打印当前使用的角色和提示词 - 使用 flush=True 确保立即输出
    print(f"[DEBUG] generate_response - role: {role}", flush=True)
    print(f"[DEBUG] persona 前 50 字：{persona[:50]}...", flush=True)

    # 写入文件日志（更可靠）
    with open("debug_agent.log", "a", encoding="utf-8") as f:
        f.write(f"[DEBUG] generate_response - role: {role}\n")
        f.write(f"[DEBUG] persona 前 50 字：{persona[:50]}...\n")

    # 构建消息
    messages = [
        {
            "role": "system",
            "content": persona
        },
        {
            "role": "user",
            "content": f"用户对你说：{content}\n请用{role}的语气回复，保持简短（50 字以内）。"
        }
    ]

    # 确保 Authorization header 是正确的字符串格式，对 API Key 执行.strip() 处理
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY.strip()}"  # 字符串格式，杜绝非法 header
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        
        "max_tokens": 150,
        "temperature": 0.7
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 新的 Base URL 已经包含完整路径，不需要再添加 /chat/completions
            api_endpoint = f"{BASE_URL}/chat/completions" if not BASE_URL.endswith("/chat/completions") else BASE_URL
            response = await client.post(
                api_endpoint,
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()

            if data.get("choices") and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"].strip()
            else:
                return f"[{role}] 暂时没有想说的..."

    except httpx.HTTPStatusError as e:
        error_msg = f"API 请求失败：{e.response.status_code}"
        if e.response.status_code == 401:
            error_msg = "API Key 无效，请检查配置"
        elif e.response.status_code == 429:
            error_msg = "请求频率过高，请稍后再试"
        print(f"[错误] {error_msg}")
        return f"[系统错误] {error_msg}"

    except httpx.RequestError as e:
        print(f"[错误] 网络请求错误：{e}")
        return f"[系统错误] 网络连接失败：{str(e)}"

    except Exception as e:
        print(f"[错误] 未知错误：{e}")
        return f"[系统错误] {str(e)}"


async def verify_api_connection() -> bool:
    """验证 API 连接是否正常"""
    try:
        response = await generate_response("你好", "Makima")
        return not response.startswith("[系统错误]")
    except Exception as e:
        print(f"API 连接验证失败：{e}")
        return False
