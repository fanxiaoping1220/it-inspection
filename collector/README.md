# IT 系统自动巡检工具（Python）

> 本目录是独立 Python 脚本，不是 Maven/Java 模块。IDEA 中建议右键 → `Mark Directory as` → `Excluded`；
> 编辑时用 PyCharm / VS Code 打开本目录即可，不需要在 IDEA 里配置 Python SDK。

基地级巡检脚本：服务器性能、虚拟机状态、容器内服务/中间件、单机设备采集状态；
结果双写各平台 `dpp_sys`，并推送钉钉 actionCard。

## 1. 目录

```
it-inspection-tool/
  config/config.example.yaml   # 配置模板（复制为 config.yaml）
  src/main.py                  # 入口
  src/collectors/              # 服务器/虚拟机/服务/设备采集
  src/items.py                 # 巡检结果行结构
  src/store.py                 # 写 it_inspect_task / it_inspect_item
  src/dingtalk.py              # 钉钉推送
  requirements.txt
  run.bat
```

## 2. 安装

目标机需 Python 3.8+。

```bash
pip install -r requirements.txt
```

无外网时，在能上网的机器上：

```bash
pip download -r requirements.txt -d wheelhouse
# 把 wheelhouse 一起拷到目标机
pip install --no-index --find-links=wheelhouse -r requirements.txt
```

## 3. 配置

```bash
copy config\config.example.yaml config\config.yaml
```

按现场填写：
- `site`：基地编码/名称；
- `platform.dbs`：一厂、二厂平台库（脚本双写，两个平台都能看两厂）；
- `factories`：每个子工厂的 `source`（自己的 Redis/MySQL）、服务器/虚拟机/服务/设备、阈值、钉钉群。

**不要**把真实口令提交到仓库；`config.yaml` 已被 `.gitignore` 忽略。

## 4. 运行

```bash
python src\main.py -c config\config.yaml
# 只跑一个子工厂
python src\main.py -c config\config.yaml --factory MAS01
```

退出码：0 全部成功；1 有子工厂失败（失败会推钉钉告警，并在页面生成一条异常任务）。

## 5. Windows 任务计划

- 程序：`run.bat` 的完整路径；
- 起始于：`it-inspection-tool` 目录；
- 触发器：每天 08:30（按现场调整）；
- 勾选“不管用户是否登录都要运行”“最高权限”。

## 6. 日志

`logs/inspect-YYYYMMDD.log`；控制台同时输出。

## 7. 新增一个子工厂

在 `config.yaml` 的 `factories` 里加一块，填 `code/name/source/servers/vms/services/devices/dingtalk`，重跑即可；页面子工厂筛选会自动出现。

## 8. 新增一个基地

复制整套目录 + 一份 `config.yaml`；在各平台 `dpp_sys` 建表；部署平台；配计划任务。

## 9. 常见问题

- **supervisor 状态取不到**：确认脚本能执行 `docker exec dpp supervisorctl status`；远程则配 `supervisor.check=ssh`。
- **虚拟机状态取不到**：VMware 用 `vmrun list`；Hyper-V 用 `Get-VM`；确认命令在脚本所在机可执行。
- **设备一直“无数据”**：确认 Redis 里 `dc:LD_VALUE` 的 field 名；在 `devices[].tags` 直接填点位名。
- **钉钉没收到**：检查 webhook/加签、机器人关键词/IP 白名单；日志里有 `钉钉推送失败：...`。
