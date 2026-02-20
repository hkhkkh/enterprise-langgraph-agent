from langchain_openai import ChatOpenAI
from app.core.settings import get_settings
from app.tools.registry import get_all_tools

settings = get_settings()

def get_llm():
    """
    初始化并返回配置好的 LLM 实例。
    """
    return ChatOpenAI(
        model=settings.MODEL_NAME,
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_BASE_URL,
        temperature=0.7 # 稍微增加一点创造力
    )

def get_llm_with_tools():
    """
    初始化并绑定了所有可用工具的 LLM 实例。
    """
    llm = get_llm()
    tools = get_all_tools()
    # bind_tools 是 OpenAI/DeepSeek 风格工具调用的关键方法
    return llm.bind_tools(tools)
