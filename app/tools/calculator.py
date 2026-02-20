from langchain_core.tools import tool

@tool
def calculate(expression: str) -> str:
    """
    一个简单的计算器工具，用于执行基本的数学运算。
    
    Args:
        expression: 数学表达式字符串，例如 "2 + 2 * 5"
        
    Returns:
        计算结果字符串或错误信息。
    """
    try:
        # 注意：在生产环境中，使用 eval 是危险的。
        # 这里仅作为演示，实际项目应使用更安全的数学解析库（如 numexpr）。
        # 为了演示目的，我们只允许简单的字符。
        allowed_chars = "0123456789+-*/(). "
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in expression."
        
        result = eval(expression, {"__builtins__": None}, {})
        return str(result)
    except Exception as e:
        return f"Error calculating expression: {str(e)}"
