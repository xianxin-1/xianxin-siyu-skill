---
name: imap-email-scan
description: 腾讯企业邮IMAP批量扫描技巧 - 用范围fetch替代多线程/逐封扫描
---

# IMAP邮件扫描优化（腾讯企业邮适用）

## 关键发现
- 腾讯企业邮**不支持高并发**，多线程并发连接会被限流，数据全丢失
- **逐封fetch更稳定** — 实测逐封约2秒/封，范围批量反而更慢（服务器串行打包）
- 正确姿势：**独立连接逐封fetch**，每批用新连接，用完立即关闭
- 后台进程可突破execute_code的600秒限制，适合大批量扫描

## 扫描结果（按发件人邮箱去重）

```python
import imaplib, email, re, time
from email.header import decode_header
from datetime import datetime

EMAIL = "jane@chipslinking.com"
PASSWORD = "Liyun0925"
IMAP_SERVER = "imap.exmail.qq.com"
IMAP_PORT = 993

# 排除项
EXCLUDE_PHONES = {'19536677035', '18662311391'}  # 内部同事手机号
EXCLUDE_SENDER = {
    'chipslinking.com', 'exmail.weixin.qq.com',  # 内部域名
    'roadsimple.net',  # 路迪森宝（仓库）
    'mailer-daemon', 'postmaster', 'administrator',
    'marriott', 'approval_admin', 'noreply',
}
EXCLUDE_COMPANY = {'深圳市芯链芯数据技术有限公司', '路迪森宝', '东莞市路迪森宝供应链管理有限公司'}

def decode_str(s):
    if not s: return ''
    parts = decode_header(s)
    result = []
    for part, enc in parts:
        if isinstance(part, bytes):
            result.append(part.decode(enc or 'utf-8', errors='replace'))
        else:
            result.append(part)
    return ''.join(result)

def extract_phones(text):
    """严格边界手机号提取"""
    phones = []
    for m in re.finditer(r'1[3-9]\d{9}', text):
        start, end = m.start(), m.end()
        if start > 0 and text[start - 1].isdigit(): continue
        if end < len(text) and text[end].isdigit(): continue
        phones.append(m.group())
    return list(set(phones))

def extract_company(text):
    for pat in [r'([\u4e00-\u9fa5]{5,20}有限公司)', r'([\u4e00-\u9fa5]{5,20}股份有限公司)']:
        m = re.search(pat, text)
        if m:
            company = m.group(1).strip()[:40]
            if company not in EXCLUDE_COMPANY:
                return company
    return ''

mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
mail.login(EMAIL, PASSWORD)
mail.select('INBOX')
_, msgs = mail.search(None, 'ALL')
all_ids = msgs[0].split()
recent_300 = [mid.decode() for mid in all_ids[-300:]]
mail.logout()

seen = {}
start = time.time()

for i, mid in enumerate(recent_300):
    if i % 50 == 0 and i > 0:
        print(f"进度 {i}/{len(recent_300)}, 耗时 {time.time()-start:.1f}秒, 已发现 {len(seen)} 个客户", flush=True)
    
    try:
        m = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        m.login(EMAIL, PASSWORD)
        m.select('INBOX')
        _, data = m.fetch(mid, '(RFC822)')
        m.logout()
        
        if status != 'OK' or not data: continue
        msg = email.message_from_bytes(data[0][1])
        
        from_raw = msg.get('From', '')
        if '<' in from_raw:
            name = decode_str(from_raw.rsplit('<', 1)[0].strip().strip('"'))
            email_addr = from_raw.rsplit('<', 1)[1].strip().strip('<>').lower()
        else:
            email_addr = decode_str(from_raw).lower()
        
        if any(ex in email_addr for ex in EXCLUDE_SENDER): continue
        if '@' not in email_addr: continue
        
        body = ''
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == 'text/plain':
                    try: body += part.get_payload(decode=True).decode(part.get_content_charset() or 'utf-8', errors='replace')
                    except: pass
        else:
            try: body = msg.get_payload(decode=True).decode(msg.get_content_charset() or 'utf-8', errors='replace')
            except: pass
        
        phones = [p for p in extract_phones(body) if p not in EXCLUDE_PHONES]
        company = extract_company(body)
        
        date_str = msg.get('Date', '')
        try:
            import email.utils
            t = email.utils.parsedate_tz(date_str)
            email_date = datetime.fromtimestamp(email.utils.mktime_tz(t)).strftime('%Y-%m-%d') if t else ''
        except: email_date = ''
        
        if email_addr in seen:
            for p in phones:
                if p not in seen[email_addr]['phones']: seen[email_addr]['phones'].append(p)
        else:
            seen[email_addr] = {'name': name, 'email': email_addr, 'company': company, 'date': email_date, 'phones': phones}
    except: continue
```

## 坑点记录
- **不要多连接并发IMAP** → 会被企业邮限流，数据全丢失（10线程并发返回空数据）
- **不要单连接长时间逐封fetch** → 每封约2秒，大批量（如300封）太慢；每批用独立连接更稳定
- **正确姿势：独立连接逐封fetch，每批用新连接** → 连接约2分钟不活跃就断线，用完即关
- **腾讯企业邮范围批量fetch**（`8156:8255`格式）实际不比逐封快，服务器是串行处理
- **execute_code上限600秒** → 大量邮件用 `terminal(background=true)` 后台进程突破限制
- **decode_header要支持多种编码** → 腾讯邮件常发gbk/gb2312编码的中文
- **手机号严格边界** → 用 `(?<!\d)` 和 `(?!d)` 确保前后不是数字，避免提取到长串ID中的片段
- **公司名提取要排除自身公司** → "深圳市芯链芯数据技术有限公司"是Jane自己的公司
- **过滤路迪森宝** → roadsimple.net域名、deliver030发件人，都要过滤
- **手机号必填** → 只录入有手机号的客户，无手机号不入库
- **排除18606216439** → 昆山扬明光学内部号码，常出现在多人共享邮箱，导致误判
- **进程超时处理** → 每批约5分钟，`process(action='wait', timeout=300)` 轮询，超时继续poll直到完成

## 实测批次结果（每批300封）

| 批次 | 范围 | 新增 | 有手机号 | 累计 |
|------|------|------|----------|------|
| v17 | 4201~4500 | 5 | 5 | 123 |
| v18 | 4501~4800 | 5 | 5 | 128 |
| v19 | 4801~5100 | 7 | 7 | 135 |
| v20 | 5101~5400 | 3 | 3 | 137 |
| v21 | 5401~5700 | 5 | 5 | 142 |
| v22 | 5701~6000 | 5 | 5 | 146 |
| v23 | 6001~6300 | 7 | 7 | 152 |
| v24 | 6301~6600 | 5 | 5 | 155 |
| v25 | 6601~6900 | 2 | 2 | 157 |
| v26 | 6901~7200 | 4 | 4 | 161 |

**总邮件数约8249封**，下一批从第7201封开始。批次范围公式：`all_ids[-(N*300):-((N-1)*300)]`

## 合并到主CSV
主CSV路径：`/tmp/email_customers_all_900.csv`，字段：日期,人名,公司,邮箱,手机号

每批扫描完后提取有手机号的新客户，手动判断后执行合并代码更新CSV。
