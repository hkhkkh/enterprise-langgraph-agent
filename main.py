import argparse
import uuid
import sys
from langchain_core.messages import HumanMessage
from app.graph.workflow import create_workflow
from app.utils.logger import log
from app.core.settings import get_settings

def run_chat_loop(thread_id: str):
    """
    交互式命令行对话循环。
    """
    app = create_workflow()
    
    # 配置线程 ID，用于区分不同的对话历史
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"Project initialized. Thread ID: {thread_id}")
    print("Type 'exit' or 'quit' to stop.")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("User: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break
            
            # 构造输入状态
            initial_state = {"messages": [HumanMessage(content=user_input)]}
            
            # 使用 stream 方法运行图，并打印关键步骤
            # stream_mode="values" 会返回每一步的状态值
            print("Agent: ", end="", flush=True)
            complete_response = ""
            
            # 这里我们简化处理，只打印最终回复
            # 实际可以根据 event 类型做更细致的流式输出
            final_output = None
            
            for event in app.stream(initial_state, config=config):
                # 寻找 agent 节点的输出
                if "assistant" in event:
                    msg = event["assistant"]["messages"][0]
                    # 如果不是工具调用请求，就是最终回复
                    if not msg.tool_calls:
                         final_output = msg.content

            if final_output:
                print(final_output)
            else:
                 # 这可能发生如果在最后一步调用工具后没有生成新的文本，或者发生了异常路由
                 print("(No text response, check logs)")
                 
            print("-" * 50)

        except KeyboardInterrupt:
            print("\nInterrupted by user.")
            break
        except Exception as e:
            log.error(f"An error occurred: {e}")

def main():
    parser = argparse.ArgumentParser(description="Run the LangGraph Agent.")
    parser.add_argument("--thread-id", type=str, default=str(uuid.uuid4())[:8], help="Thread ID for memory persistence.")
    args = parser.parse_args()
    
    run_chat_loop(thread_id=args.thread_id)

if __name__ == "__main__":
    main()
