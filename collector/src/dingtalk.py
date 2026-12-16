# -*- coding: utf-8 -*-
"""钉钉群机器人推送：actionCard 卡片 + 执行失败告警。"""
import base64
import hashlib
import hmac
import time
import urllib.parse

import requests


def send_report(cfg, site, factory, task, items, report_url, write_note=""):
    """推送巡检报告 actionCard。返回 (ok, error)。"""
    title = "【%s%s】数据采集平台自动巡检报告" % (site.get("name", ""), factory.get("name", ""))
    text = _report_text(task, items, write_note)
    return _send(cfg, title, text, "查看完整报告", report_url)


def send_failure(cfg, site, factory, error, report_url=""):
    """脚本执行失败告警。"""
    title = "【%s%s】IT系统巡检执行失败" % (site.get("name", ""), factory.get("name", ""))
    text = (
        "### 巡检任务执行失败\n\n"
        "**时间：** %s\n\n"
        "**子工厂：** %s\n\n"
        "**失败原因：** %s\n\n"
        "建议检查：巡检机网络、任务计划状态、采集账号与配置。"
        % (time.strftime("%Y-%m-%d %H:%M:%S"), factory.get("name", ""), _short(error))
    )
    return _send(cfg, title, text, "查看巡检报告" if report_url else "", report_url)


def _send(cfg, title, text, single_title, single_url):
    webhook = (cfg or {}).get("webhook") or ""
    if not webhook:
        return False, "未配置钉钉 webhook"
    url = _sign(webhook, (cfg or {}).get("secret"))
    payload = {
        "msgtype": "actionCard",
        "actionCard": {
            "title": title,
            "text": text,
            "btnOrientation": "0",
        },
    }
    if single_title and single_url:
        payload["actionCard"]["singleTitle"] = single_title
        payload["actionCard"]["singleURL"] = single_url
    try:
        resp = requests.post(url, json=payload, timeout=10)
        data = resp.json()
        if data.get("errcode") == 0:
            return True, ""
        return False, "钉钉返回：%s" % data
    except Exception as e:
        return False, "钉钉请求异常：%s" % e


def _sign(webhook, secret):
    if not secret:
        return webhook
    timestamp = str(round(time.time() * 1000))
    string_to_sign = "%s\n%s" % (timestamp, secret)
    hmac_code = hmac.new(secret.encode("utf-8"), string_to_sign.encode("utf-8"),
                         digestmod=hashlib.sha256).digest()
    sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
    sep = "&" if "?" in webhook else "?"
    return "%s%stimestamp=%s&sign=%s" % (webhook, sep, timestamp, sign)


def _report_text(task, items, write_note=""):
    by_cat = {}
    for x in items:
        by_cat.setdefault(x.get("category", "other"), []).append(x)
    names = {"server": "服务器", "vm": "虚拟机", "service": "服务", "device": "单机设备", "system": "系统"}
    lines = ["### 巡检任务 %s" % task["task_no"], "",
             "**巡检时间：** %s" % task["inspect_time"].strftime("%Y-%m-%d %H:%M:%S"), "",
             "**汇总：** 共 %s 项，正常 %s，预警 %s，异常 %s" % (
                 task["total_count"], task["ok_count"], task["warn_count"], task["err_count"]), ""]
    for key in ("server", "vm", "service", "device", "system"):
        rows = by_cat.get(key)
        if not rows:
            continue
        ok = sum(1 for x in rows if x.get("status") == "ok")
        warn = sum(1 for x in rows if x.get("status") == "warn")
        err = sum(1 for x in rows if x.get("status") == "err")
        lines.append("%s：%s 项，达标 %s、预警 %s、异常 %s" % (names.get(key, key), len(rows), ok, warn, err))
    bad = [x for x in items if x.get("status") != "ok"]
    lines.append("")
    lines.append("**需关注（%s 项）**" % len(bad))
    if bad:
        for x in bad[:12]:
            lines.append("- %s %s：%s%s" % (
                "异常" if x.get("status") == "err" else "预警",
                x.get("object_name", ""), x.get("actual_value", ""),
                ("（%s）" % x.get("note")) if x.get("note") and x.get("note") != "—" else ""))
        if len(bad) > 12:
            lines.append("- 其余 %s 项请查看完整报告" % (len(bad) - 12))
    else:
        lines.append("- 全部正常")
    if write_note:
        lines.append("")
        lines.append("**注意：** " + write_note)
    return "\n".join(lines)


def _short(text, limit=300):
    text = str(text or "").replace("\n", " ")
    return text[:limit]
