import os
import operator
from typing import Annotated, Sequence, TypedDict, Union

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage, AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# 加载环境变量
load_dotenv()

# --- 1. 定义工具 ---

@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气。"""
    if "北京" in city:
        return "北京今天晴朗，气温 25 度。"
    elif "上海" in city:
        return "上海今天小雨，气温 22 度。"
    else:
        return f"暂时没有 {city} 的天气数据，假设是晴天吧！"

@tool
def calculate_length(text: str) -> int:
    """计算字符串的长度。"""
    return len(text)

tools = [get_weather, calculate_length]

# --- 2. 初始化模型并绑定工具 ---

llm = ChatOpenAI(
    model="deepseek-chat", 
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
)

# 告诉模型它可以使用这些工具
llm_with_tools = llm.bind_tools(tools)

# --- 3. 定义状态 ---

class AgentState(TypedDict):
    # 使用 add_messagesreducer，这样返回的消息会自动追加而不是覆盖
    messages: Annotated[Sequence[BaseMessage], operator.add]

# --- 4. 定义节点 ---

def agent(state: AgentState):
    print("--- 模型思考中 ---")
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]
    
    # 如果最后一条消息包含工具调用请求，则跳转到 tools 节点
    if last_message.tool_calls:
        print(f"--- 决定调用工具: {last_message.tool_calls[0].get('name')} ---")
        return "tools"
    # 否则结束
    print("--- 结束当前轮次 ---")
    return END

# --- 5. 构建图 ---

workflow = StateGraph(AgentState)

# 添加 Agent 节点
workflow.add_node("agent", agent)

# 添加工具执行节点 (LangGraph 预置了一个 ToolNode，很方便)
tool_node = ToolNode(tools)
workflow.add_node("tools", tool_node)

# 设置入口
workflow.set_entry_point("agent")

# 添加条件边
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

# 工具执行完后，必须跳回 agent 让它根据工具结果生成回复
workflow.add_edge("tools", "agent")

# --- 6.添加记忆 (Checkpointer) ---
memory = MemorySaver()

# 编译图，传入 checkpointer 实现记忆
app = workflow.compile(checkpointer=memory)

# --- 7. 运行模拟对话 ---

if __name__ == "__main__":
    # 线程 ID 是记忆的唯一标识
    thread_config = {"configurable": {"thread_id": "1"}}

    print("=== 第一轮对话：询问天气 (测试工具调用) ===")
    user_input1 = "你好，帮我查一下北京和上海的天气。"
    for event in app.stream({"messages": [HumanMessage(content=user_input1)]}, config=thread_config):
        for key, value in event.items():
            if key == "agent":
                 print(f"Agent 回复片段: {value['messages'][0].content}")
            elif key == "tools":
                 print(f"工具执行结果: {value['messages']}")

    print("\n=== 第二轮对话：基于记忆的后续提问 (测试记忆) ===")
    user_input2 = "那这两个城市哪里更热？" # 模型需要记得上一轮查到的天气
    for event in app.stream({"messages": [HumanMessage(content=user_input2)]}, config=thread_config):
        for key, value in event.items():
            if key == "agent":
                 print(f"Agent 回复: {value['messages'][0].content}")
