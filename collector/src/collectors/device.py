# -*- coding: utf-8 -*-
"""单机设备采集状态：按 Redis 里的“最后有效数据时间”判定停更/掉线。

默认读取数采 Redis 的 dc:LD_VALUE（hash）：
  field = 设备点位，如 TBA22.ZEB_totalRunHour
  value = JSON 字符串，含 tsC（采集时间）/ valueC（值）
配置可按现场调整 hash / 时间字段 / 值字段。
"""
import json
from datetime import datetime

from items import item, human_delay


def collect(factory):
    devices = factory.get("devices") or []
    if not devices:
        return []
    redis_cfg = (factory.get("source") or {}).get("redis") or {}
    try:
        r = _connect(redis_cfg)
    except Exception as e:
        return [item("device", _obj(d), "最后有效数据", "可连接", "采集失败", "err",
                     "Redis 连接失败：%s" % e, d.get("server", ""), d.get("server_ip", ""), "", i)
                for i, d in enumerate(devices)]

    out = []
    for i, d in enumerate(devices):
        out.append(_one(r, d, factory, i))
    return out


def _connect(cfg):
    import redis
    return redis.Redis(
        host=cfg.get("host", "127.0.0.1"),
        port=int(cfg.get("port", 6379)),
        password=cfg.get("password") or None,
        db=int(cfg.get("db", 0)),
        socket_timeout=int(cfg.get("timeout", 5)),
        decode_responses=True,
    )


def _one(r, d, factory, idx):
    code = d.get("code") or "device-%s" % idx
    obj = _obj(d)
    hash_key = d.get("hash") or "dc:LD_VALUE"
    ts_field = d.get("timestamp_field") or "tsC"
    val_field = d.get("value_field") or "valueC"
    thresholds = factory.get("thresholds") or {}
    stale = int(d.get("stale_minutes", thresholds.get("stale_minutes", 300)))
    offline = int(d.get("offline_minutes", thresholds.get("offline_minutes", 600)))

    try:
        keys = d.get("tags") or _find_keys(r, hash_key, d.get("match") or code)
        if not keys:
            return item("device", obj, "最后有效数据", "≤ %s 分钟" % stale, "无数据", "err",
                        "未找到该设备的采集点位", d.get("server", ""), d.get("server_ip", ""), "", idx)

        last_ts, last_val = None, None
        for key in keys:
            raw = r.hget(hash_key, key)
            ts, val = _parse(raw, ts_field, val_field)
            if ts and (last_ts is None or ts > last_ts):
                last_ts, last_val = ts, val

        if last_ts is None:
            return item("device", obj, "最后有效数据", "≤ %s 分钟" % stale, "无时间戳", "warn",
                        "点位存在但无有效时间戳", d.get("server", ""), d.get("server_ip", ""), "", idx)

        delay = (datetime.now() - last_ts).total_seconds() / 60.0
        status = "ok"
        note = "—"
        if delay >= offline:
            status = "err"
            note = "超过掉线阈值（%s 小时），判定掉线" % (offline // 60)
        elif delay >= stale:
            status = "warn"
            note = "超过停更阈值（%s 分钟），关注是否掉线" % stale

        return item("device", obj, "最后有效数据", "≤ %s 分钟" % stale,
                    human_delay(delay), status, note,
                    d.get("server", ""), d.get("server_ip", ""), "", idx)
    except Exception as e:
        return item("device", obj, "最后有效数据", "≤ %s 分钟" % stale, "采集失败", "err",
                    "采集异常：%s" % e, d.get("server", ""), d.get("server_ip", ""), "", idx)


def _obj(d):
    code = d.get("code") or ""
    name = d.get("name") or ""
    return ("%s %s" % (code, name)).strip()


def _find_keys(r, hash_key, code):
    """优先 HSCAN match code*；找不到再退回 HKEYS 包含匹配。"""
    keys = []
    try:
        for k, _ in r.hscan_iter(hash_key, match=code + "*", count=500):
            keys.append(k)
    except Exception:
        pass
    if keys:
        return keys
    try:
        return [k for k in r.hkeys(hash_key) if code in k]
    except Exception:
        return []


def _parse(raw, ts_field, val_field):
    if raw is None:
        return None, None
    obj = raw
    if isinstance(raw, str):
        try:
            obj = json.loads(raw)
        except Exception:
            return None, raw
    # 数采 Redis 存的是 Java 序列化 HashMap：["java.util.HashMap", {...}]
    if isinstance(obj, list):
        for part in obj:
            if isinstance(part, dict):
                obj = part
                break
    if not isinstance(obj, dict):
        return None, obj
    ts = _parse_ts(obj.get(ts_field))
    val = obj.get(val_field)
    return ts, val


def _parse_ts(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        v = float(value)
        if v > 1e12:
            v = v / 1000.0
        return datetime.fromtimestamp(v)
    s = str(value).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f", "%Y/%m/%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s[:19] if "." not in s else s, fmt)
        except Exception:
            continue
    try:
        v = float(s)
        if v > 1e12:
            v = v / 1000.0
        return datetime.fromtimestamp(v)
    except Exception:
        return None
