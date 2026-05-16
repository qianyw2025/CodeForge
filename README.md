# CodeForge - 自动化软件开发团队

![CodeForge Logo](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=modern%20software%20development%20automation%20platform%20logo%20with%20code%20and%20AI%20elements&image_size=square)

> 将模糊的产品需求自动转化为完整的代码和文档

## 📋 目录

- [项目概述](#项目概述)
- [核心痛点](#核心痛点)
- [核心逻辑流](#核心逻辑流)
- [技术架构](#技术架构)
- [快速开始](#快速开始)
- [使用示例](#使用示例)
- [项目结构](#项目结构)
- [配置说明](#配置说明)
- [扩展开发](#扩展开发)

---

## 🌟 项目概述

CodeForge 是一个**多Agent协作的自动化软件开发平台**，类似微型版的 MetaGPT。它模拟真实软件团队的工作流程，将用户输入的模糊需求（如"帮我写一个贪吃蛇游戏"）自动转化为完整的：

- **产品需求文档 (PRD)**
- **技术架构设计**
- **可运行代码**
- **单元测试**
- **代码审查报告**

### 🎯 愿景

让任何人都能成为"产品经理"，只需描述想法，CodeForge 将自动完成从需求到代码的全流程。

---

## 🚩 核心痛点

CodeForge 旨在解决以下软件开发中的核心痛点：

### 1. 单Agent幻觉问题
- **问题**: 单一大型语言模型在生成长代码时容易产生幻觉（Hallucination），生成无法运行的代码或虚构不存在的API
- **解决方案**: 通过多Agent分工协作，每个Agent专注于单一任务，大幅提升代码准确性

### 2. 缺乏测试闭环
- **问题**: 传统AI代码生成缺乏"测试-修改"的闭环流程，生成的代码质量无法保证
- **解决方案**: 引入测试员Agent，自动编写测试用例并执行，失败则反馈给程序员修改，形成闭环

### 3. 需求理解偏差
- **问题**: 直接从模糊需求生成代码容易导致需求理解偏差
- **解决方案**: 引入产品经理Agent，将模糊需求拆解为清晰的PRD文档

### 4. 技术决策缺失
- **问题**: 生成代码时缺乏系统性的技术选型和架构设计
- **解决方案**: 引入架构师Agent，根据PRD设计合理的技术栈和目录结构

### 5. 代码质量无法保证
- **问题**: 自动生成的代码缺乏审查，可能存在安全漏洞和代码规范问题
- **解决方案**: 引入审稿人Agent，进行代码规范检查和安全审查

---

## 🔄 核心逻辑流

### 多Agent协作流程

```
用户需求 → PM → Architect → Coder → Tester
                                      ↓
                               (测试失败?)
                                      ↓
                    是 → 反馈给Coder重新修改 (循环)
                    否 → Reviewer → 输出结果
```

### 各角色职责

| Agent | 角色 | 职责 | 输入 | 输出 |
|-------|------|------|------|------|
| **PM** | 产品经理 | 将模糊需求转化为详细PRD | 用户原始需求 | PRD文档（功能列表、交互逻辑、验收标准） |
| **Architect** | 架构师 | 设计技术方案 | PRD文档 | 技术栈、目录结构、核心接口定义 |
| **Coder** | 程序员 | 编写可运行代码 | 架构设计 + 技术栈 | 完整代码文件 |
| **Tester** | 测试员 | 编写并执行测试 | 代码文件 + PRD | 测试用例、测试结果、错误反馈 |
| **Reviewer** | 审稿人 | 最终质量把关 | 代码 + 测试报告 | 审查报告、质量评级、发布确认 |

### 迭代机制

```
┌─────────────────────────────────────────────────────────────┐
│                    迭代控制流程                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   Coder 生成代码                                            │
│        ↓                                                    │
│   Tester 执行测试                                           │
│        ↓                                                    │
│   ┌──────────────┐                                         │
│   │ 测试通过？    │                                         │
│   └──────┬───────┘                                         │
│          │                                                  │
│    是 ←──┴──→ 否                                            │
│     │         │                                             │
│     │         ↓                                             │
│     │   迭代次数 < 最大次数？                                 │
│     │         │                                             │
│     │    是 ←─┴─→ 否                                        │
│     │     │         │                                       │
│     │     ↓         ↓                                       │
│     │  Coder修改   强制结束                                 │
│     │  (重试)                                              │
│     ↓                                                       │
│   Reviewer审查                                              │
│        ↓                                                    │
│   输出最终结果                                              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 状态机流转

CodeForge 使用 **LangGraph** 实现状态机式工作流编排：

```python
workflow = StateGraph(SharedState)

workflow.add_node("pm", pm_node)
workflow.add_node("architect", architect_node)
workflow.add_node("coder", coder_node)
workflow.add_node("tester", tester_node)
workflow.add_node("reviewer", reviewer_node)

workflow.add_edge("pm", "architect")
workflow.add_edge("architect", "coder")
workflow.add_edge("coder", "tester")
workflow.add_conditional_edges("tester", check_test_result, {
    "retry": "coder",
    "pass": "reviewer"
})
workflow.add_edge("reviewer", END)
```

---

## 🏗️ 技术架构

### 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| **Agent框架** | LangGraph | 状态机式Agent编排 |
| **LLM集成** | LangChain + OpenAI/Claude | 支持多LLM提供商 |
| **代码执行** | Docker | 隔离执行环境 |
| **CLI** | Click + Rich | 命令行界面 |
| **配置** | Pydantic + dotenv | 配置管理 |

### 项目结构

```
codeforge/
├── agents/              # Agent角色实现
│   ├── pm.py           # 产品经理
│   ├── architect.py    # 架构师
│   ├── coder.py        # 程序员
│   ├── tester.py       # 测试员
│   └── reviewer.py     # 审稿人
├── core/               # 核心模块
│   ├── state.py        # 共享状态定义
│   ├── base_agent.py   # Agent基类
│   └── workflow.py     # 工作流编排器
├── executors/          # 代码执行器
│   └── docker_executor.py  # Docker执行器
├── prompts/            # 提示词模板
│   └── templates.py    # 各Agent提示词
├── utils/              # 工具函数
│   ├── file_ops.py     # 文件操作
│   └── validators.py   # 代码验证
└── config.py           # 配置管理
```

### 共享状态设计

```python
class SharedState(TypedDict):
    user_requirement: str    # 用户原始需求
    prd: str                 # 产品需求文档
    tech_stack: str          # 技术栈选择
    project_structure: dict  # 项目目录结构
    code_files: dict         # 文件名 -> 代码内容
    test_results: dict       # 测试结果
    iteration_count: int     # 当前迭代次数
    test_feedback: str       # 测试反馈（用于循环修改）
    final_output: dict       # 最终输出
    errors: list             # 错误信息
```

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Docker（可选，用于代码执行）
- OpenAI API Key 或 Anthropic API Key

### 安装依赖

```bash
cd CodeForge
pip install -r requirements.txt
```

### 设置API密钥

```bash
# 使用 OpenAI
export OPENAI_API_KEY='your-api-key'

# 或使用 Anthropic
export ANTHROPIC_API_KEY='your-api-key'
```

### 运行方式

```bash
# CLI方式
python main.py "帮我写一个贪吃蛇游戏"

# 详细模式
python main.py "帮我写一个贪吃蛇游戏" --verbose

# 指定输出目录
python main.py "帮我写一个贪吃蛇游戏" --output ./myproject
```

---

## 💡 使用示例

### 示例1：简单计算器

```bash
python main.py "帮我写一个简单的计算器程序，支持加减乘除运算"
```

**输出结果：**
- PRD文档：定义计算器功能需求
- 代码文件：`calculator.py`
- 测试文件：`test_calculator.py`
- 审查报告：代码质量评级

### 示例2：待办事项应用

```bash
python main.py "帮我写一个命令行待办事项应用，支持添加、删除、查看、标记完成功能"
```

**输出结果：**
- PRD文档：详细的功能需求和交互流程
- 代码文件：`todo.py`
- 测试文件：`test_todo.py`
- 审查报告：安全检查和代码规范评估

---

## ⚙️ 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `OPENAI_API_KEY` | - | OpenAI API密钥 |
| `ANTHROPIC_API_KEY` | - | Anthropic API密钥 |
| `MODEL_NAME` | gpt-4 | 使用的模型名称 |
| `MAX_ITERATIONS` | 5 | 最大测试迭代次数 |
| `DOCKER_TIMEOUT` | 30 | Docker执行超时时间（秒） |
| `CODE_EXECUTION_ENABLED` | true | 是否启用代码执行 |
| `VERBOSE` | false | 是否输出详细日志 |
| `OUTPUT_DIR` | ./output | 默认输出目录 |

### 配置文件

```python
# codeforge/config.py
from dataclasses import dataclass

@dataclass
class Config:
    openai_api_key: str = None
    anthropic_api_key: str = None
    model_name: str = "gpt-4"
    max_iterations: int = 5
    docker_timeout: int = 30
    code_execution_enabled: bool = True
    verbose: bool = False
    output_dir: str = "./output"
```

---

## 🔧 扩展开发

### 添加自定义Agent

```python
from core.base_agent import BaseAgent
from core.state import SharedState

class MyCustomAgent(BaseAgent):
    def __init__(self, config=None):
        super().__init__(
            name="MyAgent",
            role="Custom Role",
            description="My custom agent",
            config=config
        )
    
    def act(self, state: SharedState) -> SharedState:
        # 实现自定义逻辑
        prompt = "Your prompt here"
        result = self.think(prompt)
        state["custom_output"] = result
        return state
```

### 扩展工作流

```python
from core.workflow import WorkflowOrchestrator
from langgraph.graph import StateGraph

class CustomWorkflow(WorkflowOrchestrator):
    def _build_graph(self) -> StateGraph:
        workflow = super()._build_graph()
        # 添加自定义节点
        workflow.add_node("my_agent", self._my_agent_node)
        # 连接到现有流程
        workflow.add_edge("reviewer", "my_agent")
        workflow.add_edge("my_agent", END)
        return workflow
```

---

## 📄 许可证

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**CodeForge** - 让AI帮你写代码，让创意快速落地 ✨