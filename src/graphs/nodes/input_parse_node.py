"""
输入解析节点
解析用户输入，提取结构化旅行参数
"""
import os
import json
import re
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import InputParseInput, InputParseOutput


def input_parse_node(
    state: InputParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InputParseOutput:
    """
    title: 输入解析
    desc: 解析用户输入，提取目的地、预算、日期、偏好等结构化旅行参数
    integrations:
    """
    ctx = runtime.context

    destination = state.destination.strip()
    budget = state.budget
    dates = state.dates.strip()
    preferences = state.preferences.strip() if state.preferences else ""

    # 解析日期范围
    date_match = re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})\s*[~-]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})', dates)
    if date_match:
        start_date = date_match.group(1).replace('/', '-')
        end_date = date_match.group(2).replace('/', '-')
    else:
        start_date = ""
        end_date = ""

    # 计算天数
    try:
        from datetime import datetime
        if start_date and end_date:
            d1 = datetime.strptime(start_date, "%Y-%m-%d")
            d2 = datetime.strptime(end_date, "%Y-%m-%d")
            total_days = (d2 - d1).days + 1
        else:
            total_days = 5  # 默认5天
    except Exception:
        total_days = 5

    # 解析偏好
    preference_keywords = {
        "美食": ["美食", "吃货", "餐厅", "小吃"],
        "购物": ["购物", "逛街", "商场", "免税"],
        "文化": ["文化", "历史", "博物馆", "古迹"],
        "自然": ["自然", "风景", "公园", "海滩"],
        "亲子": ["亲子", "家庭", "儿童", "乐园"],
    }

    matched_preferences = []
    for pref_type, keywords in preference_keywords.items():
        if any(kw in preferences for kw in keywords):
            matched_preferences.append(pref_type)

    parsed_params: Dict[str, Any] = {
        "destination": destination,
        "budget": budget,
        "start_date": start_date,
        "end_date": end_date,
        "total_days": total_days,
        "preferences": preferences,
        "preference_types": matched_preferences if matched_preferences else ["常规"],
        "travel_style": "常规" if not matched_preferences else matched_preferences[0],
    }

    return InputParseOutput(parsed_params=parsed_params)
