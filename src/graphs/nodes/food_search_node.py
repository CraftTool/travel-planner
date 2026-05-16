"""
美食搜索节点
搜索美食信息并返回结果
"""
import os
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.runtime_ctx.context import new_context
from graphs.state import FoodSearchInput, FoodSearchOutput


def food_search_node(
    state: FoodSearchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FoodSearchOutput:
    """
    title: 美食搜索
    desc: 搜索目的地特色美食和餐厅推荐
    integrations: Web Search
    """
    ctx = runtime.context
    params = state.parsed_params

    destination = params.get("destination", "")

    # 构建搜索查询
    query = f"{destination}必吃美食 餐厅推荐 2025"

    try:
        search_ctx = new_context(method="search.food")
        client = SearchClient(ctx=search_ctx)
        response = client.web_search(query=query, count=8, need_summary=True)

        food_info_lines = [f"搜索结果：{destination}美食推荐\n"]

        if response.web_items:
            for item in response.web_items[:5]:
                title = item.title if hasattr(item, 'title') else ""
                snippet = item.snippet if hasattr(item, 'snippet') else ""
                if title:
                    food_info_lines.append(f"- {title}")
                if snippet:
                    food_info_lines.append(f"  {snippet[:100]}")
        else:
            food_info_lines.append("暂未找到美食信息，请稍后重试。")

        food_info_lines.append("\n温馨提示：当地美食体验是旅行的重要组成部分，建议尝试街头小吃和当地市场。")

        food_info = "\n".join(food_info_lines)

    except Exception as e:
        food_info = f"美食搜索遇到问题：{str(e)}。建议使用大众点评或Yelp查看餐厅评价。"

    return FoodSearchOutput(food_info=food_info)
