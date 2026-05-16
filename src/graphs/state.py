"""
旅行规划师工作流 - 状态定义
定义全局状态、图的出入参、各节点的独立出入参
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class GraphInput(BaseModel):
    """工作流输入"""
    destination: str = Field(..., description="旅行目的地")
    budget: float = Field(..., description="预算金额（元）")
    dates: str = Field(..., description="出行日期范围，格式如 2025-05-20 ~ 2025-05-24")
    preferences: str = Field(default="", description="用户偏好，如美食爱好者、亲子游等")


class GraphOutput(BaseModel):
    """工作流输出"""
    destination: str = Field(..., description="旅行目的地")
    dates: str = Field(..., description="出行日期范围")
    budget: float = Field(..., description="预算金额")
    estimated_cost: float = Field(..., description="预估总费用")
    within_budget: bool = Field(..., description="是否在预算内")
    guide_url: str = Field(default="", description="旅行路书PDF的URL")
    highlights: Dict[str, str] = Field(default={}, description="亮点推荐")
    total_days: int = Field(default=0, description="总天数")
    total_activities: int = Field(default=0, description="总活动数")


class GlobalState(BaseModel):
    """全局状态"""
    # 输入参数
    destination: str = Field(default="", description="旅行目的地")
    budget: float = Field(default=0.0, description="预算金额")
    dates: str = Field(default="", description="出行日期范围")
    preferences: str = Field(default="", description="用户偏好")

    # 解析后的参数
    parsed_params: Dict[str, Any] = Field(default={}, description="解析后的旅行参数")

    # 4路搜索结果
    flight_info: str = Field(default="", description="航班搜索结果")
    hotel_info: str = Field(default="", description="酒店搜索结果")
    attraction_info: str = Field(default="", description="景点搜索结果")
    food_info: str = Field(default="", description="美食搜索结果")

    # 行程编排结果
    plan: Dict[str, Any] = Field(default={}, description="行程安排")
    estimated_cost: float = Field(default=0.0, description="预估总费用")
    within_budget: bool = Field(default=True, description="是否在预算内")

    # 降级方案
    downgraded_plan: Dict[str, Any] = Field(default={}, description="降级后的方案")

    # 最终输出
    guide_url: str = Field(default="", description="旅行路书URL")
    highlights: Dict[str, str] = Field(default={}, description="亮点推荐")
    total_days: int = Field(default=0, description="总天数")
    total_activities: int = Field(default=0, description="总活动数")


# ==================== 节点出入参定义 ====================

class InputParseInput(BaseModel):
    """输入解析节点输入"""
    destination: str = Field(..., description="旅行目的地")
    budget: float = Field(..., description="预算金额")
    dates: str = Field(..., description="出行日期范围")
    preferences: str = Field(default="", description="用户偏好")


class InputParseOutput(BaseModel):
    """输入解析节点输出"""
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数，包含目的地、预算、日期等结构化信息")


class FlightSearchInput(BaseModel):
    """航班搜索节点输入"""
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数")


class FlightSearchOutput(BaseModel):
    """航班搜索节点输出"""
    flight_info: str = Field(..., description="航班搜索结果，包含多个航班选项及价格")


class HotelSearchInput(BaseModel):
    """酒店搜索节点输入"""
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数")


class HotelSearchOutput(BaseModel):
    """酒店搜索节点输出"""
    hotel_info: str = Field(..., description="酒店搜索结果，包含多个酒店选项及价格")


class AttractionSearchInput(BaseModel):
    """景点搜索节点输入"""
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数")


class AttractionSearchOutput(BaseModel):
    """景点搜索节点输出"""
    attraction_info: str = Field(..., description="景点搜索结果，包含景点名称、门票、时间等信息")


class FoodSearchInput(BaseModel):
    """美食搜索节点输入"""
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数")


class FoodSearchOutput(BaseModel):
    """美食搜索节点输出"""
    food_info: str = Field(..., description="美食搜索结果，包含餐厅推荐及人均消费")


class ItineraryPlanInput(BaseModel):
    """行程编排节点输入"""
    flight_info: str = Field(..., description="航班搜索结果")
    hotel_info: str = Field(..., description="酒店搜索结果")
    attraction_info: str = Field(..., description="景点搜索结果")
    food_info: str = Field(..., description="美食搜索结果")
    parsed_params: Dict[str, Any] = Field(..., description="解析后的旅行参数")


class ItineraryPlanOutput(BaseModel):
    """行程编排节点输出"""
    plan: Dict[str, Any] = Field(..., description="完整行程安排")
    estimated_cost: float = Field(..., description="预估总费用")
    within_budget: bool = Field(..., description="是否在预算内")


class BudgetJudgeInput(BaseModel):
    """预算判断节点输入"""
    estimated_cost: float = Field(..., description="预估总费用")
    budget: float = Field(..., description="预算金额")


class DowngradePlanInput(BaseModel):
    """降级方案节点输入"""
    plan: Dict[str, Any] = Field(..., description="原始行程安排")
    budget: float = Field(..., description="预算金额")


class DowngradePlanOutput(BaseModel):
    """降级方案节点输出"""
    downgraded_plan: Dict[str, Any] = Field(..., description="降级后的行程安排")


class GuideGenInput(BaseModel):
    """路书生成节点输入"""
    plan: Dict[str, Any] = Field(..., description="行程安排（原始或降级后）")
    destination: str = Field(..., description="目的地")
    dates: str = Field(..., description="日期范围")
    budget: float = Field(..., description="预算")
    estimated_cost: float = Field(..., description="预估费用")
    within_budget: bool = Field(..., description="是否在预算内")


class GuideGenOutput(BaseModel):
    """路书生成节点输出"""
    guide_url: str = Field(..., description="旅行路书PDF的URL")
    highlights: Dict[str, str] = Field(default={}, description="亮点推荐")
    total_days: int = Field(default=0, description="总天数")
    total_activities: int = Field(default=0, description="总活动数")
