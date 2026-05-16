# CodeForge - 自动化软件开发团队

## 1. 项目概述

**项目愿景**：用户输入模糊需求（如"帮我写一个贪吃蛇游戏"），系统自动输出完整的设计文档、代码、测试用例和部署脚本。

**核心价值**：模拟真实软件团队的多Agent协作流程，通过"PM→架构师→程序员↔测试员（循环）→审稿人"的工作流，将模糊需求转化为高质量代码。

## 2. 技术架构

### 2.1 技术栈
- **Agent框架**: LangGraph (基于LangChain的下一代Agent框架，提供状态机式的Agent编排)
- **LLM**: OpenAI GPT-4 / Claude 3
- **代码执行**: Docker容器化执行环境
- **语言**: Python 3.10+

### 2.2 核心组件

```
CodeForge/
├── core/                    # 核心模块
│   ├── __init__.py
│   ├── state.py            # 共享状态定义
│   ├── base_agent.py       # Agent基类
│   └── workflow.py         # 工作流编排
├── agents/                  # 各角色Agent
│   ├── __init__.py
│   ├── pm.py               # 产品经理
│   ├── architect.py        # 架构师
│   ├── coder.py            # 程序员
│   ├── tester.py           # 测试员
│   └── reviewer.py         # 审稿人
├── executors/              # 代码执行器
│   ├── __init__.py
│   └── docker_executor.py  # Docker执行器
├── prompts/                # 提示词模板
│   ├── __init__.py
│   └── templates.py       # 各Agent提示词
├── utils/                  # 工具函数
│   ├── __init__.py
│   ├── file_ops.py         # 文件操作
│   └── validators.py       # 验证器
├── config.py              # 配置文件
├── main.py                # CLI入口
├── spec.md                # 本文档
└── requirements.txt       # 依赖
```

## 3. Agent设计

### 3.1 共享状态 (SharedState)

```python
class SharedState(TypedDict):
    user_requirement: str                    # 用户原始需求
    prd: str                                # 产品需求文档
    tech_stack: str                          # 技术栈选择
    project_structure: dict                 # 项目目录结构
    core_interfaces: list[str]              # 核心接口定义
    code_files: dict[str, str]              # 文件名 -> 代码内容
    test_results: dict                       # 测试结果
    iteration_count: int                    # 当前迭代次数
    messages: list[dict]                    # 通信历史
    final_output: dict                      # 最终输出
    errors: list[str]                        # 错误信息
```

### 3.2 各Agent职责

#### PM (Product Manager)
- **输入**: 用户原始需求
- **输出**: 详细的PRD文档，包含功能列表、UI交互逻辑、用户故事
- **提示词策略**: 引导用户明确需求边界，拆分功能点

#### Architect
- **输入**: PRD文档
- **输出**: 技术栈建议、目录结构、核心类/函数接口
- **提示词策略**: 强调可扩展性、可测试性、最佳实践

#### Coder
- **输入**: 架构设计、技术栈
- **输出**: 完整代码文件
- **提示词策略**: 生成高质量、生产级别的代码

#### Tester
- **输入**: 代码文件、PRD
- **输出**: 测试用例、测试结果
- **工作模式**: 如果测试失败，将错误信息反馈给Coder进行修改（循环直到通过）

#### Reviewer
- **输入**: 最终代码、测试报告
- **输出**: 代码审查报告、安全检查、最终确认
- **提示词策略**: 严格把关代码规范、安全性、最佳实践

### 3.3 Agent基类设计

```python
class BaseAgent(ABC):
    name: str
    role: str
    description: str

    @abstractmethod
    def act(self, state: SharedState) -> SharedState:
        pass

    def think(self, prompt: str) -> str:
        # 调用LLM生成响应
        pass
```

## 4. 工作流设计

### 4.1 状态机流转

```
START → PM → Architect → Coder → Tester
                                    ↓
                              (测试失败?)
                                    ↓
                    是 → 反馈给Coder重新修改
                    否 → Reviewer → END
```

### 4.2 迭代控制
- 最大迭代次数: 5次（防止无限循环）
- 每轮迭代增加iteration_count
- 当iteration_count > 5时，强制结束并输出当前状态

### 4.3 LangGraph状态图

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
workflow.add_edge("reviewer", "END")
```

## 5. 代码执行环境

### 5.1 Docker执行器
- 使用Docker容器隔离执行代码
- 支持多种语言: Python, JavaScript, TypeScript, Java, Go
- 挂载临时目录存储代码文件
- 捕获stdout/stderr输出

### 5.2 执行流程
1. 创建临时目录
2. 写入代码文件
3. 根据语言选择Docker镜像
4. 执行代码并捕获结果
5. 清理临时目录

## 6. 输出格式

### 6.1 最终输出结构
```json
{
    "requirement": "用户原始需求",
    "prd": "产品需求文档",
    "tech_stack": "技术栈",
    "project_structure": "目录结构",
    "code_files": {
        "main.py": "代码内容",
        "test_main.py": "测试代码"
    },
    "test_results": {
        "passed": true,
        "output": "测试输出"
    },
    "review_report": "审查报告",
    "status": "success" // 或 "failed_with_errors"
}
```

## 7. CLI接口

```bash
# 基本用法
python main.py "帮我写一个贪吃蛇游戏"

# 详细输出模式
python main.py "帮我写一个贪吃蛇游戏" --verbose

# 指定输出目录
python main.py "帮我写一个贪吃蛇游戏" --output ./output
```

## 8. 错误处理

- **LLM调用失败**: 重试3次，间隔2秒
- **代码执行超时**: 30秒超时限制
- **Docker不可用**: 回退到本地执行（如果安全）
- **迭代超限**: 输出当前状态并终止

## 9. 安全考虑

- 代码在Docker容器中隔离执行
- 禁止执行危险系统命令
- 限制文件系统访问范围
- 代码审查阶段检查安全漏洞
