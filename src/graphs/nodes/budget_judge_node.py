"""
预算判断节点
判断行程费用是否超出预算
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import BudgetJudgeInput


def budget_judge_node(
    state: BudgetJudgeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> str:
    """
    title: 预算判断
    desc: 检查行程总费用是否超出预算，超预算则生成降级方案
    integrations:
    """
    ctx = runtime.context

    if state.estimated_cost > state.budget:
        return "降级方案"
    return "生成路书"
