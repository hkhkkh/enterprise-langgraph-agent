from langchain_core.tools import tool
from sqlalchemy import text
from app.core.db import get_db_engine
import pandas as pd

@tool
def list_tables() -> str:
    """
    列出数据库中所有的表名。
    在构建 SQL 查询之前，应该先查看有哪些表。
    """
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            result = conn.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result]
            return f"Available tables: {', '.join(tables)}"
    except Exception as e:
        return f"Error listing tables: {e}"

@tool
def describe_table(table_name: str) -> str:
    """
    获取指定表的结构信息（列名、类型）。
    
    Args:
        table_name: 表名。
    """
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            # 这里的查询是为了获取列信息
            result = conn.execute(text(f"DESCRIBE {table_name}"))
            columns = [f"{row[0]} ({row[1]})" for row in result]
            return f"Schema for {table_name}: {', '.join(columns)}"
    except Exception as e:
        return f"Error describing table {table_name}: {e}"

@tool
def run_sql_query(query: str) -> str:
    """
    执行 SQL SELECT 查询语句并返回结果。
    用于从数据库中检索数据。只能执行 SELECT 语句。
    
    Args:
        query: SQL 查询语句。
    """
    if "delete" in query.lower() or "drop" in query.lower() or "update" in query.lower() or "insert" in query.lower():
         return "Error: This tool is strictly for READ operations (SELECT). Use 'execute_sql_command' for writing."

    try:
        engine = get_db_engine()
        # 使用 Pandas 直接读取为表格可以格式化得更好 (依赖 pandas, pymysql)
        df = pd.read_sql(query, engine)
        if df.empty:
            return "Query executed successfully formatted result:\n(No results found)"
        
        # 转换为 Markdown 格式返回，方便 LLM 阅读和重新展示 (依赖 tabulate)
        return f"Query Result ({len(df)} rows):\n" + df.to_markdown(index=False)
    except Exception as e:
        return f"SQL Error: {e}"

@tool
def execute_sql_command(command: str) -> str:
    """
    执行 SQL 数据修改命令 (INSERT, UPDATE, DELETE)。
    用于更新数据库状态。危险操作，请谨慎使用。
    
    Args:
        command: SQL 命令语句。
    """
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            conn.execute(text(command))
            conn.commit()
            return "Command executed successfully. Database updated."
    except Exception as e:
        return f"SQL Execution Error: {e}"
