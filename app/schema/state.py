import operator
from typing import Annotated, Sequence, TypedDict, Union, List
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    定义 Agent 的状态结构。
    
    Attributes:
        messages: 消息列表。使用 operator.add reducer，意味着新返回的消息会被追加到列表中，而不是覆盖。
                  这对于保留对话历史至关重要。
    """
    # Annotated[Type, reducer] 是 LangGraph 中管理状态更新的关键
    # 这里表示 messages 是一个 BaseMessage 序列，每次状态更新时，新值会通过 operator.add 追加到旧值后面
    messages: Annotated[Sequence[BaseMessage], operator.add]
