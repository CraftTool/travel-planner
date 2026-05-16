"""
旅行规划师工作流 - 主图编排
定义工作流的图结构，包括节点、边、条件分支等
"""
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    InputParseInput,
    FlightSearchInput,
    HotelSearchInput,
    AttractionSearchInput,
    FoodSearchInput,
    ItineraryPlanInput,
    BudgetJudgeInput,
    DowngradePlanInput,
    GuideGenInput,
)

# 导入节点函数
from graphs.nodes.input_parse_node import input_parse_node
from graphs.nodes.flight_search_node import flight_search_node
from graphs.nodes.hotel_search_node import hotel_search_node
from graphs.nodes.attraction_search_node import attraction_search_node
from graphs.nodes.food_search_node import food_search_node
from graphs.nodes.itinerary_plan_node import itinerary_plan_node
from graphs.nodes.budget_judge_node import budget_judge_node
from graphs.nodes.downgrade_plan_node import downgrade_plan_node
from graphs.nodes.guide_gen_node import guide_gen_node


def should_downgrade(state: BudgetJudgeInput) -> str:
    """
    title: 预算判断
    desc: 检查行程总费用是否超出预算，超预算则生成降级方案
    """
    if state.estimated_cost > state.budget:
        return "降级方案"
    return "生成路书"


# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
builder.add_node("input_parse", input_parse_node)
builder.add_node("flight_search", flight_search_node)
builder.add_node("hotel_search", hotel_search_node)
builder.add_node("attraction_search", attraction_search_node)
builder.add_node("food_search", food_search_node)
builder.add_node("itinerary_plan", itinerary_plan_node, metadata={"type": "agent", "llm_cfg": "config/itinerary_plan_llm_cfg.json"})
builder.add_node("downgrade_plan", downgrade_plan_node, metadata={"type": "agent", "llm_cfg": "config/downgrade_plan_llm_cfg.json"})
builder.add_node("guide_gen", guide_gen_node)

# 设置入口点
builder.set_entry_point("input_parse")

# input_parse -> 4路并行搜索
builder.add_edge("input_parse", "flight_search")
builder.add_edge("input_parse", "hotel_search")
builder.add_edge("input_parse", "attraction_search")
builder.add_edge("input_parse", "food_search")

# 4路并行搜索 -> itinerary_plan（汇聚，使用列表一次性添加）
builder.add_edge(["flight_search", "hotel_search", "attraction_search", "food_search"], "itinerary_plan")

# 条件分支：预算判断
builder.add_conditional_edges(
    source="itinerary_plan",
    path=should_downgrade,
    path_map={
        "降级方案": "downgrade_plan",
        "生成路书": "guide_gen"
    }
)

# 降级方案 -> 路书生成
builder.add_edge("downgrade_plan", "guide_gen")

# 路书生成 -> 结束
builder.add_edge("guide_gen", END)

# 编译图
main_graph = builder.compile()
