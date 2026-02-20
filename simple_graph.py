from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# 1. 定义状态 (State)
# 状态是一个字典，用于在图的节点之间传递信息
class MyState(TypedDict):
    current_step: int
    message: str

# 2. 定义节点函数 (Nodes)
# 每个节点接收 State，并返回更新后的 State

def step_one(state: MyState):
    print("--- 执行步骤 1 ---")
    return {"current_step": state["current_step"] + 1, "message": state["message"] + " -> Step 1 Done"}

def step_two(state: MyState):
    print("--- 执行步骤 2 ---")
    return {"current_step": state["current_step"] + 1, "message": state["message"] + " -> Step 2 Done"}

def decide_next_step(state: MyState) -> Literal["step_two", "end"]:
    # 条件边：根据状态决定下一步去哪里
    if state["current_step"] < 2:
        return "step_two"
    return "end"

# 3. 构建图 (Graph)
builder = StateGraph(MyState)

# 添加节点
builder.add_node("step_one", step_one)
builder.add_node("step_two", step_two)

#设置入口点
builder.set_entry_point("step_one")

# 添加条件边
# 从 step_one 结束后，根据 decide_next_step 的返回值决定去向
# 这里演示：如果步数 < 2 去 step_two，否则结束
# 但在这个简单例子中我们调整一下逻辑：
# step_one -> step_two -> END

# 简单直接边:
builder.add_edge("step_one", "step_two")
builder.add_edge("step_two", END)

# 4. 编译图
graph = builder.compile()

# 5. 运行图
if __name__ == "__main__":
    initial_state = {"current_step": 0, "message": "Start"}
    print(f"初始状态: {initial_state}")
    
    # invoke 方法运行图
    result = graph.invoke(initial_state)
    
    print(f"最终结果: {result}")
