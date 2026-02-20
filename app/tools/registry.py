from app.tools.calculator import calculate
from app.tools.weather import get_weather
from app.tools.general import web_search, get_current_time
from app.tools.sql import list_tables, describe_table, run_sql_query, execute_sql_command
from app.tools.reporting import generate_report_file

def get_all_tools():
    """
    返回所有可用工具的列表。
    这是工具的统一注册入口，新增加的工具需要在这里注册。
    
    Returns:
        List[Tool]: LangChain 工具对象列表。
    """
    return [
        get_weather,  # 具体的查询工具 (示例)
        calculate,    # 数学工具
        web_search,   # 联网搜索能力 (通用)
        get_current_time, # 时间感知
        list_tables,  # 数据库：列出表
        describe_table, # 数据库：查看表结构
        run_sql_query,  # 数据库：查数据
        execute_sql_command, # 数据库：改数据
        generate_report_file # 文件系统：生成报表
    ]
