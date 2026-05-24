from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.alert_service import build_alert_payload
from app.services.metrics_service import build_overview_payload

APP_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))
web_router = APIRouter()

PRESET_GROUPS = [
    {
        "title": "订单分析",
        "hint": "趋势、积压、履约效率",
        "questions": [
            "最近7天订单量趋势如何？",
            "当前待接单压力大吗？",
        ],
    },
    {
        "title": "骑手分析",
        "hint": "活跃度、运力、完成率",
        "questions": [
            "骑手活跃情况是否健康？",
            "当前运力是否足够支撑待接单？",
        ],
    },
    {
        "title": "投诉分析",
        "hint": "投诉量、问题聚集、闭环效率",
        "questions": [
            "投诉问题主要集中在哪些方面？",
            "当前开放投诉是否存在风险？",
        ],
    },
    {
        "title": "综合运营",
        "hint": "风险、优先级、行动建议",
        "questions": [
            "当前最需要关注的运营风险是什么？",
            "平台现在最值得优先处理的三件事是什么？",
        ],
    },
]


@web_router.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    overview = build_overview_payload()
    alerts = build_alert_payload()
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "overview": overview,
            "alerts": alerts["alerts"][:5],
            "page": "dashboard",
        },
    )


@web_router.get("/alerts", response_class=HTMLResponse)
def alerts_page(request: Request):
    alerts = build_alert_payload()
    return templates.TemplateResponse(
        request,
        "alerts.html",
        {
            "alerts": alerts["alerts"],
            "page": "alerts",
        },
    )


@web_router.get("/analysis", response_class=HTMLResponse)
def analysis_page(request: Request):
    overview = build_overview_payload()
    alerts = build_alert_payload()["alerts"]
    high_alerts = [alert for alert in alerts if alert["level"] == "high"]
    medium_alerts = [alert for alert in alerts if alert["level"] == "medium"]
    return templates.TemplateResponse(
        request,
        "analysis.html",
        {
            "preset_groups": PRESET_GROUPS,
            "analysis_context": {
                "total_orders": overview["metrics"]["total_orders"],
                "pending_orders": overview["metrics"]["pending_orders"],
                "active_riders": overview["metrics"]["active_riders"],
                "open_complaints": overview["metrics"]["open_complaints"],
                "high_alert_count": len(high_alerts),
                "medium_alert_count": len(medium_alerts),
            },
            "page": "analysis",
        },
    )
