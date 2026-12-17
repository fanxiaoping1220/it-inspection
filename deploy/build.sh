#!/usr/bin/env bash
# 构建独立巡检项目：前端 dist -> Spring Boot static -> fat jar
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)

# 默认使用 JDK 21（macOS 用 java_home 解析；其他系统请提前设置 JAVA_HOME）
if [ -z "${JAVA_HOME:-}" ] && [ -x /usr/libexec/java_home ]; then
  JAVA_HOME=$(/usr/libexec/java_home -v 21)
fi
if [ -z "${JAVA_HOME:-}" ]; then
  echo "JAVA_HOME 未设置，请先设置 JDK 21 的 JAVA_HOME" >&2
  exit 1
fi
export JAVA_HOME
echo "JAVA_HOME=$JAVA_HOME"
"$JAVA_HOME/bin/java" -version 2>&1 | head -1
node -v

cd "$ROOT/web"
npm install
npm run build

mkdir -p "$ROOT/server/src/main/resources/static"
rm -rf "$ROOT/server/src/main/resources/static"/*
cp -a dist/. "$ROOT/server/src/main/resources/static/"

cd "$ROOT/server"
MVN_ARGS=(-DskipTests)
if [ -f "$ROOT/../mengniu-settings.xml" ]; then
  MVN_ARGS=(-s "$ROOT/../mengniu-settings.xml" -DskipTests)
fi
mvn "${MVN_ARGS[@]}" clean package
ls -lh "$ROOT/server/target/it-inspection-server-1.0.0-SNAPSHOT.jar"
