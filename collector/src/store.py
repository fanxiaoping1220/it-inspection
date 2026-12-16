# -*- coding: utf-8 -*-
"""巡检结果落库：双写各平台 dpp_sys.it_inspect_task / it_inspect_item。"""
import logging
import time
from datetime import datetime

import pymysql

LOG = logging.getLogger("inspect")


def _cut(value, length):
    """按数据库列长度截断，避免整批 executemany 失败。"""
    text = "" if value is None else str(value)
    return text[:length]


def _conn(db_cfg):
    return pymysql.connect(
        host=db_cfg.get("host"),
        port=int(db_cfg.get("port", 3306)),
        user=db_cfg.get("username"),
        password=db_cfg.get("password"),
        database=db_cfg.get("database", "dpp_sys"),
        charset=db_cfg.get("charset", "utf8mb4"),
        connect_timeout=int(db_cfg.get("connect_timeout", 6)),
        read_timeout=int(db_cfg.get("read_timeout", 20)),
        autocommit=False,
    )


def save_task(db_cfgs, task, items):
    """写入所有平台库，返回失败列表；全部失败则抛异常。"""
    errors = []
    for db in db_cfgs or []:
        name = db.get("name") or db.get("host")
        last = None
        for attempt in range(2):
            try:
                _save_one(db, task, items)
                last = None
                break
            except Exception as e:
                last = e
                if attempt == 0:
                    time.sleep(1)
        if last is not None:
            errors.append("%s: %s" % (name, last))
            LOG.warning("平台库 %s 写入失败（已重试 1 次）：%s", name, last)
    if db_cfgs and len(errors) == len(db_cfgs):
        raise RuntimeError("所有平台库写入失败：" + "；".join(errors))
    return errors


def _save_one(db_cfg, task, items):
    conn = _conn(db_cfg)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO it_inspect_task "
                "(site_code, site_name, factory_code, factory_name, task_no, inspect_time, "
                " total_count, ok_count, warn_count, err_count) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (
                    _cut(task["site_code"], 32), _cut(task.get("site_name", ""), 64),
                    _cut(task["factory_code"], 32), _cut(task.get("factory_name", ""), 64),
                    _cut(task["task_no"], 64), task["inspect_time"],
                    task["total_count"], task["ok_count"], task["warn_count"], task["err_count"],
                )
            )
            task_id = cur.lastrowid
            if items:
                cur.executemany(
                    "INSERT INTO it_inspect_item "
                    "(task_id, category, object_name, item_name, threshold_value, actual_value, "
                    " status, note, server_name, server_ip, vm_name, sort_no) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    [
                        (
                            task_id, _cut(x.get("category", ""), 32), _cut(x.get("object_name", ""), 128),
                            _cut(x.get("item_name", ""), 128), _cut(x.get("threshold_value", ""), 64),
                            _cut(x.get("actual_value", ""), 128), _cut(x.get("status", "ok"), 16),
                            _cut(x.get("note", ""), 500), _cut(x.get("server_name", ""), 128),
                            _cut(x.get("server_ip", ""), 64), _cut(x.get("vm_name", ""), 128),
                            int(x.get("sort_no", 0)),
                        )
                        for x in items
                    ]
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_push(db_cfgs, task_no, status, error=""):
    """按任务号更新所有平台库的钉钉推送状态。"""
    for db in db_cfgs or []:
        try:
            conn = _conn(db)
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE it_inspect_task SET push_status=%s, push_error=%s, push_time=%s "
                        "WHERE task_no=%s",
                        (status, (error or "")[:500], datetime.now(), task_no)
                    )
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            LOG.warning("平台库 %s 推送状态更新失败：%s", db.get("name") or db.get("host"), e)


def count_stats(items):
    s = {"total_count": len(items), "ok_count": 0, "warn_count": 0, "err_count": 0}
    for x in items:
        st = x.get("status", "ok")
        if st == "err":
            s["err_count"] += 1
        elif st == "warn":
            s["warn_count"] += 1
        else:
            s["ok_count"] += 1
    return s
