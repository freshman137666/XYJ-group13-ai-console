from app.db import fetch_all, fetch_one


def build_alert_payload() -> dict:
    alerts = []
    alerts.extend(_order_alerts())
    alerts.extend(_rider_alerts())
    alerts.extend(_complaint_alerts())
    if not alerts:
        alerts.append(
            {
                "type": "system",
                "level": "low",
                "title": "暂无高优先级预警",
                "reason": "当前数据库中的关键异常指标未触发阈值。",
                "metrics": {"status": "stable"},
                "suggestion": "继续保持日常监控，并在业务数据增长后复核阈值配置。",
            }
        )
    return {"alerts": alerts}


def _order_alerts() -> list[dict]:
    stats = fetch_one(
        """
        SELECT
            SUM(CASE WHEN order_status = 0 THEN 1 ELSE 0 END) AS pending_orders,
            SUM(CASE WHEN order_status = 6 THEN 1 ELSE 0 END) AS abnormal_orders,
            SUM(
                CASE
                    WHEN order_status IN (0, 1, 2, 3)
                     AND created_at < DATE_SUB(NOW(), INTERVAL 24 HOUR)
                    THEN 1 ELSE 0
                END
            ) AS stale_orders
        FROM delivery_orders
        """
    )
    alerts = []
    if (stats.get("pending_orders", 0) or 0) >= 5:
        alerts.append(
            {
                "type": "order",
                "level": "high",
                "title": "订单积压预警",
                "reason": "待接单订单数量超过阈值。",
                "metrics": {"pending_orders": int(stats["pending_orders"])},
                "suggestion": "建议优先检查当前运力和接单分布，必要时人工干预派单。",
            }
        )
    if (stats.get("stale_orders", 0) or 0) > 0:
        alerts.append(
            {
                "type": "order",
                "level": "medium",
                "title": "长时间未流转订单预警",
                "reason": "存在超过 24 小时未完成流转的订单。",
                "metrics": {"stale_orders": int(stats["stale_orders"])},
                "suggestion": "建议检查异常订单详情，确认卡点出现在接单、取件还是配送阶段。",
            }
        )
    if (stats.get("abnormal_orders", 0) or 0) > 0:
        alerts.append(
            {
                "type": "order",
                "level": "high",
                "title": "异常订单预警",
                "reason": "存在已标记为异常状态的订单。",
                "metrics": {"abnormal_orders": int(stats["abnormal_orders"])},
                "suggestion": "建议建立异常订单专人跟进机制，避免影响履约口碑。",
            }
        )
    return alerts


def _rider_alerts() -> list[dict]:
    stats = fetch_one(
        """
        SELECT
            COUNT(*) AS total_riders,
            SUM(CASE WHEN is_accepting_orders = 1 THEN 1 ELSE 0 END) AS available_riders,
            AVG(success_rate) AS avg_success_rate,
            SUM(CASE WHEN success_rate < 80 THEN 1 ELSE 0 END) AS low_success_riders
        FROM driver_qualifications
        """
    )
    alerts = []
    total_riders = stats.get("total_riders", 0) or 0
    available_riders = stats.get("available_riders", 0) or 0
    if total_riders > 0 and available_riders == 0:
        alerts.append(
            {
                "type": "rider",
                "level": "high",
                "title": "骑手运力不足预警",
                "reason": "当前没有处于接单状态的骑手。",
                "metrics": {"available_riders": int(available_riders), "total_riders": int(total_riders)},
                "suggestion": "建议检查骑手值班配置，并激活可用运力。",
            }
        )
    if (stats.get("low_success_riders", 0) or 0) > 0:
        alerts.append(
            {
                "type": "rider",
                "level": "medium",
                "title": "低完成率骑手预警",
                "reason": "存在配送成功率低于 80% 的骑手。",
                "metrics": {"low_success_riders": int(stats["low_success_riders"])},
                "suggestion": "建议复盘低完成率骑手的订单履约过程，必要时暂停接单资格。",
            }
        )
    return alerts


def _complaint_alerts() -> list[dict]:
    stats = fetch_one(
        """
        SELECT
            COUNT(*) AS total_complaints,
            SUM(CASE WHEN appeal_status IN (0, 1) THEN 1 ELSE 0 END) AS open_complaints
        FROM dispute_appeals
        """
    )
    top_types = fetch_all(
        """
        SELECT dispute_type, COUNT(*) AS total
        FROM dispute_appeals
        GROUP BY dispute_type
        ORDER BY total DESC
        LIMIT 1
        """
    )
    dispute_map = {1: "丢件", 2: "破损", 3: "超时", 4: "服务态度", 5: "其他"}
    alerts = []
    if (stats.get("open_complaints", 0) or 0) >= 3:
        top_label = "未知"
        if top_types:
            top_label = dispute_map.get(top_types[0]["dispute_type"], str(top_types[0]["dispute_type"]))
        alerts.append(
            {
                "type": "complaint",
                "level": "high",
                "title": "投诉上升预警",
                "reason": "未闭环投诉数量超过阈值。",
                "metrics": {
                    "open_complaints": int(stats["open_complaints"]),
                    "top_type": top_label,
                },
                "suggestion": "建议优先处理高频投诉类型，并同步复盘订单和骑手履约链路。",
            }
        )
    return alerts
