# AI 旅行规划师

基于 LangGraph 的智能旅行规划工作流，输入目的地、预算、日期和偏好，自动完成旅行规划并生成精美路书 PDF。

## 功能特性

- 🌍 **目的地输入** - 支持全球热门旅行目的地
- 💰 **预算控制** - 智能预算管理和费用估算
- ✈️ **4路并行搜索** - 航班、酒店、景点、美食同时搜索
- 📅 **智能行程编排** - AI 编排每日活动安排
- ⚡ **条件降级** - 超预算自动生成经济型替代方案
- 📄 **精美路书** - 自动生成可下载的旅行路书 PDF

## 工作流架构

```
输入节点 (input_parse)
    │
    ├──→ 航班搜索 (flight_search)
    ├──→ 酒店搜索 (hotel_search)
    ├──→ 景点搜索 (attraction_search)
    └──→ 美食搜索 (food_search)
            │ 4路并行 Web Search
            ▼
    行程编排 (itinerary_plan) [LLM]
            │
            ▼
    预算判断 (budget_judge) [条件分支]
            │
    ┌───────┴───────┐
    ▼               ▼
降级方案        生成路书
(downgrade)    (guide_gen)
    │               │
    └───────┬───────┘
            ▼
        输出 PDF 路书
```

## 使用方法

### 运行完整工作流

```bash
bash scripts/local_run.sh -m flow
```

### 发送 API 请求

```bash
bash scripts/http_run.sh -m http -p 5000
```

### 输入参数示例

```json
{
  "destination": "东京",
  "budget": 10000,
  "dates": "2025-05-20 ~ 2025-05-24",
  "preferences": "美食爱好者"
}
```

### 返回结果示例

```json
{
  "destination": "东京",
  "dates": "2025-05-20 ~ 2025-05-24",
  "budget": 10000,
  "estimated_cost": 9820,
  "within_budget": true,
  "guide_url": "https://...",
  "highlights": {
    "best_hotel": "东京浅草站美满如家酒店",
    "must_try_food": "江户前寿司、鳗鱼三吃",
    "hidden_gem": "上野阿美横町平价美食市场"
  },
  "total_days": 5,
  "total_activities": 20
}
```

## 项目结构

```
├── config/                    # LLM 配置文件
│   ├── itinerary_plan_llm_cfg.json
│   └── downgrade_plan_llm_cfg.json
├── src/
│   └── graphs/
│       ├── state.py          # 状态定义
│       ├── graph.py          # 主图编排
│       └── nodes/            # 节点实现
│           ├── input_parse_node.py
│           ├── flight_search_node.py
│           ├── hotel_search_node.py
│           ├── attraction_search_node.py
│           ├── food_search_node.py
│           ├── itinerary_plan_node.py
│           ├── budget_judge_node.py
│           ├── downgrade_plan_node.py
│           └── guide_gen_node.py
└── AGENTS.md                  # 项目索引文档
```

## 依赖技能

- **Web Search** - 航班、酒店、景点、美食搜索
- **LLM** - 行程编排和降级方案生成
- **Document Generation** - 旅行路书 PDF 生成
