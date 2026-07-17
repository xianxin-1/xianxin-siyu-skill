#!/usr/bin/env python3
"""
邮件联系人采集脚本
从 jane@chipslinking.com 批量提取客户联系信息

用法: python3 extract_emails.py
输出: 屏幕打印 + /tmp/email_extract.csv
"""

import imaplib
import email
from email.header import decode_header
import re
import time
from datetime import datetime
import csv

# ========== 配置 ==========
EMAIL = "jane@chipslinking.com"
PASSWORD = "Liyun0925"
IMAP_SERVER = "imap.exmail.qq.com"
IMAP_PORT = 993

# 扫描范围（最新 N 封）
SCAN_LIMIT = 100

# 排除的发件人域名
EXCLUDE_DOMAIN = {
    'chipslinking.com', 'exmail.weixin.qq.com', 'roadsimple.net',
    'mailer-daemon', 'postmaster', 'administrator',
    'approval_admin', 'noreply', 'no-reply', 'mail delivery',
    'unicom154', 'lgespadmin',
}

# 内部手机号（出现在签名区说明是 Jane/Roy 自己的签名，不是收件人的）
OWN_PHONES = {'19536677035', '18662311391', '18913059312'}

# 排除的姓名关键词（公司名、联系方式等不能当人名）
EXCLUDE_NAME_CHARS = {
    '有限公司', '股份有限公司', '邮箱', '电话', '传真', '地址',
    '邮编', '网站', '微信', 'mobile', 'tel', 'fax', 'skype',
    'qq', 'wechat', '管理', '日期', '深圳', '上海', '苏州', '北京',
}


# ========== 工具函数 ==========

def decode_str(s):
    """解码 email.header，支持 Header 对象和字符串"""
    if s is None:
        return ''
    if isinstance(s, email.header.Header):
        return str(s)
    parts = decode_header(s)
    result = []
    for part, enc in parts:
        try:
            if isinstance(part, bytes):
                result.append(part.decode(enc or 'utf-8', errors='replace'))
            else:
                result.append(str(part))
        except Exception:
            result.append(str(part))
    return ''.join(result)


def extract_phones(text):
    """
    从文本中提取手机号（空格无关）
    +86 后面可以有空格也可以没有
    """
    cleaned = re.sub(r'[\s\-]', '', text)
    phones = []
    for m in re.finditer(r'\+86(\d{11})', cleaned):
        d = m.group(1)
        if d[0] == '1' and d[1] in '3456789':
            phones.append(d)
    for m in re.finditer(r'1[3-9]\d{9}', cleaned):
        phones.append(m.group())
    return list(set(phones))


def is_header_line(line):
    """判断是否是邮件 header 行（支持 \\r 结尾）"""
    line = line.rstrip('\r\n')
    return bool(re.match(r'^(From|Sent|To|Cc|Subject|Bcc|Reply-To|Date):\s', line, re.IGNORECASE))


def is_header_block_start(line):
    """
    判断是否是邮件 Header 引用块的开头行。
    邮件回复链通常长这样：
      From: Roy Dong
      Sent: Tuesday, May 19, 2026 1:51 PM
      To: Helen Huang
    连续3行都是 Header 格式即认为是引用块起点。
    """
    line = line.strip()
    if not line:
        return False
    # 匹配 "From: xxx" 或 "From xxx <xxx>" 格式
    return bool(re.match(r'^From:\s', line, re.IGNORECASE))


def looks_like_email(text):
    """判断字符串是否像邮箱地址"""
    return bool(re.match(r'^[\w\.\-]+@[\w\.\-]+\.\w+$', text.strip(), re.IGNORECASE))


