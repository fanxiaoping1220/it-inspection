# -*- coding: utf-8 -*-
"""只读扫描 dc:LD_VALUE，按设备分组统计点位数和最后采集时间。

用法：
  python src/device_scan.py --hosts 192.168.225.164,192.168.225.171 \
      --password Bmzt2016_redis
"""
import argparse
import csv
import json

import redis


def parse_value(raw):
    """解析 ["java.util.HashMap", {...}] / {...}，返回 (deviceCode, tsC, tagName)。"""
    try:
        obj = json.loads(raw)
    except Exception:
        return None, None, None
    if isinstance(obj, list):
        for part in obj:
            if isinstance(part, dict):
                obj = part
                break
    if not isinstance(obj, dict):
        return None, None, None
    return obj.get("deviceCode"), obj.get("tsC"), obj.get("tagName")


def group_of(device_code, tag_name, field):
    if device_code:
        return str(device_code)
    tag = tag_name or field or ""
    if "." in tag:
        return tag.split(".", 1)[0]
    if "_" in tag:
        return tag.split("_", 1)[0]
    return tag or "-"


def scan(host, port, password, hash_key, limit):
    r = redis.Redis(host=host, port=port, password=password, db=0,
                    socket_timeout=10, decode_responses=True)
    groups = {}
    total = 0
    for field, raw in r.hscan_iter(hash_key, count=1000):
        total += 1
        code, ts, tag = parse_value(raw)
        key = group_of(code, tag, field)
        rec = groups.get(key)
        if rec is None:
            rec = {"group": key, "count": 0, "last": "", "last_tag": ""}
            groups[key] = rec
        rec["count"] += 1
        if ts and str(ts) > str(rec["last"]):
            rec["last"] = str(ts)
            rec["last_tag"] = tag or field
    rows = sorted(groups.values(), key=lambda x: (x["last"], x["count"]), reverse=True)
    return total, rows[:limit]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hosts", required=True, help="Redis 主机，逗号分隔")
    parser.add_argument("--port", type=int, default=6379)
    parser.add_argument("--password", default="")
    parser.add_argument("--hash", default="dc:LD_VALUE")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--out", default="device_inventory.csv")
    args = parser.parse_args()

    hosts = [h.strip() for h in args.hosts.split(",") if h.strip()]
    all_rows = []
    for host in hosts:
        total, rows = scan(host, args.port, args.password, args.hash, args.limit)
        print("=== %s: %s 个点位，%s 个设备分组（展示前 %s）===" % (
            host, total, len(rows), len(rows)))
        print("%-18s %8s  %-19s  %s" % ("设备分组", "点位数", "最后采集时间", "最近点位"))
        for x in rows:
            print("%-18s %8s  %-19s  %s" % (x["group"], x["count"], x["last"], x["last_tag"]))
            all_rows.append((host, x["group"], x["count"], x["last"], x["last_tag"]))

    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["redis_host", "device_group", "point_count", "last_ts", "last_tag"])
        writer.writerows(all_rows)
    print("\n已写出：%s（共 %s 行）" % (args.out, len(all_rows)))


if __name__ == "__main__":
    main()
