# IT 系统自动巡检（独立项目）

独立于 dpp-platform / dpp-view 的巡检系统。平台只保留一个跳转菜单，巡检采集、接口、页面独立部署。

## 技术选型

- 采集器：Python 3.8（沿用现有 `it-inspection-tool`）
- 后端：Spring Boot 3.5 + JDK 21 + MyBatis-Plus 3.5 + MySQL
- 前端：Vue 3 + Vite + Element Plus（已迁移，构建产物可由 Spring Boot 托管）
- 存储：继续使用各厂 `dpp_sys.it_inspect_task / it_inspect_item`，不新建库

## 目录

```text
it-inspection/
  collector/     Python 采集器
  server/        Spring Boot 3 接口服务
  web/           Vue 3 + Vite + Element Plus 巡检页面
  db/            复用 dpp_sys 的巡检表 DDL
  deploy/        部署脚本/配置
  config/        各工厂配置
```

## 前端开发/构建

```bash
cd web
npm install
npm run build
```

开发时 `npm run dev`，Vite 代理 `/api` 到 `http://127.0.0.1:18090`；生产可把 `web/dist` 放到 Spring Boot `static/` 或独立 nginx。

## 后端启动

```bash
export JAVA_HOME=/opt/homebrew/Cellar/openjdk@21/21.0.10/libexec/openjdk.jdk/Contents/Home
mvn -s ../mengniu-settings.xml -f server/pom.xml package -DskipTests
# 开发/验证：加载 application-dev.yml（测试库 8.140.50.193）
bash deploy/start.sh deploy/env.dev

# 生产：加载 application-prod.yml（马鞍山 dpp_sys）
bash deploy/start.sh deploy/env.prod

# IDEA 直接运行：Run Configuration 的 Active profiles 填 dev / prod，或在 VM options 加 -Dspring.profiles.active=dev
```

默认端口 `18090`，接口路径 `/api/inspect`；前端构建产物在 `web/dist`，执行 `deploy/build.sh` 会自动复制到 Spring Boot 的 `static/` 并打出 fat jar。

## 平台接入

平台只需在 `sys_menu` 增加外链菜单，`menu_href` 指向独立巡检服务地址（建议 `menu_target=blank` 新窗口打开），不需要合并巡检后端或前端代码。
