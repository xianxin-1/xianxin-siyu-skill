#!/usr/bin/env python3
"""
闲芯ERP 出入库 — 邮件扫描 & 解析脚本
=====================================
入库：扫描 deliver030@roadsimple.net 到货通知 → 提取型号/数量/品牌
出库：扫描 wms01@roadsimple.net 出货通知 → 提取销售单号/型号/数量

用法:
  python3 scan.py              扫描今天的入库+出库
  python3 scan.py --days 7     扫描最近7天
  python3 scan.py --inbound    只看入库
  python3 scan.py --outbound   只看出库
"""
import imaplib, email, codecs, zipfile, xml.etree.ElementTree as ET, re, sys
from email.header import decode_header
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta

# ===== 配置 =====
EMAIL_ADDR = "claire@chipslinking.com"
EMAIL_PASS = "BpqmXSADCPfpDEaQ"
IMAP_SERVER = "imap.exmail.qq.com"
IMAP_PORT = 993

# 发件人筛选
INBOUND_SENDER = "deliver030@roadsimple.net"   # 入库（到货通知）
OUTBOUND_SENDER = "wms01@roadsimple.net"       # 出库（WMS出货通知）

# ===== 参数 =====
days = 0  # 默认今天
mode = "both"
for i, arg in enumerate(sys.argv):
    if arg == '--days' and i + 1 < len(sys.argv):
        days = int(sys.argv[i + 1])
    elif arg == '--inbound':
        mode = "inbound"
    elif arg == '--outbound':
        mode = "outbound"

since_date = (datetime.now() - timedelta(days=days)).strftime('%d-%b-%Y')
print(f"搜索范围: SINCE {since_date}, 模式: {mode}")
print("=" * 60)

# ===== 连接 =====
mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
mail.login(EMAIL_ADDR, EMAIL_PASS)

# 列出文件夹
status, fl = mail.list()
folders = []
for f in fl:
    if f:
        raw = f.decode('utf-8', errors='replace')
        parts = raw.split(' "/" ')
        if len(parts) >= 2:
            fn = parts[1].strip('"')
            try: dec = codecs.decode(fn, 'imap4-utf-7')
            except: dec = fn
            folders.append((fn, dec))

# ===== 搜索 =====
def search_mail(sender):
    """搜索指定发件人的邮件"""
    results = []
    for fn, dec in folders:
        try:
            mail.select(f'"{fn}"', readonly=True)
            s, msgs = mail.search(None, f'FROM "{sender}" SINCE "{since_date}"')
            if s != 'OK' or not msgs[0]: continue
            for mid in msgs[0].split():
                s2, d = mail.fetch(mid, '(RFC822)')
                if s2 != 'OK': continue
                msg = email.message_from_bytes(d[0][1])
                try: md = parsedate_to_datetime(msg.get('Date','')).replace(tzinfo=None)
                except: md = None
                subj = ""
                for p, enc in decode_header(msg.get("Subject","")):
                    if isinstance(p, bytes): subj += p.decode(enc or "utf-8", errors="replace")
                    else: subj += p
                results.append({'mid': mid, 'folder': dec, 'subject': subj, 'date': md, 'msg': msg})
        except: pass
    return results

