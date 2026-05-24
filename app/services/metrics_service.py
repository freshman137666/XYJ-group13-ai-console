from datetime import datetime, timedelta

from app.db import fetch_all, fetch_one


STATUS_LABELS = {
    0: "待接单",
    1: "已接单",
    2: "已取件",
    3: "配送中",
    4: "已完成",
    5: "已取消",
    6: "异常",
}


def build_overview_payload() -> dict:
    kpis = _build_kpis()
    charts = _build_charts()
    summary = _build_summary(kpis)
    return {
        "summary": summary,
        "metrics": kpis,
        "charts": charts,
        "insights": _build_insights(kpis),
        "suggestions": _build_suggestions(kpis),
    }


def _build_kpis() -> dict:
    totals = fetch_one(
        """
        SELECT
            COUNT(*) AS total_orders,
            SUM(CASE WHEN DATE(created_at) = CURDATE() THEN 1 ELSE 0 END) AS today_orders,
            SUM(CASE WHEN created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN 1 ELSE 0 END) AS last_7d_orders,
            SUM(CASE WHEN order_status = 0 THEN 1 ELSE 0 END) AS pending_orders,
            SUM(CASE WHEN order_status = 3 THEN 1 ELSE 0 END) AS delivering_orders,
            SUM(CASE WHEN order_status = 4 THEN 1 ELSE 0 END) AS completed_orders,
            SUM(CASE WHEN order_status = 6 THEN 1 ELSE 0 END) AS abnormal_orders,
            SUM(CASE WHEN order_status = 4 AND actual_delivery_time > expected_delivery_time THEN 1 ELSE 0 END) AS overtime_orders,
            COALESCE(SUM(price), 0) AS gross_revenue
        FROM delivery_orders
        """
    )
    rider = fetch_one(
        """
        SELECT
            COUNT(*) AS total_riders,
            SUM(CASE WHEN qualification_status = 1 THEN 1 ELSE 0 END) AS active_riders,
            SUM(CASE WHEN is_accepting_orders = 1 THEN 1 ELSE 0 END) AS available_riders,
            AVG(success_rate) AS avg_success_rate,
            AVG(rating_score) AS avg_rating
        FROM driver_qualifications
        """
    )
    complaints = fetch_one(
        """
        SELECT
            COUNT(*) AS total_complaints,
            SUM(CASE WHEN created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN 1 ELSE 0 END) AS last_7d_complaints,
            SUM(CASE WHEN appeal_status IN (0, 1) THEN 1 ELSE 0 END) AS open_complaints
        FROM dispute_appeals
        """
    )

    total_orders = totals.get("total_orders", 0) or 0
    completed_orders = totals.get("completed_orders", 0) or 0
    overtime_orders = totals.get("overtime_orders", 0) or 0
    complaint_rate = round((complaints.get("total_complaints", 0) or 0) / total_orders * 100, 2) if total_orders else 0
    completion_rate = round(completed_orders / total_orders * 100, 2) if total_orders else 0
    overtime_rate = round(overtime_orders / completed_orders * 100, 2) if completed_orders else 0

    return {
        "today_orders": totals.get("today_orders", 0) or 0,
        "last_7d_orders": totals.get("last_7d_orders", 0) or 0,
        "pending_orders": totals.get("pending_orders", 0) or 0,
        "delivering_orders": totals.get("delivering_orders", 0) or 0,
        "completed_orders": completed_orders,
        "abnormal_orders": totals.get("abnormal_orders", 0) or 0,
        "total_orders": total_orders,
        "gross_revenue": float(totals.get("gross_revenue", 0) or 0),
        "active_riders": rider.get("active_riders", 0) or 0,
        "available_riders": rider.get("available_riders", 0) or 0,
        "total_riders": rider.get("total_riders", 0) or 0,
        "avg_success_rate": float(rider.get("avg_success_rate", 0) or 0),
        "avg_rating": float(rider.get("avg_rating", 0) or 0),
        "total_complaints": complaints.get("total_complaints", 0) or 0,
        "open_complaints": complaints.get("open_complaints", 0) or 0,
        "complaint_rate": complaint_rate,
        "completion_rate": completion_rate,
        "overtime_rate": overtime_rate,
    }


def _build_charts() -> dict:
    trend_rows = fetch_all(
        """
        SELECT DATE(created_at) AS day, COUNT(*) AS orders
        FROM delivery_orders
        WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
        GROUP BY DATE(created_at)
        ORDER BY day ASC
        """
    )
    trend_map = {str(row["day"]): row["orders"] for row in trend_rows}
    order_trend = []
    for offset in range(6, -1, -1):
        day = (datetime.now().date() - timedelta(days=offset)).isoformat()
        order_trend.append({"day": day, "orders": int(trend_map.get(day, 0))})

    status_rows = fetch_all(
        """
        SELECT order_status, COUNT(*) AS total
        FROM delivery_orders
        GROUP BY order_status
        ORDER BY order_status
        """
    )
    status_distribution = [
        {"label": STATUS_LABELS.get(row["order_status"], f"状态{row['order_status']}"), "value": int(row["total"])}
        for row in status_rows
    ]

    complaint_rows = fetch_all(
        """
        SELECT dispute_type, COUNT(*) AS total
        FROM dispute_appeals
        GROUP BY dispute_type
        ORDER BY total DESC
        """
    )
    dispute_map = {1: "丢件", 2: "破损", 3: "超时", 4: "服务态度", 5: "其他"}
    complaint_distribution = [
        {"label": dispute_map.get(row["dispute_type"], f"类型{row['dispute_type']}"), "value": int(row["total"])}
        for row in complaint_rows
    ]

    return {
        "order_trend": order_trend,
        "status_distribution": status_distribution,
        "complaint_distribution": complaint_distribution,
    }


def _build_summary(kpis: dict) -> str:
    if kpis["total_orders"] == 0:
        return "当前业务库暂无订单数据，AI 后台已正常接入数据库，待真实业务数据进入后可自动生成运营摘要。"
    return (
        f"今日新增 {kpis['today_orders']} 单，近 7 日累计 {kpis['last_7d_orders']} 单；"
        f"当前待处理订单 {kpis['pending_orders']} 单，配送中 {kpis['delivering_orders']} 单，"
        f"整体完成率 {kpis['completion_rate']}%，投诉率 {kpis['complaint_rate']}%。"
    )


def _build_insights(kpis: dict) -> list[str]:
    insights: list[str] = []
    if kpis["pending_orders"] > 10:
        insights.append("待接单订单偏高，建议优先检查运力分配。")
    if kpis["overtime_rate"] > 10:
        insights.append("超时率偏高，需排查配送链路与预计时效。")
    if kpis["open_complaints"] > 5:
        insights.append("未闭环投诉较多，建议尽快跟进异常订单处理。")
    if not insights:
        insights.append("当前关键指标平稳，暂无明显系统性风险。")
    return insights


def _build_suggestions(kpis: dict) -> list[str]:
    suggestions: list[str] = []
    if kpis["available_riders"] == 0 and kpis["pending_orders"] > 0:
        suggestions.append("当前无可接单骑手，建议安排值班人员或临时运力。")
    if kpis["complaint_rate"] > 5:
        suggestions.append("建议按投诉类型拆分复盘，优先处理高频问题。")
    if kpis["abnormal_orders"] > 0:
        suggestions.append("建议人工复核异常订单，明确异常标签和处理时限。")
    if not suggestions:
        suggestions.append("可继续观察订单趋势，维持当前运营策略。")
    return suggestions
