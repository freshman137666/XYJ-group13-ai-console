from fastapi import APIRouter

from app.schemas import AnalysisQuery
from app.services.ai_analysis_service import answer_operations_question
from app.services.alert_service import build_alert_payload
from app.services.metrics_service import build_overview_payload


api_router = APIRouter()


@api_router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@api_router.get("/overview")
def overview() -> dict:
    return build_overview_payload()


@api_router.get("/alerts")
def alerts() -> dict:
    return build_alert_payload()


@api_router.get("/analysis/presets")
def analysis_presets() -> dict:
    return {
        "presets": [
            "最近7天订单量趋势如何？",
            "当前最需要关注的运营风险是什么？",
            "骑手活跃情况是否健康？",
            "投诉问题主要集中在哪些方面？",
            "平台现在最值得优先处理的三件事是什么？",
        ]
    }


@api_router.post("/analysis/query")
def analysis_query(payload: AnalysisQuery) -> dict:
    return answer_operations_question(payload.question)