# ===== 解析入库（deliver030 → 到货通知） =====
def parse_inbound(items):
    print("\n📦 入库（到货通知）")
    print("-" * 40)
    results = []
    for item in items:
        msg = item['msg']
        subj = item['subject']
        if "到货" not in subj: continue
        print(f"\n  📧 [{item['date']}] {subj}")

        # 方式1: xlsx附件
        for part in msg.walk():
            fn_at = part.get_filename()
            if not fn_at: continue
            fname = ""
            for p, enc in decode_header(fn_at):
                if isinstance(p, bytes): fname += p.decode(enc or "utf-8", errors="replace")
                else: fname += p
            if not fname.endswith('.xlsx'): continue
            save_path = f"/tmp/{fname}"
            with open(save_path, "wb") as f:
                f.write(part.get_payload(decode=True))
            try:
                with zipfile.ZipFile(save_path, "r") as z:
                    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
                    with z.open("xl/sharedStrings.xml") as f:
                        tree = ET.parse(f)
                        ss = ["".join(t.text or "" for t in si.iter(f"{ns}t"))
                              for si in tree.getroot().findall(f".//{ns}si")]
                    with z.open("xl/worksheets/sheet1.xml") as f:
                        tree = ET.parse(f)
                        for row in tree.getroot().findall(f".//{ns}row"):
                            cells = {}
                            for cell in row.findall(f"{ns}c"):
                                ref = cell.get("r", "")
                                col = "".join(c for c in ref if c.isalpha())
                                t = cell.get("t", "")
                                v_el = cell.find(f"{ns}v")
                                v = v_el.text if v_el is not None else ""
                                if t == "s" and v:
                                    cells[col] = ss[int(v)] if int(v) < len(ss) else ""
                                else:
                                    cells[col] = v
                            mpn = cells.get("AA", "").strip()
                            qty = cells.get("L", "").strip()
                            brand = cells.get("Z", "").strip()
                            if mpn and mpn not in ("MPN", "Material", ""):
                                results.append({'type':'入库','mpn':mpn,'qty':qty,'brand':brand,'source':fname})
                                print(f"     → {mpn} | qty={qty} | brand={brand}")
            except Exception as e:
                print(f"     ⚠️ 解析失败: {e}")

        # 方式2: 正文文本
        body = ""
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                charset = part.get_content_charset() or 'utf-8'
                body = part.get_payload(decode=True).decode(charset, errors='replace')
                break
        matches = re.findall(r'([A-Z0-9][A-Z0-9\-/]{3,30})\s+.*?数量\s*(\d+)', body)
        for mpn, qty in matches:
            results.append({'type':'入库','mpn':mpn,'qty':qty,'brand':'?','source':'正文'})
            print(f"     → {mpn} | qty={qty} | brand=? (正文)")
    return results

# ===== 解析出库（wms01 → WMS出货通知） =====
def parse_outbound(items):
    print("\n📤 出库（WMS出货通知）")
    print("-" * 40)
    results = []
    for item in items:
        msg = item['msg']
        subj = item['subject']
        print(f"\n  📧 [{item['date']}] {subj}")

        for part in msg.walk():
            fn_at = part.get_filename()
            if not fn_at: continue
            fname = ""
            for p, enc in decode_header(fn_at):
                if isinstance(p, bytes): fname += p.decode(enc or "utf-8", errors="replace")
                else: fname += p
            print(f"     附件: {fname} ({part.get_content_type()})")

            # .xls 出库报表（旧格式，需用xlrd或pandas解析）
            # 主题中提取 SR No
            sr_match = re.search(r'SR No #(GCB\d+)', subj)
            sr_no = sr_match.group(1) if sr_match else "?"
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', subj)
            rpt_date = date_match.group(1) if date_match else "?"
            results.append({
                'type': '出库', 'sr_no': sr_no, 'date': rpt_date,
                'file': fname, 'subject': subj
            })
            print(f"     → SR: {sr_no} | 日期: {rpt_date} | 报表: {fname}")
    return results

# ===== 执行 =====
all_results = []

if mode in ("both", "inbound"):
    inbound_items = search_mail(INBOUND_SENDER)
    print(f"\n找到 {len(inbound_items)} 封 deliver030 邮件")
    all_results.extend(parse_inbound(inbound_items))

if mode in ("both", "outbound"):
    outbound_items = search_mail(OUTBOUND_SENDER)
    print(f"\n找到 {len(outbound_items)} 封 wms01 邮件")
    all_results.extend(parse_outbound(outbound_items))

mail.logout()

# ===== 汇总 =====
print("\n" + "=" * 60)
print(f"📋 共 {len(all_results)} 条待处理")
if all_results:
    print("-" * 60)
    for r in all_results:
        if r['type'] == '入库':
            print(f"  [入库] {r['mpn']:<25} qty={r['qty']:<8} brand={r['brand']}")
        else:
            print(f"  [出库] SR={r['sr_no']} | {r['date']} | {r['file']}")

print("\n" + "=" * 60)
print("入库操作: xx_cli storeroom bill_in_list → bill_in_save")
print("出库操作: xx_cli storeroom bill_out_list → bill_out_info → bill_out_express_save")
