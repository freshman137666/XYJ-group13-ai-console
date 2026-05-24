import json

from app.services.ai_provider import generate_operations_brief
from app.services.alert_service import build_alert_payload
from app.services.metrics_service import build_overview_payload


PRESET_KEYWORDS = {
    "订单": "orders",
    "骑手": "riders",
    "投诉": "complaints",
    "风险": "risk",
    "运营": "operations",
    "建议": "operations",
}


def answer_operations_question(question: str) -> dict:
    intent = _detect_intent(question)
    overview = build_overview_payload()
    alerts = build_alert_payload()["alerts"]

    if intent == "orders":
        return _order_answer(question, overview)
    if intent == "riders":
        return _rider_answer(question, overview)
    if intent == "complaints":
        return _complaint_answer(question, overview, alerts)
    if intent in {"risk", "operations"}:
        return _operations_answer(question, overview, alerts)
    fallback = {
        "question": question,
        "intent": "unsupported",
        "summary": "当前 AI 助手仅支持平台运营分析问题。",
        "metrics": {},
        "insights": ["请围绕订单、骑手、投诉、运营风险或管理建议提问。"],
        "suggestions": ["可尝试提问：最近 7 天订单趋势如何？"],
    }
    return fallback


def _detect_intent(question: str) -> str:
    for keyword, intent in PRESET_KEYWORDS.items():
        if keyword in question:
            return intent
    return "operations"


def _order_answer(question: str, overview: dict) -> dict:
    metrics = overview["metrics"]
    return {
        "question": question,
        "intent": "orders",
        "summary": (
            f"当前累计订单 {metrics['total_orders']} 单，今日新增 {metrics['today_orders']} 单，"
            f"待接单 {metrics['pending_orders']} 单，已完成 {metrics['completed_orders']} 单。"
        ),
        "metrics": {
            "today_orders": metrics["today_orders"],
            "pending_orders": metrics["pending_orders"],
            "completed_orders": metrics["completed_orders"],
            "completion_rate": metrics["completion_rate"],
        },
        "insights": overview["insights"],
        "suggestions": overview["suggestions"],
    }


def _rider_answer(question: str, overview: dict) -> dict:
    metrics = overview["metrics"]
    return {
        "question": question,
        "intent": "riders",
        "summary": (
            f"当前共有 {metrics['total_riders']} 名骑手数据，活跃骑手 {metrics['active_riders']} 名，"
            f"可接单骑手 {metrics['available_riders']} 名，平均成功率 {metrics['avg_success_rate']:.2f}%。"
        ),
        "metrics": {
            "total_riders": metrics["total_riders"],
            "active_riders": metrics["active_riders"],
            "available_riders": metrics["available_riders"],
            "avg_success_rate": metrics["avg_success_rate"],
            "avg_rating": metrics["avg_rating"],
        },
        "insights": [
            "骑手活跃度直接影响待接单积压。",
            "成功率和评分可作为履约质量的基础参考。",
        ],
        "suggestions": overview["suggestions"],
    }


def _complaint_answer(question: str, overview: dict, alerts: list[dict]) -> dict:
    metrics = overview["metrics"]
    complaint_alerts = [a for a in alerts if a["type"] == "complaint"]
    return {
        "question": question,
        "intent": "complaints",
        "summary": (
            f"当前累计投诉 {metrics['total_complaints']} 单，未闭环投诉 {metrics['open_complaints']} 单，"
            f"整体投诉率 {metrics['complaint_rate']}%。"
        ),
        "metrics": {
            "total_complaints": metrics["total_complaints"],
            "open_complaints": metrics["open_complaints"],
            "complaint_rate": metrics["complaint_rate"],
        },
        "insights": [a["reason"] for a in complaint_alerts] or ["当前暂无高优先级投诉预警。"],
        "suggestions": [a["suggestion"] for a in complaint_alerts] or ["继续保持投诉闭环效率。"],
    }


def _operations_answer(question: str, overview: dict, alerts: list[dict]) -> dict:
    top_alerts = alerts[:3]
    fallback = {
        "question": question,
        "intent": "operations",
        "summary": overview["summary"],
        "metrics": overview["metrics"],
        "insights": [a["title"] for a in top_alerts] or overview["insights"],
        "suggestions": [a["suggestion"] for a in top_alerts] or overview["suggestions"],
    }
    system_prompt = (
        "你是乡村快递众包平台的运营分析助手。"
        "你只能基于提供的结构化运营数据回答。"
        "请输出 JSON，字段必须包含 summary、insights、suggestions。"
        "insights 和 suggestions 必须是字符串数组。"
    )
    user_prompt = (
        f"用户问题：{question}\n"
        f"运营概览：{json.dumps(overview, ensure_ascii=False)}\n"
        f"预警列表：{json.dumps(top_alerts, ensure_ascii=False)}\n"
        "请给出简洁中文运营结论。"
    )
    ai_result = generate_operations_brief(system_prompt, user_prompt, fallback)
    return {
        "question": question,
        "intent": "operations",
        "summary": ai_result.get("summary", fallback["summary"]),
        "metrics": overview["metrics"],
        "insights": ai_result.get("insights", fallback["insights"]),
        "suggestions": ai_result.get("suggestions", fallback["suggestions"]),
    }
