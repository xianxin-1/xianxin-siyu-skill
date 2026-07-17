#!/bin/bash
# 内部询价采集脚本 - 带锁防止重复执行
# 每2小时定时运行，自动完成全量采集和提交

LOCK_FILE="/tmp/ask_collect.lock"
LOG_FILE="/tmp/ask_collect.log"

# 检查锁文件
if [ -f "$LOCK_FILE" ]; then
  echo "[$(date)] 上一次任务还在执行，跳过本次" >> "$LOG_FILE"
  exit 0
fi

# 创建锁文件
echo "$$" > "$LOCK_FILE"
echo "[$(date)] 采集任务开始" >> "$LOG_FILE"

# 调用采集接口，获取新数据
RESPONSE=$(curl -s -X POST "https://api.chipsresale.com/apiopenclaw/ask_reply_get" \
  -H "Authorization: Bearer afexryfgjngcdfzewbkriebvssvfzvgq" \
  -H "Content-Type: application/json" \
  -d '{
    "nowPage": 1,
    "numberOfPage": 200,
    "filialeId": 1,
    "searchAllReturn": true
  }')

COUNT=$(echo "$RESPONSE" | python3 -c "import sys,json; data=json.load(sys.stdin); print(data['data']['allSize'])" 2>/dev/null)

if [ "$COUNT" = "0" ] || [ -z "$COUNT" ]; then
  echo "[$(date)] 无新数据，退出" >> "$LOG_FILE"
  rm -f "$LOCK_FILE"
  exit 0
fi

echo "[$(date)] 发现 $COUNT 条新数据" >> "$LOG_FILE"

# 通过 agent 事件触发完整采集流程
# 使用 session 方式运行，绑定到当前 session 以接收结果
openclaw agent run "执行内部询价采集任务：调用 ask_reply_get 获取新数据，遍历 Findchips/云汉芯城/圣禾堂/嘉立创 四个网站采集型号数据，然后汇总提交到 ask_reply_return 接口。详细流程见 SKILL.md。" \
  --model minimax/MiniMax-M2.7 \
  --timeout 3600 \
  --session ask_collect_auto

RESULT=$?

if [ $RESULT -eq 0 ]; then
  echo "[$(date)] 采集任务完成" >> "$LOG_FILE"
else
  echo "[$(date)] 采集任务异常，退出码: $RESULT" >> "$LOG_FILE"
fi

# 删除锁文件
rm -f "$LOCK_FILE"
