# -*- coding: utf-8 -*-
"""服务/中间件采集：supervisor 进程状态 + TCP / HTTP 探活。"""
import re
import socket
import time

from items import item
from collectors.base import run_on


def collect(factory):
    services = factory.get("services") or []
    if not services:
        return []
    server_map = {s.get("name"): s for s in factory.get("servers", [])}
    sup_cfg = factory.get("supervisor") or {}
    sup_status, sup_error = _supervisor_status(sup_cfg)

    out = []
    for i, svc in enumerate(services):
        name = svc.get("name") or "service-%s" % i
        server_name = svc.get("server") or ""
        server = server_map.get(server_name, {})
        host = svc.get("host") or server.get("ip") or "127.0.0.1"
        vm = svc.get("vm") or ""
        check = (svc.get("check") or "").lower()
        sup_name = svc.get("supervisor") or (name if svc.get("use_supervisor") else None)

        problems = []
        actual = []
        status = "ok"

        if sup_name:
            st = sup_status.get(sup_name)
            expected = (svc.get("expect") or "RUNNING").upper()
            if st is None:
                problems.append("supervisor 未找到该服务" if not sup_error else "supervisor 状态获取失败：%s" % sup_error)
                status = "err"
            else:
                actual.append(st)
                if st != expected:
                    problems.append("进程状态 %s（期望 %s）" % (st, expected))
                    status = "err"

        if check == "tcp":
            ok, msg, ms = _tcp(host, svc.get("port"), svc.get("timeout", 5))
            actual.append("TCP%s %sms" % ("通" if ok else "不通", ms if ms is not None else "-"))
            if not ok:
                problems.append(msg)
                status = "err"

        elif check == "http":
            ok, msg, ms, code = _http(svc, host)
            actual.append("HTTP %s %sms" % (code if code is not None else "-", ms if ms is not None else "-"))
            if not ok:
                problems.append(msg)
                status = "err"
            elif svc.get("warn_ms") and ms is not None and ms >= int(svc["warn_ms"]):
                status = "warn"
                problems.append("响应偏慢（%sms）" % ms)

        if not sup_name and not check:
            actual.append("未配置检测方式")
            status = "warn"
            problems.append("service 未配置 supervisor/check")

        threshold = svc.get("threshold") or _threshold(svc)
        out.append(item(
            "service", name, "探活", threshold,
            " + ".join([x for x in actual if x]) or "—",
            status, "；".join(problems) if problems else "—",
            server_name, server.get("ip", ""), vm, i
        ))
    return out


def _threshold(svc):
    expected = (svc.get("expect") or "RUNNING").upper()
    if svc.get("use_supervisor") or svc.get("supervisor"):
        if (svc.get("check") or "").lower() == "http":
            return expected + " + HTTP200"
        if (svc.get("check") or "").lower() == "tcp":
            return expected + " + TCP 存活"
        return expected
    if (svc.get("check") or "").lower() == "http":
        return "HTTP200"
    if (svc.get("check") or "").lower() == "tcp":
        return "TCP 存活"
    return "可探活"


def _supervisor_status(cfg):
    """返回 ({program: STATUS}, error)。"""
    if not cfg:
        return {}, "未配置 supervisor"
    cmd = cfg.get("command") or "supervisorctl status"
    if cfg.get("type") == "docker_exec":
        container = cfg.get("container") or "dpp"
        cmd = "docker exec %s %s" % (container, cmd)
    try:
        rc, out, err = run_on(cfg, cmd, timeout=cfg.get("timeout", 15))
    except Exception as e:
        return {}, str(e)
    result = {}
    for line in (out or "").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            result[parts[0]] = parts[1]
    # supervisorctl status 在存在 EXITED/STOPPED 时返回非 0，但输出仍是有效状态
    if result:
        return result, None
    if rc != 0:
        return {}, (err.strip() or out.strip() or "supervisorctl 执行失败")
    return {}, "supervisorctl status 无输出"


def _tcp(host, port, timeout=5):
    if not port:
        return False, "未配置端口", None
    start = time.time()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            ms = int((time.time() - start) * 1000)
            return True, "", ms
    except Exception as e:
        return False, "TCP %s:%s 连接失败：%s" % (host, port, e), None


def _http(svc, host):
    try:
        import requests
    except ImportError:
        return False, "缺少 requests", None, None
    url = svc.get("url") or "http://%s:%s/" % (host, svc.get("port", 80))
    expected = int(svc.get("expected_status", 200))
    timeout = svc.get("timeout", 5)
    start = time.time()
    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
        ms = int((time.time() - start) * 1000)
        if resp.status_code == expected:
            return True, "", ms, resp.status_code
        return False, "HTTP %s（期望 %s）" % (resp.status_code, expected), ms, resp.status_code
    except Exception as e:
        return False, "HTTP 请求失败：%s" % e, None, None
