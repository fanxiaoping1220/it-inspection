# -*- coding: utf-8 -*-
"""配置加载：读取 config.yaml，做少量默认值处理。"""
import os
import yaml


def load_config(path):
    """加载 YAML 配置，返回 dict。"""
    if not os.path.exists(path):
        raise FileNotFoundError("配置文件不存在: %s" % path)
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    _apply_defaults(cfg)
    _validate(cfg)
    return cfg


def _apply_defaults(cfg):
    for factory in cfg.get("factories", []):
        factory.setdefault("thresholds", {})
        factory.setdefault("servers", [])
        factory.setdefault("vms", [])
        factory.setdefault("services", [])
        factory.setdefault("devices", [])
        factory.setdefault("dingtalk", {})
        factory.setdefault("source", {})


def _validate(cfg):
    site = cfg.get("site") or {}
    if not site.get("code"):
        raise ValueError("config.site.code 不能为空")
    if not cfg.get("factories"):
        raise ValueError("config.factories 不能为空")
    platform = cfg.get("platform") or {}
    dbs = platform.get("dbs") or []
    if not dbs:
        raise ValueError("config.platform.dbs 不能为空（至少一个平台库）")
    for db in dbs:
        if not db.get("host"):
            raise ValueError("config.platform.dbs[].host 不能为空")
    for factory in cfg["factories"]:
        if not factory.get("code"):
            raise ValueError("factory.code 不能为空")
        if not factory.get("name"):
            raise ValueError("factory.name 不能为空: %s" % factory.get("code"))
