# LangGraph 企业级 Agent 模板

本项目是一个基于 [LangGraph](https://github.com/langchain-ai/langgraph) 的标准化、模块化 Agent 开发框架。旨在提供清晰的代码结构、高可维护性和易扩展性，适合作为生产级 AI 应用的脚手架。

## 目录 (Table of Contents)

1.  [项目介绍](#项目介绍)
2.  [系统架构](#系统架构)
3.  [项目结构](#项目结构)
4.  [环境准备与安装](#环境准备与安装)
5.  [配置说明](#配置说明)
6.  [开发与扩展指南](#开发与扩展指南)
7.  [常见问题 (FAQ)](#常见问题-faq)

---

## 项目介绍

本项目演示了如何使用 LangGraph 构建具备以下能力的 AI Agent：

- **核心大脑**：基于状态机 (StateGraph) 的智能决策引擎。
- **自动化办公**：
    - **数据库交互**：自动连接 MySQL，理解表结构，执行 SQL 查询。**（支持自动初始化表结构和测试数据）**
    - **报表生成**：自动分析数据，生成 Markdown 格式的专业分析报告。
- **联网搜索**：集成 DuckDuckGo Search，支持实时信息检索。
- **持久化记忆**：使用 SQLite 数据库保存对话历史，即使已关闭程序，再次启动也能“记得”以前的对话。
- **时间感知**：拥有精准的时间观念，能回答“今天星期几”等问题。

## 系统架构

```mermaid
graph TD
    User((用户)) -->|输入指令| AgentNode[Agent 决策节点]
    
    subgraph "核心循环 (LangGraph)"
        AgentNode -->|决策: 需要工具?| ToolsCondition{判断}
        ToolsCondition -->|是| ToolNode[工具执行节点]
        ToolsCondition -->|否| EndNode[生成最终回答]
        ToolNode -->|工具输出| AgentNode
    end

    subgraph "记忆系统"
        SQLite[(SQLite持久化)] <--> AgentNode
    end

    subgraph "工具集 (Tools)"
        ToolNode -.-> SQLTool[MySQL 数据库工具]
        ToolNode -.-> WebSearch[联网搜索]
        ToolNode -.-> ReportTool[文件报表生成]
        ToolNode -.-> TimeTool[时间/计算器]
    end

    subgraph "外部系统"
        SQLTool <--> DockerMySQL[(Docker MySQL)]
        WebSearch <--> DuckDuckGo(互联网)
        ReportTool --> LocalFile(本地文件系统)
    end
```

## 功能特性

- **零配置启动**：首次运行时，系统会自动检测数据库连接，并自动创建 `employees`、`sales` 表及测试数据，无需手动执行 SQL 脚本。
- **高内聚低耦合**：核心逻辑与外围配置分离，Agent 逻辑与工具实现分离。
- **可插拔工具**：在 `app/tools` 中添加函数并注册即可增加新能力。
- **类型安全**：全面使用 Python 类型提示 (Type Hinting) 和 Pydantic。
- **日志系统**：集成 Loguru，提供清晰的调试和运行日志。
- **配置管理**：基于 `.env` 和 `pydantic-settings` 的安全配置。

## 项目结构

```text
learn_agent_langgraph/
├── app/                        # 应用源码主目录
│   ├── agents/                 # Agent 核心逻辑
│   │   ├── chatbot.py          # 聊天机器人的节点函数
│   │   ├── prompts.py          # System Prompts 管理
│   │   └── base.py             # (可选) Agent 基类
│   ├── core/                   # 核心配置
│   │   ├── settings.py         # 环境变量与应用配置
│   │   ├── llm.py              # LLM 初始化与工厂方法
│   │   └── db.py               # 数据库连接与初始化逻辑
│   ├── graph/                  # 图构建逻辑
│   │   └── workflow.py         # 组装节点与边，构建 StateGraph
│   ├── schema/                 # 数据模型
│   │   └── state.py            # 定义全局 AgentState (TypedDict)
│   ├── tools/                  # 自定义工具集
│   │   ├── sql.py              # NEW! 数据库工具：查表、执行SQL
│   │   ├── reporting.py        # NEW! 报表工具：生成文件
│   │   ├── calculator.py       # 工具：计算器
│   │   ├── weather.py          # 工具：模拟天气
│   │   ├── general.py          # 工具：联网搜索、时间查询
│   │   └── registry.py         # 工具注册中心 (统一暴露 get_all_tools)
│   └── utils/                  # 通用工具
│       └── logger.py           # 日志配置
├── config/                     # (可选) YAML/JSON 配置文件存放
├── notebooks/                  # 开发实验用的 Jupyter Notebooks
├── reports/                    # (自动生成) 存放 Agent 生成的报表文件
├── tests/                      # 单元测试 (pytest)
├── web_memory.db               # (自动生成) SQLite 上下文记忆文件
├── .env                        # 环境变量 (API Key, DB密码等)
├── .gitignore                  # Git 忽略规则
├── main.py                     # 程序入口
├── README.md                   # 项目文档
└── requirements.txt            # Python 依赖列表
```

### 关键模块说明

*   **`app/tools/sql.py`**: 赋予了 Agent 操作 MySQL 的能力。不仅能查，还能格式化输出表格。
*   **`app/graph/workflow.py`**: 定义了工作流。使用 `tools_condition` 实现自动路由。并在这一层集成了 `SqliteSaver` (记忆) 和 `init_db` (数据库自检)。
*   **`app/agents/prompts.py`**: 管理 Agent 的人设和 System Prompt，支持动态注入当前时间。

---

## 环境准备与安装

**前置依赖**：
*   Python 3.10+
*   Docker (如果你需要运行配套的 MySQL)

1.  **克隆或下载项目**
    ```bash
    git clone <your-repo-url>
    cd learn_agent_langgraph
    ```

2.  **创建并激活虚拟环境**
    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate

    # Linux/Mac
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

4.  **准备数据库 (可选但推荐)**
    如果你安装了 Docker，可以直接启动预置的 MySQL 容器：
    ```bash
    # 启动一个测试用的 MySQL 容器 (root密码: 123456)
    docker run --name mysql-agent -e MYSQL_ROOT_PASSWORD=123456 -p 3307:3306 -d mysql
    ```
    *注意：代码默认配置为连接本地 3307 端口。*

---

## 配置说明

在项目根目录下创建一个 `.env` 文件（参照 `.env.example`）：

```ini
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# 应用配置
APP_NAME=LangGraph Enterprise Agent
DEBUG=True

# 数据库配置 (对应 Docker 命令中的设置)
DB_HOST=localhost
DB_PORT=3307
DB_USER=root
DB_PASSWORD=123456
DB_NAME=company_db

# 报表输出路径
REPORT_DIR=reports
```

---

## 快速启动

1.  **确认配置**：确保 `.env` 文件已正确配置 API Key 和数据库信息。
2.  **运行程序**：

    ```bash
    python main.py
    ```

3.  **交互示例**：

    *   **查询数据**:
        > "请列出当前的数据库表，并帮我查一下销售部门有哪些员工？"
    *   **生成报表**:
        > "统计一下每个部门的平均薪资，并生成一份 markdown 报表保存到本地。"
    *   **联网搜索**:
        > "现在的比特币价格是多少？"

---

## 开发与扩展指南

### 1. 如何添加新工具？

1.  在 `app/tools` 目录下创建一个新的 Python 文件（例如 `my_tool.py`）。
2.  使用 `@tool` 装饰器定义你的函数，并写上详细的 Docstring（LLM 依赖 Docstring 理解工具用途）。
    ```python
    from langchain_core.tools import tool

    @tool
    def my_custom_tool(query: str) -> str:
        """
        这里写工具的描述，比如：用于查询内部知识库...
        Args:
            query: 查询关键词
        """
        return "模拟的查询结果"
    ```
3.  在 `app/tools/registry.py` 中导入你的函数，并加入到 `get_all_tools()` 的列表中。
4.  重启 `main.py`，Agent 即可自动识别并使用新工具。

### 2. 如何修改 System Prompt？

修改 `app/agents/prompts.py` 中的 `get_system_prompt` 函数。你可以调整 Agent 的语气、角色设定，或者增加新的规则限制。

### 3. 如何调试？

项目集成了 `loguru`，日志会同时输出到控制台。你可以调整 `.env` 中的 `DEBUG=True` 来查看更详细的 LangGraph 状态转换日志。

---

## 常见问题 (FAQ)

**Q: 启动时报错 `ModuleNotFoundError: No module named 'pymysql'`?**
A: 请确保你安装了所有依赖：`pip install -r requirements.txt`。如果使用的是虚拟环境，请确保已激活。

**Q: 数据库连接失败 `Can't connect to MySQL server`?**
A: 
1. 检查 Docker 容器是否运行：`docker ps`。
2. 检查 `.env` 中的 `DB_PORT` 是否与 `docker run -p` 映射的端口一致（本项目默认使用 3307）。
3. 检查账号密码是否为 `root` / `123456`。

**Q: 搜索功能报错 `DuckDuckGoSearchRun` 超时?**
A: 这通常是网络问题。Agent 会自动捕获此异常并告知用户“搜索服务暂时不可用”，不会导致程序崩溃。请检查本地网络连接或代理设置。

**Q: 如何重置所有记忆？**
A: 直接删除项目根目录下的 `web_memory.db` 文件，或者在启动时指定一个新的 `--thread-id`。

---

## 未来计划

1.  **Web 接口**: 将 Agent 封装为 REST API (FastAPI)。
2.  **可视化控制台**: 使用 Streamlit 快速搭建一个可视化的 Chat UI。
3.  **高级 RAG**: 集成向量数据库，支持对企业私有文档的问答。

---
*Happy Coding with LangGraph!*