from langchain_core.tools import tool
import os
from app.core.settings import get_settings

settings = get_settings()

@tool
def generate_report_file(filename: str, content: str) -> str:
    """
    在 reports 目录下创建一个新的文件（报表）。
    可以用于保存 Markdown 格式的分析报告、SQL 查询结果的 CSV 或文本摘要。
    
    Args:
        filename: 文件名 (例如 "monthly_sales_report.md" 或 "employees.csv").
        content: 文件的内容。
    """
    try:
        # 确保目录存在
        os.makedirs(settings.REPORT_DIR, exist_ok=True)
        
        file_path = os.path.join(settings.REPORT_DIR, filename)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        return f"Report successfully saved to: {file_path}"
    except Exception as e:
        return f"Error saving report: {e}"
