"""
酒店搜索节点
搜索酒店信息并返回结果
"""
import os
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.runtime_ctx.context import new_context
from graphs.state import HotelSearchInput, HotelSearchOutput


def hotel_search_node(
    state: HotelSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> HotelSearchOutput:
    """
    title: 酒店搜索
    desc: 搜索酒店信息，比较不同酒店的价格和星级
    integrations: Web Search
    """
    ctx = runtime.context
    params = state.parsed_params

    destination = params.get("destination", "")
    total_days = params.get("total_days", 5)
    budget = params.get("budget", 10000)

    # 构建搜索查询
    query = f"{destination}酒店推荐 性价比 2025"

    try:
        search_ctx = new_context(method="search.hotel")
        client = SearchClient(ctx=search_ctx)
        response = client.web_search(query=query, count=8, need_summary=True)

        hotel_info_lines = [f"搜索结果：{destination}酒店推荐\n"]

        if response.web_items:
            for item in response.web_items[:5]:
                title = item.title if hasattr(item, 'title') else ""
                snippet = item.snippet if hasattr(item, 'snippet') else ""
                if title:
                    hotel_info_lines.append(f"- {title}")
                if snippet:
                    hotel_info_lines.append(f"  {snippet[:100]}")
        else:
            hotel_info_lines.append("暂未找到酒店信息，请稍后重试。")

        # 添加预算参考
        avg_night_budget = budget * 0.3 / total_days if total_days > 0 else 200
        hotel_info_lines.append(f"\n预算参考：建议每晚预算 ¥{avg_night_budget:.0f}（共{total_days}晚）")

        hotel_info = "\n".join(hotel_info_lines)

    except Exception as e:
        hotel_info = f"酒店搜索遇到问题：{str(e)}。建议使用携程或Booking查看。"

    return HotelSearchOutput(hotel_info=hotel_info)
