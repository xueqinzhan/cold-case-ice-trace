#!/usr/bin/env bash
# 一键核查：监听/探活/DB计数/API 端点/预览URL。用法：bash verify.sh [PORT]
cd "$(dirname "$0")" || exit 1
PORT="${1:-8099}"
OK=0; BAD=0
chk(){ if eval "$2" >/dev/null 2>&1; then echo "  ✅ $1"; OK=$((OK+1)); else echo "  ❌ $1"; BAD=$((BAD+1)); fi; }

echo "=== 1) 监听 0.0.0.0:${PORT} ==="
ss -ltnp 2>/dev/null | awk -v p=":${PORT}" '$4 ~ p"$"'
chk "端口在监听" "ss -ltn 2>/dev/null | awk '\$4 ~ /:${PORT}$/' | grep -q ."
chk "容器内探活 /" "curl -sf -o /dev/null -m 3 http://127.0.0.1:${PORT}/"

echo "=== 2) DB 计数 ==="
python3 db.py

echo "=== 3) 真实 API 端点 ==="
for ep in /api/overview /api/levels /api/concepts /api/concepts/1 /api/terms /api/models \
          "/api/models/compare?ids=1,2" /api/myths /api/paths /api/quiz \
          "/api/search?q=%E5%AE%B9%E5%99%A8"; do
  chk "GET ${ep}" "curl -sf -o /dev/null -m 3 'http://127.0.0.1:${PORT}${ep}'"
done
echo "  -- 答题写端点（连对 2 次 → mastered）--"
curl -s -X POST "http://127.0.0.1:${PORT}/api/quiz/reset" >/dev/null   # 先清进度
curl -s -X POST "http://127.0.0.1:${PORT}/api/quiz/answer" \
  -H 'Content-Type: application/json' -d '{"qid":1,"pick":1}' >/dev/null
curl -s -X POST "http://127.0.0.1:${PORT}/api/quiz/answer" \
  -H 'Content-Type: application/json' -d '{"qid":1,"pick":1}' >/dev/null
chk "POST /api/quiz/answer 连对2次→mastered" \
  "test \"\$(curl -s 'http://127.0.0.1:${PORT}/api/quiz' | python3 -c 'import sys,json;print(json.load(sys.stdin)[\"items\"][0][\"mastered\"])')\" = True"
chk "对比判定 compute_score 越大越好" \
  "test \"\$(curl -s 'http://127.0.0.1:${PORT}/api/models/compare?ids=1,2,3' | python3 -c 'import sys,json;r=[x for x in json.load(sys.stdin)[\"rows\"] if x[\"key\"]==\"compute_score\"][0];print(r[\"best\"])')\" = 70.0"
chk "对比判定 年份 year 不判优劣" \
  "test \"\$(curl -s 'http://127.0.0.1:${PORT}/api/models/compare?ids=1,2,3' | python3 -c 'import sys,json;r=[x for x in json.load(sys.stdin)[\"rows\"] if x[\"key\"]==\"year\"][0];print(r[\"best\"])')\" = None"
curl -s -X POST "http://127.0.0.1:${PORT}/api/quiz/reset" >/dev/null   # 清测试数据

echo "=== 4) 预览 URL（cloudide）==="
WS="${GF_IDE_WORKSPACE_ID:-<未设置 GF_IDE_WORKSPACE_ID>}"
echo "  https://${WS}-${PORT}.gz.cloudide.woa.com"
echo "  （浏览器访问加 ?v=N 破网关缓存；绝不给 127.0.0.1）"

echo
echo "=== 结果：${OK} 通过 / ${BAD} 失败 ==="
[ "$BAD" -eq 0 ] && exit 0 || exit 1
