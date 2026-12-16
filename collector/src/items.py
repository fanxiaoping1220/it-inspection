# -*- coding: utf-8 -*-
"""巡检结果行：所有采集器统一返回这个结构。"""


def item(category, obj, name, threshold, actual, status="ok", note="—",
         server_name="", server_ip="", vm_name="", sort_no=0):
    """构造一条巡检结果。

    category: server / vm / service / device / system
    status:   ok / warn / err
    """
    return {
        "category": category,
        "object_name": obj,
        "item_name": name,
        "threshold_value": threshold,
        "actual_value": actual,
        "status": status,
        "note": note,
        "server_name": server_name,
        "server_ip": server_ip,
        "vm_name": vm_name,
        "sort_no": sort_no,
    }


def severity(value, warn, err):
    """按阈值返回 ok/warn/err。value 为 None 时返回 ok（由调用方处理采集失败）。"""
    if value is None:
        return "ok"
    if err is not None and value >= err:
        return "err"
    if warn is not None and value >= warn:
        return "warn"
    return "ok"


def pct(value):
    """百分比展示，保留 1 位小数。"""
    if value is None:
        return "—"
    return "%.1f%%" % float(value)


def human_delay(minutes):
    """把分钟数转成可读的中文时长。"""
    if minutes is None:
        return "—"
    if minutes < 1:
        return "1 分钟内"
    if minutes < 60:
        return "%.0f 分钟" % minutes
    return "%.1f 小时" % (minutes / 60.0)
