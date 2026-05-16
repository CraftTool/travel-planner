"""
航班搜索节点
搜索航班信息并返回结果
"""
import os
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.runtime_ctx.context import new_context
from graphs.state import FlightSearchInput, FlightSearchOutput


def flight_search_node(
    state: FlightSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FlightSearchOutput:
    """
    title: 航班搜索
    desc: 搜索航班信息，比较不同航空公司的价格和时间
    integrations: Web Search
    """
    ctx = runtime.context
    params = state.parsed_params

    destination = params.get("destination", "")
    start_date = params.get("start_date", "")
    end_date = params.get("end_date", "")

    # 构建搜索查询
    query = f"{destination}航班 机票价格 {start_date} {end_date} 2025"
    if not start_date:
        query = f"{destination}航班 机票价格 2025"

    try:
        search_ctx = new_context(method="search.flight")
        client = SearchClient(ctx=search_ctx)
        response = client.web_search(query=query, count=8, need_summary=True)

        flight_info_lines = [f"搜索结果：前往{destination}的航班信息\n"]

        if response.web_items:
            for item in response.web_items[:5]:
                title = item.title if hasattr(item, 'title') else ""
                snippet = item.snippet if hasattr(item, 'snippet') else ""
                site = item.site_name if hasattr(item, 'site_name') else ""
                if title:
                    flight_info_lines.append(f"- {title}")
                if snippet:
                    flight_info_lines.append(f"  {snippet[:100]}")
        else:
            flight_info_lines.append("暂未找到航班信息，请稍后重试。")

        flight_info = "\n".join(flight_info_lines)

    except Exception as e:
        flight_info = f"航班搜索遇到问题：{str(e)}。建议直接访问航空公司官网查询。"

    return FlightSearchOutput(flight_info=flight_info)
