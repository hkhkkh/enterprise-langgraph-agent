import os
from dotenv import load_dotenv
from typing import Annotated, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langgraph.graph import StateGraph, END

# 加载环境变量 (.env)
load_dotenv()

# 初始化 DeepSeek 模型
# DeepSeek 兼容 OpenAI 接口，所以我们可以通过 ChatOpenAI 类来调用
llm = ChatOpenAI(
    model="deepseek-chat", 
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
)

# 1. 定义状态 (State)
# 我们只包含通过 append 方式累加的消息列表
class AgentState(TypedDict):
    messages: list[BaseMessage]

# 2. 定义节点函数 (Nodes)

def chatbot(state: AgentState):
    print("--- 正在调用 DeepSeek 模型 ---")
    messages = state["messages"]
    response = llm.invoke(messages)
    # 将新的响应追加到原来的消息列表中
    return {"messages": messages + [response]}

# 3. 构建图 (Graph)
builder = StateGraph(AgentState)

# 添加节点
builder.add_node("chatbot", chatbot)

# 设置入口点
builder.set_entry_point("chatbot")

# 添加边：结束后直接终止
builder.add_edge("chatbot", END)

# 4. 编译图
graph = builder.compile()

# 5. 运行图
if __name__ == "__main__":
    # 模拟用户输入
    user_input = "你好，请用一句话介绍 LangGraph 是什么？"
    print(f"用户输入: {user_input}")

    initial_state = {
        "messages": [
            SystemMessage(content="你是一个乐于助人的 AI 助手。"),
            HumanMessage(content=user_input)
        ]
    }
    
    # 运行图
    result = graph.invoke(initial_state)
    
    # 打印最后一条回复
    last_message = result['messages'][-1]
    print(f"\nDeepSeek 回复:\n{last_message.content}")
