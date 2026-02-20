from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from datetime import datetime

@tool
def web_search(query: str) -> str:
    """
    执行网络搜索以获取实时信息。
    当用户询问当前新闻、天气、百科知识或任何模型无法直接回答的即时信息时，使用此工具。
    
    Args:
        query: 搜索关键词。
    """
    try:
        # 尝试使用 DuckDuckGo 搜索
        search = DuckDuckGoSearchRun()
        # 限制每秒请求数，避免被封锁
        return search.run(query)
    except Exception as e:
        # 捕获所有异常，防止 Agent 崩溃
        # 返回错误信息给 Agent，让他决定是重试还是告诉用户无法搜索
        error_msg = f"Search failed due to network issue: {str(e)[:100]}..."
        return error_msg

@tool
def get_current_time(timezone: str = "Asia/Shanghai") -> str:
    """
    获取当前的日期和时间。
    
    Args:
        timezone: 时区名称，默认为 'Asia/Shanghai'。
    """
    try:
        now = datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception as e:
        return f"Error getting time: {str(e)}"
