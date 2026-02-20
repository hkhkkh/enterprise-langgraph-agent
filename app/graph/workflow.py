from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from app.schema.state import AgentState
from app.agents.chatbot import assistant_node
from app.tools.registry import get_all_tools
from app.utils.logger import log

def create_workflow():
    """
    主要的应用图 (Application Graph) 构建函数。
    负责组装所有的 Agent 节点、工具节点以及它们之间的路由逻辑。
    
    Returns:
        CompiledStateGraph: 编译后的 LangGraph 应用实例。
    """
    log.info("Creating LangGraph workflow...")
    
    # 1. 初始化图构建器
    builder = StateGraph(AgentState)
    
    # 2. 添加处理节点
    # "assistant" 节点负责调用 LLM
    builder.add_node("assistant", assistant_node)
    
    # "tools" 节点负责真正的工具执行
    # 使用 LangGraph 预置的 ToolNode，它会自动解析 tool_calls 并执行
    tools = get_all_tools()
    builder.add_node("tools", ToolNode(tools))
    
    # 3. 设置入口点
    # 无论任何时候，流程首先进入 assistant 开始思考
    builder.set_entry_point("assistant")
    
    # 4. 添加条件边 (Conditional Edges)
    # tools_condition 是 LangGraph 提供的标准路由逻辑：
    # 如果 assistant 返回的消息包含 tool_calls -> 转到 "tools" 节点
    # 否则 -> workflow 结束 (END)
    builder.add_conditional_edges(
        "assistant",
        tools_condition
    )
    
    # 5. 添加普通边 (Normal Edges)
    # 工具执行完毕后，必须把结果返回给 assistant，让其生成最终回复
    builder.add_edge("tools", "assistant")
    
    # 6. 设置记忆 (Checkpointer)
    # 使用 SqliteSaver 实现文件级持久化，重启程序后记忆依然存在
    from langgraph.checkpoint.sqlite import SqliteSaver
    import sqlite3
    
    # 连接到本地 SQLite 数据库文件 (会自动创建)
    conn = sqlite3.connect("web_memory.db", check_same_thread=False)
    memory = SqliteSaver(conn)
    
    # 7. 初始化业务数据库 (MySQL)
    from app.core.db import init_db
    try:
        msg = init_db()
        if "Error" in msg:
             log.error(f"Database initialization partial failure: {msg}")
        else:
             log.info(f"Database initialization result: {msg}")
    except Exception as e:
        log.error(f"Failed to initialize database: {e}. Ensure MySQL is running in Docker and credentials in .env are correct.")

    # 8. 编译图
    app = builder.compile(checkpointer=memory)
    
    log.info("Workflow compiled successfully.")
    return app