def is_valid_email(email_str):
    """验证邮箱是否有效（非内部域名、非图片附件）"""
    if not email_str or '@' not in email_str:
        return False
    e = email_str.lower()
    # 排除图片/附件类"邮箱"
    if any(x in e for x in ['image00', 'cid:', 'attachment', 'logo', '.png', '.jpg', 'gif', 'varemail']):
        return False
    if any(ex in e for ex in EXCLUDE_DOMAIN):
        return False
    if not re.match(r'^[\w\.\-]+@[\w\.\-]+\.\w+$', e):
        return False
    return True


def get_body(msg):
    """提取 text/plain 部分"""
    parts_text = []
    for part in msg.walk():
        if part.get_content_type() == 'text/plain':
            try:
                cs = part.get_content_charset() or 'utf-8'
                text = part.get_payload(decode=True).decode(cs, errors='replace')
                parts_text.append(text)
            except Exception:
                pass
    return '\n'.join(parts_text)


# ========== 核心提取逻辑 ==========

def extract_from_body(body, from_email, from_name):
    """
    从邮件正文中提取手机号、公司名、额外姓名。
    返回: {'phones': [...], 'company': 'xxx', 'extra_name': 'xxx'}
    """
    lines = body.strip().split('\n')

    # ---- 反向扫描签名区 ----
    sig_lines = []
    in_sig = False

    for line in reversed(lines):
        line_s = line.strip()
        if is_header_line(line_s):
            break
        if is_header_block_start(line_s):
            break
        has_marker = any(x in line_s for x in ['M:', 'T:', 'Mobile:', 'Tel:', '+86', 'Direct:', '直线']) or \
                    bool(re.search(r'1[3-9]\d{9}', re.sub(r'[\s\-]', '', line_s)))
        if has_marker:
            in_sig = True
        if in_sig:
            sig_lines.insert(0, line_s)

    # ---- 保护逻辑：如果签名区含 OWN_PHONES，说明是 Jane/Roy 自己的签名 ----
    all_sig_phones = [p for l in sig_lines for p in extract_phones(l)]
    if any(p in OWN_PHONES for p in all_sig_phones):
        return {'phones': [], 'company': '', 'extra_name': ''}

    phones = []
    company = ''
    extra_name = ''

    if sig_lines:
        sig_text = '\n'.join(sig_lines)

        # 提取手机号：优先从含 M:/Mobile: 的行提取
        phone_lines = [l for l in sig_lines if any(x in l for x in ['M:', 'Mobile:', '+86'])]
        for pl in phone_lines:
            phones.extend(extract_phones(pl))

        # 提取公司名
        m = re.search(r'([\u4e00-\u9fa5]{5,20}有限公司)', sig_text)
        if m:
            company = m.group(1)

        # 从签名区提取额外中文名（姓名的中文补充）
        if from_name:
            m = re.search(rf'({re.escape(from_name.strip())})[\s]*([\u4e00-\u9fa5]{{2,4}})(?:\s|$|[\|,])', sig_text)
            if m:
                extra_name = m.group(2)

        if not extra_name:
            for line in sig_lines:
                line = line.strip()
                if re.match(r'^[\u4e00-\u9fa5]{2,4}$', line):
                    if not any(n in line for n in EXCLUDE_NAME_CHARS):
                        extra_name = line
                        break
    else:
        # 无签名区时，从正文末尾向上找纯中文2~4字
        for line in reversed(lines):
            line = line.strip()
            if is_header_line(line):
                break
            if not line:
                continue
            if from_name:
                m = re.search(rf'({re.escape(from_name.strip())})[\s]*([\u4e00-\u9fa5]{{2,4}})(?:\s|$|[\|,])', line)
                if m:
                    extra_name = m.group(2)
                    break
            if re.match(r'^[\u4e00-\u9fa5]{2,4}$', line):
                if not any(n in line for n in EXCLUDE_NAME_CHARS):
                    extra_name = line
                    break
            if line:
                break

    # 过滤掉内部手机号
    phones = [p for p in phones if p not in OWN_PHONES]
    phones = list(set(phones))

    return {'phones': phones, 'company': company, 'extra_name': extra_name}


# ========== 主流程 ==========

