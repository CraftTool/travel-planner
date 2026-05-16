"""
降级方案节点
当预算超支时，生成经济型替代方案
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import new_context
from graphs.state import DowngradePlanInput, DowngradePlanOutput


def downgrade_plan_node(
    state: DowngradePlanInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DowngradePlanOutput:
    """
    title: 降级方案
    desc: 生成预算友好的替代方案，包含经济型酒店、免费景点、公共交通等
    integrations: 大语言模型
    """
    ctx = runtime.context

    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), "config/downgrade_plan_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)

    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")

    # 将plan转为JSON字符串
    plan_json = json.dumps(state.plan, ensure_ascii=False)

    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "plan": plan_json,
        "budget": state.budget,
    })

    try:
        llm_ctx = new_context(method="invoke")
        client = LLMClient(ctx=llm_ctx)

        messages = [
            SystemMessage(content=sp),
            HumanMessage(content=user_prompt)
        ]

        response = client.invoke(
            messages=messages,
            model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
            temperature=llm_config.get("temperature", 0.3),
            top_p=llm_config.get("top_p", 0),
            max_completion_tokens=llm_config.get("max_completion_tokens", 4000),
            thinking=llm_config.get("thinking", "disabled"),
        )

        # 解析LLM返回的JSON
        content = response.content if isinstance(response.content, str) else ""
        content = content.strip()

        # 提取JSON
        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            content = content[start:end].strip()
        elif "```" in content:
            start = content.find("```") + 3
            end = content.find("```", start)
            content = content[start:end].strip()

        result = json.loads(content)
        downgraded_plan = result.get("downgraded_plan", {})

        return DowngradePlanOutput(downgraded_plan=downgraded_plan)

    except json.JSONDecodeError:
        # 如果JSON解析失败，返回原始计划
        return DowngradePlanOutput(downgraded_plan=state.plan)
    except Exception:
        return DowngradePlanOutput(downgraded_plan=state.plan)
