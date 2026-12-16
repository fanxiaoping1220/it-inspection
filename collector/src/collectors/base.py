# -*- coding: utf-8 -*-
"""远程/本地命令执行与通用解析。"""
import subprocess


def run_local(cmd, timeout=10):
    """本机执行命令，返回 (rc, stdout, stderr)。"""
    try:
        p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE)
        out, err = p.communicate(timeout=timeout)
        return p.returncode, _dec(out), _dec(err)
    except subprocess.TimeoutExpired:
        try:
            p.kill()
        except Exception:
            pass
        return -1, "", "命令超时（%ss）" % timeout
    except Exception as e:
        return -1, "", str(e)


def run_ssh(ssh_cfg, cmd, timeout=10):
    """SSH 执行命令。ssh_cfg: host/port/username/password/key_file。"""
    try:
        import paramiko
    except ImportError:
        return -1, "", "缺少 paramiko，无法 SSH 采集"
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        kwargs = {
            "hostname": ssh_cfg.get("host"),
            "port": int(ssh_cfg.get("port", 22)),
            "username": ssh_cfg.get("username"),
            "timeout": timeout,
            "banner_timeout": timeout,
            "auth_timeout": timeout,
        }
        if ssh_cfg.get("key_file"):
            kwargs["key_filename"] = ssh_cfg["key_file"]
        else:
            kwargs["password"] = ssh_cfg.get("password")
        client.connect(**kwargs)
        stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
        out = _dec(stdout.read())
        err = _dec(stderr.read())
        rc = stdout.channel.recv_exit_status()
        return rc, out, err
    except Exception as e:
        return -1, "", str(e)
    finally:
        try:
            client.close()
        except Exception:
            pass


def run_on(host_cfg, cmd, timeout=10):
    """按 check=local/ssh 选择本地或远程执行。"""
    if not host_cfg:
        return run_local(cmd, timeout)
    if host_cfg.get("check", "local") == "ssh":
        return run_ssh(host_cfg.get("ssh") or host_cfg, cmd, timeout)
    return run_local(cmd, timeout)


def _dec(data):
    if data is None:
        return ""
    if isinstance(data, bytes):
        for enc in ("utf-8", "gbk", "latin-1"):
            try:
                return data.decode(enc)
            except Exception:
                continue
        return data.decode("utf-8", "ignore")
    return data
