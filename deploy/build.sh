#!/usr/bin/env bash
# 构建独立巡检项目：前端 dist -> Spring Boot static -> fat jar
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT/web"
npm install
npm run build
mkdir -p "$ROOT/server/src/main/resources/static"
rm -rf "$ROOT/server/src/main/resources/static"/*
cp -a dist/. "$ROOT/server/src/main/resources/static/"
cd "$ROOT/server"
mvn clean package -DskipTests
