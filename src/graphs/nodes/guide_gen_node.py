"""
路书生成节点
将行程编排为精美的旅行路书PDF
"""
import os
import json
from datetime import datetime
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import GuideGenInput, GuideGenOutput


def guide_gen_node(
    state: GuideGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> GuideGenOutput:
    """
    title: 路书生成
    desc: 将行程整理为精美的旅行路书PDF，包含行程表、预算、地图、贴士
    integrations: 文档生成
    """
    ctx = runtime.context

    try:
        client = DocumentGenerationClient()

        # 构建Markdown内容
        markdown_content = _build_guide_markdown(state)

        # 生成PDF，标题使用英文
        safe_title = f"travel_guide_{state.destination}_{datetime.now().strftime('%Y%m%d')}"
        safe_title = "".join(c if c.isalnum() else "_" for c in safe_title)

        guide_url = client.create_pdf_from_markdown(markdown_content, safe_title)

        # 提取亮点
        highlights = _extract_highlights(state.plan)

        # 统计天数和活动数
        total_days = state.plan.get("total_days", 0) if isinstance(state.plan, dict) else 0
        daily_schedule = state.plan.get("daily_schedule", []) if isinstance(state.plan, dict) else []
        total_activities = sum(len(day.get("schedule", [])) for day in daily_schedule) if isinstance(daily_schedule, list) else 0

        return GuideGenOutput(
            guide_url=guide_url,
            highlights=highlights,
            total_days=total_days,
            total_activities=total_activities
        )

    except Exception as e:
        # 返回空结果让工作流继续
        return GuideGenOutput(
            guide_url="",
            highlights={},
            total_days=0,
            total_activities=0
        )


def _build_guide_markdown(state: GuideGenInput) -> str:
    """构建旅行路书Markdown内容"""
    plan = state.plan if isinstance(state.plan, dict) else {}
    destination = state.destination
    dates = state.dates
    budget = state.budget
    estimated_cost = state.estimated_cost
    within_budget = state.within_budget

    daily_schedule = plan.get("daily_schedule", [])
    recommendations = plan.get("recommendations", {})
    breakdown = plan.get("breakdown", {})

    # 计算费用分布
    flight_cost = breakdown.get("flight", 0)
    hotel_cost = breakdown.get("hotel", 0)
    attraction_cost = breakdown.get("attractions", 0)
    food_cost = breakdown.get("food", 0)

    # 构建Markdown
    lines = [
        f"# {destination}旅行路书",
        f"**{dates}**",
        "",
        "---",
        "",
        "## 行程概览",
        "",
        f"- **目的地**: {destination}",
        f"- **预算**: ¥{budget:,.0f}",
        f"- **预估总费用**: ¥{estimated_cost:,.0f}",
        f"- **预算状态**: {'✅ 预算内' if within_budget else '⚠️ 已优化'}",
        "",
        "## 费用分布",
        "",
        f"- 机票: ¥{flight_cost:,.0f}",
        f"- 酒店: ¥{hotel_cost:,.0f}",
        f"- 景点: ¥{attraction_cost:,.0f}",
        f"- 餐饮: ¥{food_cost:,.0f}",
        "",
        "---",
        "",
        "## 每日行程",
        "",
    ]

    # 添加每日行程
    if isinstance(daily_schedule, list):
        for day_info in daily_schedule:
            day_num = day_info.get("day", 0)
            date_str = day_info.get("date", "")
            theme = day_info.get("theme", "")
            daily_cost = day_info.get("daily_cost", 0)
            tips = day_info.get("tips", "")
            schedule_list = day_info.get("schedule", [])

            lines.append(f"### Day {day_num} | {date_str} | {theme}")
            lines.append("")
            lines.append(f"**当日预算**: ¥{daily_cost:,.0f}")
            lines.append("")

            if isinstance(schedule_list, list):
                for item in schedule_list:
                    time_str = item.get("time", "")
                    activity = item.get("activity", "")
                    cost = item.get("cost", 0)
                    lines.append(f"- **{time_str}** {activity} {'¥' + str(int(cost)) if cost > 0 else '免费'}")

            if tips:
                lines.append("")
                lines.append(f"> 💡 {tips}")

            lines.append("")

    # 添加推荐榜单
    lines.extend([
        "---",
        "",
        "## 推荐榜单",
        "",
    ])

    if isinstance(recommendations, dict):
        best_hotel = recommendations.get("best_hotel", "待定")
        must_try_food = recommendations.get("must_try_food", "待定")
        hidden_gem = recommendations.get("hidden_gem", "待定")

        if best_hotel:
            lines.append(f"- 🏨 **最佳酒店**: {best_hotel}")
        if must_try_food:
            lines.append(f"- 🍣 **必吃美食**: {must_try_food}")
        if hidden_gem:
            lines.append(f"- 💎 **隐藏宝藏**: {hidden_gem}")

    lines.extend([
        "",
        "---",
        "",
        "## 出行贴士",
        "",
        "- 建议提前购买旅游保险",
        "- 随身携带常用药品",
        "- 关注当地天气预报",
        "- 重要证件复印件备份",
        "",
        "---",
        "",
        "*本路书由AI旅行规划师生成*",
    ])

    return "\n".join(lines)


def _extract_highlights(plan: dict) -> dict:
    """提取行程亮点"""
    highlights = {}

    if isinstance(plan, dict):
        recommendations = plan.get("recommendations", {})
        if isinstance(recommendations, dict):
            highlights = {
                "best_hotel": recommendations.get("best_hotel", ""),
                "must_try_food": recommendations.get("must_try_food", ""),
                "hidden_gem": recommendations.get("hidden_gem", ""),
            }

    return highlights
