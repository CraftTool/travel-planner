"""
行程编排节点
综合4路搜索结果，使用LLM编排完整行程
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
from graphs.state import ItineraryPlanInput, ItineraryPlanOutput


def itinerary_plan_node(
    state: ItineraryPlanInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ItineraryPlanOutput:
    """
    title: 行程编排
    desc: 综合航班、酒店、景点、美食搜索结果，编排完整旅行行程并估算费用
    integrations: 大语言模型
    """
    ctx = runtime.context

    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), "config/itinerary_plan_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)

    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")

    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "destination": state.parsed_params.get("destination", ""),
        "budget": state.parsed_params.get("budget", 0),
        "total_days": state.parsed_params.get("total_days", 5),
        "start_date": state.parsed_params.get("start_date", ""),
        "end_date": state.parsed_params.get("end_date", ""),
        "preferences": state.parsed_params.get("preferences", ""),
        "flight_info": state.flight_info,
        "hotel_info": state.hotel_info,
        "attraction_info": state.attraction_info,
        "food_info": state.food_info,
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
            model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
            temperature=llm_config.get("temperature", 0.5),
            top_p=llm_config.get("top_p", 0),
            max_completion_tokens=llm_config.get("max_completion_tokens", 8000),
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

        plan = result.get("plan", {})
        estimated_cost = result.get("estimated_cost", 0.0)
        within_budget = result.get("within_budget", True)

        return ItineraryPlanOutput(
            plan=plan,
            estimated_cost=estimated_cost,
            within_budget=within_budget
        )

    except json.JSONDecodeError as e:
        # 如果JSON解析失败，返回基础行程
        fallback_plan = {
            "destination": state.parsed_params.get("destination", ""),
            "total_days": state.parsed_params.get("total_days", 5),
            "estimated_cost": state.parsed_params.get("budget", 5000),
            "daily_schedule": [],
            "recommendations": {}
        }
        return ItineraryPlanOutput(
            plan=fallback_plan,
            estimated_cost=state.parsed_params.get("budget", 5000),
            within_budget=True
        )
    except Exception as e:
        fallback_plan = {
            "destination": state.parsed_params.get("destination", ""),
            "total_days": state.parsed_params.get("total_days", 5),
            "estimated_cost": state.parsed_params.get("budget", 5000),
            "daily_schedule": [],
            "recommendations": {}
        }
        return ItineraryPlanOutput(
            plan=fallback_plan,
            estimated_cost=state.parsed_params.get("budget", 5000),
            within_budget=True
        )
