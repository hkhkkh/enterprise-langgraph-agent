from langchain_core.messages import AIMessage
from datetime import datetime
from app.schema.state import AgentState
from app.core.llm import get_llm_with_tools
from app.agents.prompts import get_agent_prompt
from app.utils.logger import log

# 获取绑定了工具的模型实例
llm = get_llm_with_tools()
prompt_template = get_agent_prompt()

def assistant_node(state: AgentState):
    """
    Agent 的核心处理节点。
    """
    log.info("Agent is processing...")
    
    messages = state["messages"]
    
    # 动态注入当前时间到 System Prompt
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    chain = prompt_template | llm
    
    # 调用模型链
    # state["messages"] 会自动填充到 MessagesPlaceholder
    response = chain.invoke({
        "messages": messages, 
        "time": current_time
    })
    
    # 记录简单的日志
    if response.tool_calls:
        log.info(f"Agent decided to call tools: {[t['name'] for t in response.tool_calls]}")
    else:
        log.info(f"Agent responded with text (length: {len(response.content)})")

    # 返回这一个 key-value 对，将由 reducer 自动合并进 state
    return {"messages": [response]}
