"""
景点搜索节点
搜索景点信息并返回结果
"""
import os
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.runtime_ctx.context import new_context
from graphs.state import AttractionSearchInput, AttractionSearchOutput


def attraction_search_node(
    state: AttractionSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AttractionSearchOutput:
    """
    title: 景点搜索
    desc: 搜索目的地热门景点，提供门票和时间信息
    integrations: Web Search
    """
    ctx = runtime.context
    params = state.parsed_params

    destination = params.get("destination", "")
    preference_types = params.get("preference_types", [])

    # 构建搜索查询
    pref_str = " ".join(preference_types) if preference_types else ""
    query = f"{destination}必去景点 {pref_str} 2025旅游攻略".strip()

    try:
        search_ctx = new_context(method="search.attraction")
        client = SearchClient(ctx=search_ctx)
        response = client.web_search(query=query, count=8, need_summary=True)

        attraction_info_lines = [f"搜索结果：{destination}热门景点\n"]

        if response.web_items:
            for item in response.web_items[:6]:
                title = item.title if hasattr(item, 'title') else ""
                snippet = item.snippet if hasattr(item, 'snippet') else ""
                if title:
                    attraction_info_lines.append(f"- {title}")
                if snippet:
                    attraction_info_lines.append(f"  {snippet[:100]}")
        else:
            attraction_info_lines.append("暂未找到景点信息，请稍后重试。")

        attraction_info_lines.append("\n建议：景点门票建议提前在官网或平台预订，可节省排队时间。")

        attraction_info = "\n".join(attraction_info_lines)

    except Exception as e:
        attraction_info = f"景点搜索遇到问题：{str(e)}。建议使用马蜂窝或TripAdvisor查看景点攻略。"

    return AttractionSearchOutput(attraction_info=attraction_info)
