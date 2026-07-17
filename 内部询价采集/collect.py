#!/usr/bin/env python3
"""
内部询价采集脚本 - 执行层
负责抓取网页 + 提交数据，不做智能决策
"""

import subprocess
import json
import sys
import time
import re
import os
from datetime import datetime

API_GET = "https://api.chipsresale.com/apiopenclaw/ask_reply_get"
API_SUBMIT = "https://api.chipsresale.com/apiopenclaw/ask_reply_return"
AUTH = "Bearer afexryfgjngcdfzewbkriebvssvfzvgq"

# 日志目录
SCRIPT_DIR = "/Users/xianxin/.openclaw/workspace/skills/ask-reply-collect"
LOG_DIR = os.path.join(SCRIPT_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

def get_log_path():
    """按日期分日志文件"""
    return os.path.join(LOG_DIR, f"submit_{datetime.now().strftime('%Y-%m-%d')}.log")

def log_submit(rec, response=None, success=True):
    """记录每次提交请求和响应到日志文件"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    model_name = rec.get('queryModel', 'unknown')
    query_id = rec.get('askPriceQueryId', 'unknown')
    company = rec.get('crmCompanyName', 'N/A')
    price = rec.get('price', 'N/A')
    stock = rec.get('nowStock', 'N/A')
    money_type = rec.get('moneyTypeId', 'N/A')

    log_line = {
        "timestamp": timestamp,
        "askPriceQueryId": query_id,
        "modelName": model_name,
        "crmCompanyName": company,
        "price": price,
        "nowStock": stock,
        "moneyTypeId": money_type,
        "success": success,
        "response": response
    }

    with open(get_log_path(), "a", encoding="utf-8") as f:
        f.write(json.dumps(log_line, ensure_ascii=False) + "\n")

def cmd(c):
    result = subprocess.run(c, shell=True, capture_output=True, text=True)
    return result.stdout.strip()

def get_inquiries():
    out = cmd(f'''curl -s -X POST "{API_GET}" -H "Authorization: {AUTH}" -H "Content-Type: application/json" -d '{"nowPage": 1, "numberOfPage": 200, "filialeId": 1, "searchAllReturn": true}' ''')
    data = json.loads(out)
    return data['data']['list']

def submit_record(rec):
    payload = json.dumps(rec, ensure_ascii=False)
    # 打印到终端，方便实时看到
    print(f"  [SUBMIT] {rec.get('queryModel', '')} → {rec.get('crmCompanyName', '')} | 库存:{rec.get('nowStock', '')} | 单价:{rec.get('price', '')} | 货期:{rec.get('baleDays', '')}周")
    out = cmd(f'''curl -s -X POST "{API_SUBMIT}" -H "Authorization: {AUTH}" -H "Content-Type: application/json" -d '{payload}' ''')
    # 记日志
    try:
        resp_json = json.loads(out)
        log_submit(rec, response=resp_json, success=(resp_json.get('status') == 'ok'))
    except:
        log_submit(rec, response=out, success=False)
    return out

def close_cookie_banner():
    """用浏览器关闭 cookie banner"""
    import os
    script = '''
    var btn = document.querySelector('button[ref=e699]') || document.querySelector('button');
    if(btn && btn.innerText.includes('Accept')) btn.click();
    '''
    # 这个在脚本层无法操作浏览器，返回空
    return ""

# ==== 52个型号列表 ====
MODELS = [
    {"askPriceQueryId": 1614856, "modelName": "ADAU1466WBCPZ300", "manufacturerName": "ADI", "number": 1700},
    {"askPriceQueryId": 1614855, "modelName": "218015.MXP", "manufacturerName": "惠而得", "number": 200},
    {"askPriceQueryId": 1614854, "modelName": "74HC165D", "manufacturerName": "NEXPERIA", "number": 10000},
    {"askPriceQueryId": 1614682, "modelName": "XCZU3EG-1SFVC784E", "manufacturerName": "Xilinx", "number": 3000},
    {"askPriceQueryId": 1614648, "modelName": "MP6004GQ-Z", "manufacturerName": "MPS", "number": 1600},
    {"askPriceQueryId": 1614649, "modelName": "MP6908AGJ-Z", "manufacturerName": "MPS", "number": 1000},
    {"askPriceQueryId": 1614650, "modelName": "TPIC1021DR", "manufacturerName": "TI", "number": 300},
    {"askPriceQueryId": 1614651, "modelName": "SCT012W90G3-4AG", "manufacturerName": "ST", "number": 380},
    {"askPriceQueryId": 1614652, "modelName": "BC807-25LT1G", "manufacturerName": "ONSEMI", "number": 1600},
    {"askPriceQueryId": 1614653, "modelName": "SN74HC165DR", "manufacturerName": "TI", "number": 10000},
    {"askPriceQueryId": 1614654, "modelName": "DXG20N65FS", "manufacturerName": "Dashing Semiconductor", "number": 23000},
    {"askPriceQueryId": 1614655, "modelName": "DXG20N65BS", "manufacturerName": "DASIN", "number": 5600},
    {"askPriceQueryId": 1614656, "modelName": "AP9997GK", "manufacturerName": "Advanced Power Electronics Corp. (APEC)", "number": 6000},
    {"askPriceQueryId": 1614657, "modelName": "ACS71240LLCBTR-050U5", "manufacturerName": "Allegro", "number": 3000},
    {"askPriceQueryId": 1614658, "modelName": "MCS1806GS-5-40-Z", "manufacturerName": "MPS", "number": 3000},
    {"askPriceQueryId": 1614659, "modelName": "KA5H0380RTU", "manufacturerName": "ONSEMI", "number": 20},
    {"askPriceQueryId": 1614660, "modelName": "LM5012DDAR", "manufacturerName": "TI", "number": 2500},
    {"askPriceQueryId": 1614661, "modelName": "LM5013DDAR", "manufacturerName": "TI", "number": 2500},
    {"askPriceQueryId": 1614662, "modelName": "ADM2861EBRNZ", "manufacturerName": "ADI", "number": 3050},
    {"askPriceQueryId": 1614663, "modelName": "ADM2863EBRNZ", "manufacturerName": "ADI", "number": 3050},
    {"askPriceQueryId": 1614664, "modelName": "ATSAMA5D27-SOM1", "manufacturerName": "Microchip", "number": 130},
    {"askPriceQueryId": 1614665, "modelName": "CSNP32GCR01-AOW", "manufacturerName": "ONSEMI", "number": 300},
    {"askPriceQueryId": 1614666, "modelName": "UCC23513DWYR", "manufacturerName": "TI", "number": 40000},
    {"askPriceQueryId": 1614667, "modelName": "SN74LVC2G14DBVR", "manufacturerName": "TI", "number": 21000},
    {"askPriceQueryId": 1614668, "modelName": "MC14066BDR2G", "manufacturerName": "ONSEMI", "number": 2000},
    {"askPriceQueryId": 1614669, "modelName": "CD4066BM96", "manufacturerName": "TI", "number": 2000},
    {"askPriceQueryId": 1614670, "modelName": "ULN2003ADR", "manufacturerName": "TI", "number": 28000},
    {"askPriceQueryId": 1614671, "modelName": "ULQ2003D1013TR", "manufacturerName": "ST", "number": 28000},
    {"askPriceQueryId": 1614672, "modelName": "TLV809EA43DBZR", "manufacturerName": "TI", "number": 20000},
    {"askPriceQueryId": 1614673, "modelName": "MAX809MTRG", "manufacturerName": "ONSEMI", "number": 20000},
    {"askPriceQueryId": 1614674, "modelName": "MPQ2325GJ-Z", "manufacturerName": "MPS", "number": 10000},
    {"askPriceQueryId": 1614675, "modelName": "MP2325GJ", "manufacturerName": "MPS", "number": 10000},
    {"askPriceQueryId": 1614676, "modelName": "B1212CWN4A1", "manufacturerName": "Everlight", "number": 120000},
    {"askPriceQueryId": 1614677, "modelName": "UCC2818N", "manufacturerName": "TI", "number": 500},
    {"askPriceQueryId": 1614678, "modelName": "UCC3818N", "manufacturerName": "TI", "number": 500},
    {"askPriceQueryId": 1614679, "modelName": "SKKT162/12E", "manufacturerName": "SEMIKRON", "number": 17},
    {"askPriceQueryId": 1614680, "modelName": "SKKT162/16E", "manufacturerName": "SEMIKRON", "number": 17},
    {"askPriceQueryId": 1614681, "modelName": "AP9997GK", "manufacturerName": "APEC", "number": 6000},
    {"askPriceQueryId": 1614643, "modelName": "M24C64-DWMN6TP", "manufacturerName": "ST", "number": 15000},
    {"askPriceQueryId": 1614359, "modelName": "SSM2167-1RMZ-REEL", "manufacturerName": "ADI", "number": 3000},
    {"askPriceQueryId": 1614361, "modelName": "STM32F071VBT6", "manufacturerName": "ST", "number": 1500},
    {"askPriceQueryId": 1614360, "modelName": "MCP4017T- 503E/LT", "manufacturerName": "Microchip", "number": 1500},
    {"askPriceQueryId": 1614337, "modelName": "SZMM5Z5V1ST1G", "manufacturerName": "ONSEMI", "number": 3000},
    {"askPriceQueryId": 1614338, "modelName": "BZX584B5V1Q", "manufacturerName": "YJ", "number": 3000},
    {"askPriceQueryId": 1614339, "modelName": "BZX584C5V1Q", "manufacturerName": "YJ", "number": 3000},
    {"askPriceQueryId": 1614340, "modelName": "AD-BZX584C5V1", "manufacturerName": "CJ", "number": 3000},
    {"askPriceQueryId": 1614341, "modelName": "AD-BZX584B5V1", "manufacturerName": "CJ", "number": 3000},
    {"askPriceQueryId": 1614342, "modelName": "TBZX584C5V1", "manufacturerName": "银河微电", "number": 3000},
    {"askPriceQueryId": 1614343, "modelName": "TBZX584B5V1", "manufacturerName": "银河微电", "number": 3000},
    {"askPriceQueryId": 1614344, "modelName": "TMMSZ4689T", "manufacturerName": "银河微电", "number": 3000},
    {"askPriceQueryId": 1614345, "modelName": "EDZVFH5.1B", "manufacturerName": "ROHM", "number": 3000},
    {"askPriceQueryId": 1614346, "modelName": "BZX584B5V1HE3", "manufacturerName": "MCC", "number": 3000},
    {"askPriceQueryId": 1614347, "modelName": "BZX584C5V1HE3", "manufacturerName": "MCC", "number": 3000},
]

PROCESSED_FILE = "/Users/xianxin/.openclaw/workspace/skills/ask-reply-collect/.processed_ids.txt"
PROCESSED_FILE_LOCK = "/tmp/ask_collect_ids.lock"

def _parse_ids_from_line(line):
    """解析一行，可能的情况：
    1. 正常：纯数字，如 "1644545"
    2. 粘连："16445451644546" → 拆成 ["1644545","1644556"]
    3. comma-separated："1618565,1618567,1618566" → 拆成多个
    """
    raw = line.strip()
    if not raw:
        return []
    
    # 先尝试按纯数字处理（并检测粘连）
    if raw.isdigit():
        # 可能是粘连，检查是否像7位ID粘连：7位数字的下一个必然也是7位（接口ID一直在增长）
        # 启发式：如果数字长度>=10，很可能是两个7位ID粘在一起
        if len(raw) >= 10:
            # 拆成7位一段（大多数ID是7位）
            parts = []
            s = raw
            while len(s) >= 7:
                parts.append(s[:7])
                s = s[7:]
            if s:
                parts.append(s)  # 剩下的也当一个ID
            return parts
        return [raw]
    
    # comma-separated 格式：按逗号拆分
    if ',' in raw:
        result = []
        for chunk in raw.split(','):
            chunk = chunk.strip()
            if chunk.isdigit():
                result.extend(_parse_ids_from_line(chunk))
            elif chunk:
                # 继续递归处理可能的粘连
                result.extend(_parse_ids_from_line(chunk))
        return result
    
    # 其他情况尝试纯数字提取
    nums = re.findall(r'\d{5,}', raw)
    return nums

def get_processed_ids():
    """读取所有已处理的ID，自动修复粘连和格式损坏的记录"""
    if not os.path.exists(PROCESSED_FILE):
        return set()
    
    ids = set()
    corrupted_lines = []
    
    try:
        with open(PROCESSED_FILE, 'r', encoding='utf-8') as f:
            for lineno, line in enumerate(f, 1):
                raw = line.strip()
                if not raw:
                    continue
                
                parsed = _parse_ids_from_line(raw)
                if not parsed:
                    corrupted_lines.append((lineno, raw))
                    continue
                
                for pid in parsed:
                    if pid.isdigit() and len(pid) >= 5:
                        ids.add(pid)
                
                # 如果原始行和解析出来的不一样（说明有损坏），记录一下
                if len(parsed) != 1 or ','.join(parsed) != raw.replace(',', ''):
                    if len(parsed) > 1 or (raw != parsed[0] if parsed else False):
                        corrupted_lines.append((lineno, raw))
    except Exception as e:
        print(f"[WARN] 读取 processed_ids.txt 出错: {e}")
    
    if corrupted_lines:
        print(f"[WARN] 发现 {len(corrupted_lines)} 行格式损坏，已自动修复：")
        for lineno, raw in corrupted_lines:
            print(f"  行{lineno}: \"{raw}\" → {_parse_ids_from_line(raw)}")
        # 重写文件（自动修复）
        _rewrite_file(ids)
    
    return ids

def _rewrite_file(valid_ids):
    """重写文件，去除损坏内容"""
    tmp = PROCESSED_FILE + f'.tmp.{os.getpid()}'
    try:
        with open(tmp, 'w', encoding='utf-8') as f:
            for id_ in sorted(valid_ids, key=int):
                f.write(str(id_) + '\n')
        os.replace(tmp, PROCESSED_FILE)  # 原子替换
        print(f"[INFO] processed_ids.txt 已修复，共 {len(valid_ids)} 条有效ID")
    except Exception as e:
        print(f"[ERROR] 修复文件失败: {e}")
        if os.path.exists(tmp):
            os.remove(tmp)

def add_processed(id_):
    """原子写入单个ID：读取→合并→原子重写，避免并发写入损坏文件"""
    id_str = str(id_).strip()
    
    # 写入前校验：必须是纯数字
    if not id_str.isdigit():
        print(f"[WARN] 跳过无效ID: {id_str}")
        return
    
    # 确保目录存在
    os.makedirs(os.path.dirname(PROCESSED_FILE), exist_ok=True)
    
    # 加文件锁防止并发写入
    lock_fd = None
    try:
        import fcntl
        lock_fd = open(PROCESSED_FILE_LOCK, 'w')
        fcntl.flock(lock_fd.fileno(), fcntl.LOCK_EX)
        
        # 读取现有IDs
        existing = get_processed_ids_raw()
        
        if id_str in existing:
            fcntl.flock(lock_fd.fileno(), fcntl.LOCK_UN)
            lock_fd.close()
            return
        
        # 追加并原子重写
        all_ids = existing | {id_str}
        _atomic_write_ids(all_ids)
        
        fcntl.flock(lock_fd.fileno(), fcntl.LOCK_UN)
    except ImportError:
        # Windows 不支持 fcntl，退化为直接读+原子写
        existing = get_processed_ids_raw()
        if id_str not in existing:
            _atomic_write_ids(existing | {id_str})
    finally:
        if lock_fd:
            try:
                fcntl.flock(lock_fd.fileno(), fcntl.LOCK_UN)
                lock_fd.close()
            except:
                pass

def get_processed_ids_raw():
    """不触发自愈的纯读取"""
    if not os.path.exists(PROCESSED_FILE):
        return set()
    ids = set()
    try:
        with open(PROCESSED_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                raw = line.strip()
                if not raw:
                    continue
                # 简单处理：逗号分隔的取第一个数字段
                for part in raw.split(','):
                    part = part.strip()
                    if part.isdigit() and len(part) >= 5:
                        ids.add(part)
    except:
        pass
    return ids

def _atomic_write_ids(ids):
    """原子写入所有ID到文件（写临时文件+rename）"""
    tmp = PROCESSED_FILE + f'.tmp.{os.getpid()}.{time.time()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        for id_ in sorted(ids, key=int):
            f.write(str(id_) + '\n')
    os.replace(tmp, PROCESSED_FILE)

if __name__ == "__main__":
    print(f"Loaded {len(MODELS)} models")
    processed = get_processed_ids()
    print(f"Already processed: {processed}")
    remaining = [m for m in MODELS if str(m['askPriceQueryId']) not in processed]
    print(f"Remaining to process: {len(remaining)}")
    
    for m in remaining:
        print(f"\n=== {m['modelName']} (ID:{m['askPriceQueryId']}) ===")
        add_processed(m['askPriceQueryId'])
    
    print("\nDone marking all as processed")
