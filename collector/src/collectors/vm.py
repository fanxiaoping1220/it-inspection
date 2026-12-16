# -*- coding: utf-8 -*-
"""虚拟机运行状态采集：VMware Workstation / Hyper-V。"""
import json
import socket

from items import item
from collectors.base import run_on


def collect(factory):
    hyper = factory.get("hypervisor") or {}
    vms = factory.get("vms") or []
    if not vms:
        return []
    htype = (hyper.get("type") or "none").lower()
    if htype == "none":
        return [item("vm", v.get("name", "vm"), "运行状态", "运行中", "未配置虚拟化", "warn",
                     "未配置 hypervisor.type，跳过虚拟机状态采集", v.get("host", ""), "", v.get("name", ""), i)
                for i, v in enumerate(vms)]

    try:
        running = _running_set(hyper, htype, vms)
    except Exception as e:
        return [item("vm", v.get("name", "vm"), "运行状态", "运行中", "采集失败", "err",
                     "虚拟化状态采集失败：%s" % e, v.get("host", ""), "", v.get("name", ""), i)
                for i, v in enumerate(vms)]

    out = []
    for i, v in enumerate(vms):
        name = v.get("name", "vm-%s" % i)
        host = v.get("host", "")
        is_running = name.lower() in running
        out.append(item("vm", name, "运行状态", "运行中",
                        "运行中" if is_running else "已停止",
                        "ok" if is_running else "err",
                        "—" if is_running else "虚拟机未运行，请确认是否计划外停机",
                        host, "", name, i))
    return out


def _running_set(hyper, htype, vms=None):
    if htype in ("tcp", "ping"):
        running = set()
        for v in vms or []:
            name = str(v.get("name", ""))
            ip = v.get("ip")
            if not ip:
                continue
            try:
                with socket.create_connection((ip, int(v.get("port", 22))), timeout=3):
                    running.add(name.lower())
            except Exception:
                pass
        return running

    check = hyper.get("check", "local")
    target = hyper if check == "ssh" else None
    if htype == "vmware":
        rc, out, err = run_on(target, hyper.get("command") or "vmrun list", timeout=20)
        if rc != 0:
            raise RuntimeError(err.strip() or "vmrun list 失败")
        names = set()
        for line in out.splitlines():
            line = line.strip()
            if not line or line.lower().startswith("total running vms"):
                continue
            base = line.replace("\\", "/").split("/")[-1]
            if base.lower().endswith(".vmx"):
                base = base[:-4]
            names.add(base.lower())
        return names

    if htype == "hyperv":
        cmd = hyper.get("command") or (
            'powershell -NoProfile -Command "Get-VM | Select-Object Name,State | ConvertTo-Json -Depth 3"'
        )
        rc, out, err = run_on(target, cmd, timeout=20)
        if rc != 0:
            raise RuntimeError(err.strip() or "Get-VM 失败")
        data = json.loads(out or "[]")
        if isinstance(data, dict):
            data = [data]
        return {str(x.get("Name", "")).lower() for x in data
                if str(x.get("State", "")).lower() == "running"}

    raise RuntimeError("不支持的 hypervisor.type: %s" % htype)
