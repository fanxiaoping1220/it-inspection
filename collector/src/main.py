# -*- coding: utf-8 -*-
"""IT 系统自动巡检工具入口。

用法：
  python src/main.py -c config/config.yaml
  python src/main.py -c config/config.yaml --factory MAS01

流程：加载配置 -> 遍历子工厂 -> 采集四类 -> 写共享结果库 -> 推钉钉。
单个子工厂失败不影响其他子工厂；失败会推送钉钉告警，并在页面生成一条异常任务。
"""
import argparse
import json
import logging
import os
import sys
import traceback
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from config_loader import load_config
from collectors import server as server_collector
from collectors import vm as vm_collector
from collectors import service as service_collector
from collectors import device as device_collector
from items import item
from store import save_task, update_push, count_stats
from dingtalk import send_report, send_failure

LOG = logging.getLogger("inspect")


def setup_logging():
    log_dir = os.path.join(BASE_DIR, "logs")
    os.makedirs(log_dir, exist_ok=True)
    logfile = os.path.join(log_dir, "inspect-%s.log" % datetime.now().strftime("%Y%m%d"))
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    fh = logging.FileHandler(logfile, encoding="utf-8")
    fh.setFormatter(fmt)
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    root.addHandler(fh)
    root.addHandler(ch)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--config", default=os.path.join(BASE_DIR, "config", "config.yaml"))
    parser.add_argument("--factory", default=None, help="只巡检指定子工厂编码")
    parser.add_argument("--dry-run", action="store_true", help="只采集并打印结果，不写库、不推钉钉")
    parser.add_argument("--no-push", action="store_true", help="正常写库，但跳过钉钉推送")
    args = parser.parse_args()

    setup_logging()
    cfg = load_config(args.config)
    site = cfg["site"]
    dbs = cfg["platform"]["dbs"]
    report_tpl = (cfg.get("platform") or {}).get("report_url") or ""

    factories = cfg["factories"]
    if args.factory:
        factories = [f for f in factories if f.get("code") == args.factory]
        if not factories:
            LOG.error("未找到子工厂: %s", args.factory)
            return 2

    failed = 0
    for factory in factories:
        try:
            errs = run_factory(site, factory, dbs, report_tpl, args.dry_run, args.no_push)
            if errs:
                failed += 1
        except Exception as e:
            failed += 1
            LOG.error("子工厂 %s 巡检失败: %s\n%s", factory.get("name"), e, traceback.format_exc())
            _record_failure(site, factory, dbs, report_tpl, e, args.dry_run)

    LOG.info("巡检结束：%s 个子工厂，失败 %s 个", len(factories), failed)
    return 0 if failed == 0 else 1


def run_factory(site, factory, dbs, report_tpl, dry_run=False, no_push=False):
    started = datetime.now()
    LOG.info("开始巡检：%s %s", site.get("name"), factory.get("name"))
    task_no = "XJ-%s-%s-%s" % (site["code"], factory["code"], started.strftime("%Y%m%d-%H%M%S"))

    items = []
    items += _safe("服务器", server_collector.collect, factory)
    items += _safe("虚拟机", vm_collector.collect, factory)
    items += _safe("服务", service_collector.collect, factory)
    items += _safe("单机设备", device_collector.collect, factory)

    if not items:
        items.append(item("system", "巡检任务", "巡检对象", "至少 1 项", "未配置", "warn",
                          "config.yaml 未配置服务器/虚拟机/服务/设备"))

    stats = count_stats(items)
    task = {
        "site_code": site["code"], "site_name": site.get("name", ""),
        "factory_code": factory["code"], "factory_name": factory.get("name", ""),
        "task_no": task_no, "inspect_time": started,
    }
    task.update(stats)
    if dry_run:
        LOG.info("dry-run task_no=%s 共 %s 项（正常 %s / 预警 %s / 异常 %s）",
                 task_no, stats["total_count"], stats["ok_count"],
                 stats["warn_count"], stats["err_count"])
        print(json.dumps({"task": task, "items": items}, ensure_ascii=False, default=str, indent=2))
        return []

    errors = save_task(dbs, task, items)
    if errors:
        LOG.warning("部分平台库写入失败：%s", errors)
    LOG.info("已落库 task_no=%s 共 %s 项（正常 %s / 预警 %s / 异常 %s）",
             task_no, stats["total_count"], stats["ok_count"],
             stats["warn_count"], stats["err_count"])

    if no_push:
        LOG.info("--no-push：跳过钉钉推送，push_status 保持 PENDING")
        return errors

    url = _report_url(report_tpl, site, factory, task_no)
    write_note = ""
    if errors:
        write_note = "部分平台库写入失败：" + "；".join(errors)
    ok, err = send_report(factory.get("dingtalk"), site, factory, task, items, url, write_note)
    update_push(dbs, task_no, "SUCCESS" if ok else "FAIL", "" if ok else err)
    if ok:
        LOG.info("钉钉推送成功")
    else:
        LOG.warning("钉钉推送失败：%s", err)
    return errors


def _safe(name, fn, factory):
    try:
        return fn(factory)
    except Exception as e:
        LOG.exception("%s 采集异常", name)
        return [item("system", name, "采集", "可执行", "采集失败", "err",
                     "%s 采集异常：%s" % (name, e))]


def _record_failure(site, factory, dbs, report_tpl, error, dry_run=False):
    """任务级失败：写一条异常任务并推钉钉，保证页面能看到失败。"""
    if dry_run:
        LOG.error("dry-run：跳过失败任务落库/推送：%s", error)
        return
    try:
        now = datetime.now()
        task_no = "XJ-%s-%s-%s" % (site["code"], factory["code"], now.strftime("%Y%m%d-%H%M%S"))
        items = [item("system", "巡检任务", "执行", "正常完成", "执行失败", "err", str(error))]
        task = {
            "site_code": site["code"], "site_name": site.get("name", ""),
            "factory_code": factory["code"], "factory_name": factory.get("name", ""),
            "task_no": task_no, "inspect_time": now,
        }
        task.update(count_stats(items))
        try:
            save_task(dbs, task, items)
        except Exception:
            LOG.exception("失败任务落库失败")
        url = _report_url(report_tpl, site, factory, task_no)
        ok, err = send_failure(factory.get("dingtalk"), site, factory, error, url)
        update_push(dbs, task_no, "SUCCESS" if ok else "FAIL", "" if ok else err)
    except Exception:
        LOG.exception("失败任务落库/推送也失败")


def _report_url(tpl, site, factory, task_no):
    if not tpl:
        return ""
    return (tpl.replace("{taskNo}", task_no)
               .replace("{factoryCode}", factory.get("code", ""))
               .replace("{siteCode}", site.get("code", "")))


if __name__ == "__main__":
    sys.exit(main())
