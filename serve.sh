#!/bin/bash
# ═══════════════════════════════════════════════════════════════
# 知识科普系统 · 保活看门狗（幂等：服务健康则静默退出）
# 挂载方式（cronie，root crontab）：
#   @reboot    → 容器/crond 启动时立即拉起
#   * * * * *  → 每分钟健康检查，挂了自动拉起（最大宕机 60 秒）
# 用法：把 APP_DIR / PORT 改成实际值；先 chmod +x。
# 关键设计：
#   · setsid 脱离会话 → 与 Hermes 网关生命周期解耦，网关重启不影响
#   · flock 单实例锁，防 cron 重入
#   · 启动前按 ss 精确清理僵尸进程（循环 kill ×3）
#   · 日志超 5MB 自动收缩到末尾 800 行
# ⚠️ 服务健康时本脚本第一步 curl 通过就 exit 0，不会重启 ——
#    改了 Python 代码想让它加载新版本，必须先 kill 端口 PID 再跑。
# ⚠️ 绝不要用 `pkill -f serve.sh` 清看门狗：会匹配到执行它的 shell 本身。
# ═══════════════════════════════════════════════════════════════
APP_DIR="/projects/<你的系统目录>"
PORT=8099
LOG="$APP_DIR/serve.log"
PY="$(command -v python3)"          # 或固定 venv：/hermes-app/venv/bin/python3
LOCK="/tmp/$(basename "$APP_DIR")-watch.lock"

if command -v flock >/dev/null 2>&1; then
  exec 9>"$LOCK"
  flock -n 9 || exit 0
fi

cd "$APP_DIR" || exit 1

if [ -f "$LOG" ] && [ "$(stat -c%s "$LOG" 2>/dev/null || echo 0)" -gt 5242880 ]; then
  tail -800 "$LOG" > "$LOG.tmp" 2>/dev/null && mv "$LOG.tmp" "$LOG"
fi

# 1) 已健康 → 静默退出（每分钟 cron 的常态路径，零日志）
if curl -sf -m 3 -o /dev/null "http://127.0.0.1:$PORT/"; then
  exit 0
fi

# 2) 端口被占但不响应 → 清理僵尸（只认 ss 按端口精确匹配）
for i in 1 2 3; do
  PID=$(ss -ltnp 2>/dev/null | awk -v p=":$PORT" '$4 ~ p"$" {print $6}' \
        | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2)
  [ -z "$PID" ] && break
  echo "[$(date '+%F %T')] 清理 $PORT 僵尸进程 pid=$PID" >> "$LOG"
  kill -9 "$PID" 2>/dev/null
  sleep 1
done

# 3) 拉起服务（脱离会话；--log-level warning 防访问日志刷盘）
echo "[$(date '+%F %T')] watchdog 拉起服务…" >> "$LOG"
setsid nohup "$PY" -m uvicorn app:app --host 0.0.0.0 --port "$PORT" \
  --log-level warning >> "$LOG" 2>&1 &

# 4) 健康确认（最多等 15 秒）
for i in $(seq 1 15); do
  sleep 1
  if curl -sf -m 3 -o /dev/null "http://127.0.0.1:$PORT/"; then
    NEWPID=$(ss -ltnp 2>/dev/null | awk -v p=":$PORT" '$4 ~ p"$" {print $6}' \
             | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2)
    echo "[$(date '+%F %T')] ✅ 服务已恢复 pid=$NEWPID" >> "$LOG"
    exit 0
  fi
done
echo "[$(date '+%F %T')] ❌ 拉起失败（15s 内未就绪），详见上方 uvicorn 输出" >> "$LOG"
exit 1