def main():
    print(f"登录邮箱: {EMAIL}", flush=True)

    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.login(EMAIL, PASSWORD)
    mail.select('INBOX')

    status, messages = mail.search(None, 'ALL')
    all_ids = messages[0].split()
    batch = [mid.decode() for mid in all_ids[-SCAN_LIMIT:]]

    print(f"扫描范围: 最新{len(batch)}封, ID {batch[0]}~{batch[-1]}", flush=True)

    start = time.time()
    records = []

    for i, mid in enumerate(batch):
        if i % 20 == 0:
            elapsed = time.time() - start
            print(f"进度 {i}/{len(batch)}, 耗时 {elapsed:.1f}秒", flush=True)

        try:
            status, data = mail.fetch(mid, '(RFC822)')
            if status != 'OK':
                continue
            msg = email.message_from_bytes(data[0][1])

            # ---- 解析 From ----
            from_raw = msg.get('From', '')
            from_email = ''
            from_name = ''
            if '<' in from_raw:
                parts = from_raw.rsplit('<', 1)
                from_name = decode_str(parts[0].strip().strip('"'))
                from_email = parts[1].strip().strip('<>').lower()
            else:
                from_email = decode_str(from_raw).lower().strip()
                from_name = ''

            # ---- 解析日期 ----
            date_str = msg.get('Date', '')
            try:
                import email.utils
                t = email.utils.parsedate_tz(date_str)
                email_date = datetime.fromtimestamp(email.utils.mktime_tz(t)).strftime('%Y-%m-%d') if t else ''
            except Exception:
                email_date = ''

            # ---- 过滤非客户 ----
            if any(ex in from_email for ex in EXCLUDE_DOMAIN):
                continue
            if '@' not in from_email:
                continue
            # 邮箱格式不能当姓名
            if from_name and looks_like_email(from_name):
                from_name = ''

            # ---- 提取正文签名信息 ----
            body = get_body(msg)
            sig_info = extract_from_body(body, from_email, from_name)

            # ---- 组合姓名 ----
            name = from_name if from_name else sig_info['extra_name']
            if not name:
                continue  # 无姓名则跳过

            records.append({
                'date': email_date,
                'name': name,
                'email': from_email if is_valid_email(from_email) else '',
                'company': sig_info['company'],
                'phones': sig_info['phones'],
            })
        except Exception as e:
            continue

    elapsed = time.time() - start
    print(f"\n原始提取: {len(records)} 条, 耗时 {elapsed:.1f}秒", flush=True)

    # ---- 去重（按邮箱合并） ----
    seen = {}
    for rec in records:
        key = rec['email']
        if key not in seen:
            seen[key] = rec
        else:
            seen[key]['phones'] = list(set(seen[key]['phones'] + rec['phones']))
            if rec['date'] > seen[key]['date']:
                seen[key]['date'] = rec['date']

    deduped = list(seen.values())
    print(f"去重后: {len(deduped)} 条", flush=True)
    print(f"有手机号: {sum(1 for v in deduped if v['phones'])} 条", flush=True)

    # ---- 输出结果 ----
    print("\n=== 全部结果 ===")
    for v in sorted(deduped, key=lambda x: x.get('date') or '', reverse=True):
        phone_str = ', '.join(v['phones']) if v['phones'] else ''
        print(f"  {v['date']} | {v['name']} | {v['company']} | {v['email']} | {phone_str}")

    # ---- 写入 CSV ----
    csv_path = '/tmp/email_extract.csv'
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['日期', '姓名', '公司', '邮箱', '手机'])
        for info in sorted(deduped, key=lambda x: x.get('date') or '', reverse=True):
            writer.writerow([
                info['date'],
                info['name'],
                info['company'],
                info['email'],
                ', '.join(info['phones']) if info['phones'] else '',
            ])

    print(f"\nCSV 已写入: {csv_path}", flush=True)
    mail.logout()


if __name__ == '__main__':
    main()
