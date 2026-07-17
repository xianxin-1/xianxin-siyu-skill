#!/bin/bash
# 内部询价自动采集脚本 - 每15分钟自动执行
# 2026-04-02

COOKIE_FILE="/Users/xianxin/.openclaw/workspace/skills/ask-reply-collect/.processed_ids.txt"
LOG_FILE="/Users/xianxin/.openclaw/workspace/skills/ask-reply-collect/.last_run.log"

# 获取所有询价列表
RESULT=$(curl -s -X POST "https://api.chipsresale.com/apiopenclaw/ask_reply_get" \
  -H "Authorization: Bearer afexryfgjngcdfzewbkriebvssvfzvgq" \
  -H "Content-Type: application/json" \
  -d '{
    "nowPage": 1,
    "numberOfPage": 200,
    "filialeId": 1,
    "searchAllReturn": true
  }')

# 提取列表
echo "$RESULT" | python3 -c "
import sys, json, subprocess, re

data = json.load(sys.stdin)
inquiries = data.get('data', {}).get('list', [])

# 读取已处理ID
try:
    with open('$COOKIE_FILE', 'r') as f:
        processed = set(line.strip() for line in f)
except:
    processed = set()

new_count = 0
for item in inquiries:
    ask_id = str(item['askPriceQueryId'])
    model = item['modelName']
    manufacturer = item['manufacturerName']
    number = item['number']
    
    # 检查是否已处理
    if ask_id in processed:
        continue
    
    new_count += 1
    print(f'NEW: askPriceQueryId={ask_id} model={model} manufacturer={manufacturer} number={number}')

print(f'TOTAL_NEW: {new_count}', file=sys.stderr)
" 2>&1

NEW_OUTPUT=$(echo "$RESULT" | python3 -c "
import sys, json, subprocess, re

data = json.load(sys.stdin)
inquiries = data.get('data', {}).get('list', [])

try:
    with open('$COOKIE_FILE', 'r') as f:
        processed = set(line.strip() for line in f)
except:
    processed = set()

for item in inquiries:
    ask_id = str(item['askPriceQueryId'])
    model = item['modelName']
    manufacturer = item['manufacturerName']
    number = item['number']
    
    if ask_id in processed:
        continue
    
    print(f'NEW: askPriceQueryId={ask_id} model={model} manufacturer={manufacturer} number={number}')
" 2>&1)

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Run started" > "$LOG_FILE"
echo "$NEW_OUTPUT" >> "$LOG_FILE"

# 如果有新询价，打印摘要供后续处理
if echo "$NEW_OUTPUT" | grep -q "^NEW:"; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') Found new inquiries" >> "$LOG_FILE"
fi
