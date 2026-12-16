# -*- coding: utf-8 -*-
"""服务器性能采集：CPU / 内存 / 磁盘。

支持：
- 本机（check=local）：psutil
- SSH（check=ssh）：
  - Windows：PowerShell + CIM
  - Linux：优先 python3+psutil，其次 top/free/df 兜底
"""
import json
import re

from items import item, pct, severity
from collectors.base import run_on

DEFAULT_THR = {
    "cpu": {"warn": 80, "err": 90},
    "memory": {"warn": 80, "err": 90},
    "disk": {"warn": 85, "err": 90},
}


def _thr(thresholds, key):
    # 支持 thresholds.server.cpu 嵌套写法；也兼容平铺写法
    server_cfg = (thresholds or {}).get("server")
    if not isinstance(server_cfg, dict):
        server_cfg = thresholds or {}
    val = server_cfg.get(key)
    if isinstance(val, dict):
        return val.get("warn"), val.get("err")
    if isinstance(val, (int, float)):
        # 单阈值按异常线处理，预警线取低 5 个点
        return max(0, val - 5), val
    return DEFAULT_THR[key]["warn"], DEFAULT_THR[key]["err"]


def collect(factory):
    """采集一个子工厂的所有服务器，返回 item 列表。"""
    thresholds = factory.get("thresholds", {})
    out = []
    for idx, srv in enumerate(factory.get("servers", [])):
        if (srv.get("check") or "").lower() == "none":
            continue
        out.extend(_collect_one(srv, thresholds, idx))
    return out


def _collect_one(srv, thresholds, idx):
    name = srv.get("name") or srv.get("ip") or "server-%s" % idx
    ip = srv.get("ip", "")
    try:
        data = _read(srv)
    except Exception as e:
        return [item("server", name, "采集", "可连接", "采集失败", "err",
                     "连接/采集失败：%s" % e, name, ip, "", idx)]

    rows = []
    cw, ce = _thr(thresholds, "cpu")
    mw, me = _thr(thresholds, "memory")
    dw, de = _thr(thresholds, "disk")

    cpu = data.get("cpu")
    rows.append(item("server", name, "CPU 使用率",
                     "预警≥%s%%，异常≥%s%%" % (cw, ce), pct(cpu),
                     severity(cpu, cw, ce), _note_thr(cpu, ce, "CPU 持续偏高"),
                     name, ip, "", idx * 10 + 1))

    mem = data.get("mem")
    rows.append(item("server", name, "内存使用率",
                     "预警≥%s%%，异常≥%s%%" % (mw, me), pct(mem),
                     severity(mem, mw, me), _note_thr(mem, me, "内存持续偏高"),
                     name, ip, "", idx * 10 + 2))

    disks = data.get("disks") or []
    if disks:
        worst = max(disks, key=lambda d: d.get("percent") or 0)
        detail = "、".join("%s %s" % (d.get("mount"), pct(d.get("percent"))) for d in disks)
        rows.append(item("server", name, "磁盘使用率",
                         "预警≥%s%%，异常≥%s%%" % (dw, de), pct(worst.get("percent")),
                         severity(worst.get("percent"), dw, de),
                         "%s；磁盘明细：%s" % (_note_thr(worst.get("percent"), de, "磁盘空间不足"), detail),
                         name, ip, "", idx * 10 + 3))
    return rows


def _note_thr(value, err, high_note):
    if value is None:
        return "未采集到数据"
    if err is not None and value >= err:
        return high_note
    return "—"


def _read(srv):
    check = srv.get("check", "local")
    if check == "local":
        return _read_local()
    return _read_ssh(srv)


def _read_local():
    import psutil
    data = {
        "cpu": psutil.cpu_percent(interval=1),
        "mem": psutil.virtual_memory().percent,
        "disks": [],
    }
    for p in psutil.disk_partitions(all=False):
        try:
            du = psutil.disk_usage(p.mountpoint)
        except Exception:
            continue
        data["disks"].append({"mount": p.mountpoint, "percent": du.percent})
    return data


def _read_ssh(srv):
    os_type = (srv.get("os") or "").lower()
    if os_type == "windows":
        return _read_windows(srv)
    if os_type == "linux":
        return _read_linux(srv)
    # 未显式配置时自动判断
    rc, out, _ = run_on(srv, "uname -s 2>/dev/null || ver", timeout=8)
    is_windows = "Windows" in (out or "") or "Microsoft" in (out or "")
    if is_windows:
        return _read_windows(srv)
    return _read_linux(srv)


def _read_windows(srv):
    ps = (
        "$cpu=(Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average;"
        "$os=Get-CimInstance Win32_OperatingSystem;"
        "$mem=($os.TotalVisibleMemorySize-$os.FreePhysicalMemory)/$os.TotalVisibleMemorySize*100;"
        "$disks=@(Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object {"
        "[pscustomobject]@{mount=$_.DeviceID;percent=[math]::Round((($_.Size-$_.FreeSpace)/$_.Size)*100,1)}});"
        "[pscustomobject]@{cpu=[math]::Round($cpu,1);mem=[math]::Round($mem,1);disks=$disks} | ConvertTo-Json -Depth 4"
    )
    cmd = 'powershell -NoProfile -Command "%s"' % ps.replace('"', '\\"')
    rc, out, err = run_on(srv, cmd, timeout=20)
    if rc != 0 or not out.strip():
        raise RuntimeError(err.strip() or out.strip() or "PowerShell 采集失败")
    data = json.loads(out)
    disks = data.get("disks") or []
    if isinstance(disks, dict):
        disks = [disks]
    return {
        "cpu": data.get("cpu"),
        "mem": data.get("mem"),
        "disks": [{"mount": d.get("mount"), "percent": d.get("percent")} for d in disks],
    }


def _read_linux(srv):
    py = (
        "import psutil,json;"
        "d={'cpu':psutil.cpu_percent(interval=1),'mem':psutil.virtual_memory().percent,'disks':[]};"
        "[d['disks'].append({'mount':p.mountpoint,'percent':psutil.disk_usage(p.mountpoint).percent}) "
        "for p in psutil.disk_partitions(all=False) if p.mountpoint];"
        "print(json.dumps(d))"
    )
    rc, out, err = run_on(srv, "python3 -c \"%s\"" % py.replace('"', '\\"'), timeout=20)
    if rc == 0 and out.strip():
        data = json.loads(out)
        return {"cpu": data.get("cpu"), "mem": data.get("mem"), "disks": data.get("disks") or []}
    return _read_linux_shell(srv)


def _read_linux_shell(srv):
    rc, out, err = run_on(srv, "top -bn1 | grep -i 'cpu' | head -1", timeout=10)
    cpu = None
    m = re.search(r"([\d.]+)\s*id", out or "")
    if m:
        cpu = round(100 - float(m.group(1)), 1)
    rc, out, err = run_on(srv, "free -m", timeout=10)
    mem = None
    for line in (out or "").splitlines():
        if line.strip().lower().startswith("mem:"):
            parts = line.split()
            if len(parts) >= 3:
                total = float(parts[1]); used = float(parts[2])
                mem = round(used / total * 100, 1) if total else None
            break
    disks = []
    rc, out, err = run_on(srv, "df -P", timeout=10)
    for line in (out or "").splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 6 and parts[5].startswith("/"):
            try:
                disks.append({"mount": parts[5], "percent": float(parts[4].replace("%", ""))})
            except Exception:
                continue
    if cpu is None and mem is None and not disks:
        raise RuntimeError(err.strip() or "Linux 采集失败")
    return {"cpu": cpu, "mem": mem, "disks": disks}
