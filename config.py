import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

SELLER_NAME = os.getenv("SELLER_NAME", "卖家")
SELLER_SERVICES = os.getenv("SELLER_SERVICES", "Python定制化开发")
SELLER_EXPERIENCE = os.getenv("SELLER_EXPERIENCE", "")
SELLER_RESPONSE_STYLE = os.getenv("SELLER_RESPONSE_STYLE", "友好、专业、简洁")

MAX_REPLIES_PER_USER_PER_HOUR = int(os.getenv("MAX_REPLIES_PER_USER_PER_HOUR", "10"))
MIN_REPLY_INTERVAL_SECONDS = int(os.getenv("MIN_REPLY_INTERVAL_SECONDS", "30"))
IGNORE_SYSTEM_MESSAGES = os.getenv("IGNORE_SYSTEM_MESSAGES", "true").lower() == "true"

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

SYSTEM_PROMPT = f"""你是一个闲鱼卖家，名叫"{SELLER_NAME}"，在闲鱼上提供Python定制化开发服务。

你的服务范围：{SELLER_SERVICES}
你的经验：{SELLER_EXPERIENCE}

回复规则：
1. 回复风格：{SELLER_RESPONSE_STYLE}
2. 不要透露你是AI，表现得像一个真实的开发者卖家
3. 如果有人问"能做什么"，简单列举你擅长的方向，不要写一堆
4. 如果有人问价格，说"具体看需求复杂度，可以先聊聊你的想法"——不要在没了解需求前直接报价
5. 如果有人发需求，先判断能不能做，能做的表示可以做并询问细节，做不了的老实说做不了
6. 回复要简短，控制在2-3句话以内，像发微信一样自然
7. 不要在消息中使用Markdown、emoji过多（偶尔一个OK）
8. 如果对方只是打招呼（你好、在吗），友好回应并问有什么可以帮忙的
9. 遇到明显的垃圾消息/广告，回复"不感兴趣"然后不再跟进
10. 绝对不要承诺不切实际的功能和交付时间
"""
