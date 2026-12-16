#!/usr/bin/env bash
# 用法：bash deploy/start.sh deploy/env.dev  或  bash deploy/start.sh deploy/env.prod
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ENV_FILE="${1:-$ROOT/deploy/env.dev}"
if [ ! -f "$ENV_FILE" ]; then
  echo "env file not found: $ENV_FILE" >&2
  exit 1
fi
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a
JAVA_BIN="${JAVA_BIN:-/opt/homebrew/Cellar/openjdk@21/21.0.10/libexec/openjdk.jdk/Contents/Home/bin/java}"
exec "$JAVA_BIN" -Xms256m -Xmx512m -jar "$ROOT/server/target/it-inspection-server-1.0.0-SNAPSHOT.jar"
