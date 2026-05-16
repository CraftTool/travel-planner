# AI 旅行规划师 - 项目结构索引

## 项目概述
- **名称**: AI 旅行规划师
- **功能**: 输入目的地、预算、日期和偏好，自动搜索航班酒店景点美食，编排完整行程并生成旅行路书PDF

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| input_parse | `nodes/input_parse_node.py` | task | 解析用户输入，提取目的地、预算、日期、偏好等结构化参数 | - |
| flight_search | `nodes/flight_search_node.py` | task | 搜索航班信息，比较价格和时间 | - |
| hotel_search | `nodes/hotel_search_node.py` | task | 搜索酒店信息，比较价格和星级 | - |
| attraction_search | `nodes/attraction_search_node.py` | task | 搜索热门景点，提供门票和时间信息 | - |
| food_search | `nodes/food_search_node.py` | task | 搜索特色美食和餐厅推荐 | - |
| itinerary_plan | `nodes/itinerary_plan_node.py` | agent | 综合搜索结果编排完整行程，估算费用 | `config/itinerary_plan_llm_cfg.json` |
| budget_judge | `nodes/budget_judge_node.py` | condition | 判断预估费用是否超出预算 | - |
| downgrade_plan | `nodes/downgrade_plan_node.py` | agent | 生成预算友好型替代方案 | `config/downgrade_plan_llm_cfg.json` |
| guide_gen | `nodes/guide_gen_node.py` | task | 将行程整理为精美的旅行路书PDF | - |

**类型说明**: task(任务节点) / agent(大模型) / condition(条件分支)

## 技能使用
- 节点`flight_search`, `hotel_search`, `attraction_search`, `food_search`使用技能 **Web Search**
- 节点`itinerary_plan`, `downgrade_plan`使用技能 **LLM**
- 节点`guide_gen`使用技能 **Document Generation**

## 工作流结构
```
输入节点 (input_parse)
    │
    ├──→ 航班搜索 (flight_search)
    ├──→ 酒店搜索 (hotel_search)
    ├──→ 景点搜索 (attraction_search)
    └──→ 美食搜索 (food_search)
            │
            ▼
    行程编排 (itinerary_plan) [LLM]
            │
            ▼
    预算判断 (budget_judge) [条件分支]
            │
    ┌───────┴───────┐
    │               │
    ▼               ▼
降级方案        生成路书
(downgrade)    (guide_gen)
    │               │
    └───────┬───────┘
            │
            ▼
        输出结果
```

## 输入输出
**输入**:
```json
{
  "destination": "东京",
  "budget": 10000,
  "dates": "2025-05-20 ~ 2025-05-24",
  "preferences": "美食爱好者"
}
```

**输出**:
```json
{
  "destination": "东京",
  "dates": "2025-05-20 ~ 2025-05-24",
  "budget": 10000,
  "estimated_cost": 9820,
  "within_budget": true,
  "guide_url": "https://...",
  "highlights": {
    "best_hotel": "...",
    "must_try_food": "...",
    "hidden_gem": "..."
  },
  "total_days": 5,
  "total_activities": 20
}
```
