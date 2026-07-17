#!/usr/bin/env python3
import argparse
import csv
import json
import os
import re
import smtplib
import subprocess
import sys
import time
from datetime import datetime
from email.header import Header
from email.mime.text import MIMEText
from pathlib import Path


DEFAULT_CONFIG = {
    "account": "may@chipslinking.com",
    "daily_limit": 200,
    "interval_seconds": 90,
    "money": 5,
    "xx_cli": "~/bin/xx_cli",
    "contact_source": "outputs/contacts_no_qq_unique_send.csv",
    "webhook_env": "XIANXIN_WECHAT_WEBHOOK",
    "qq_family_domains": ["qq.com", "vip.qq.com", "foxmail.com", "q.com"],
    "smtp_server": "smtp.exmail.qq.com",
    "smtp_port": 465,
    "smtp_user": "may@chipslinking.com",
    "smtp_pass": "Xian20250701",
    "smtp_from": "may@chipslinking.com",
}

HISTORY_HEADER = ["发送日期", "批次ID", "轮次", "账号", "客户公司", "客户称呼", "客户邮箱", "邮件主题", "状态", "失败原因", "发送时间", "库存批次/备注"]
SUPPRESSION_HEADER = ["客户邮箱", "类型", "原因", "记录时间", "来源邮件UID"]
PRICE_LEADS_HEADER = ["回复时间", "客户公司", "客户称呼", "客户邮箱", "型号", "品牌", "价格", "币种", "数量", "数量来源", "我方库存数量", "批号", "回复摘要", "邮件UID"]
FOLLOWUP_HEADER = ["回复时间", "客户公司", "客户称呼", "客户邮箱", "处理原因", "回复摘要", "邮件UID"]


def p(workspace, rel):
    return Path(workspace) / rel


def ensure_dirs(workspace):
    p(workspace, "work").mkdir(parents=True, exist_ok=True)
    p(workspace, "outputs").mkdir(parents=True, exist_ok=True)


def read_config(workspace):
    path = p(workspace, "work/xianxin_mail_config.json")
    if not path.exists():
        write_json(path, DEFAULT_CONFIG)
    data = json.loads(path.read_text(encoding="utf-8"))
    merged = dict(DEFAULT_CONFIG)
    merged.update(data)
    return merged


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def ensure_csv(path, header):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerow(header)


def read_rows(path):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def append_row(path, row):
    with path.open("a", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerow(row)


def xx(config):
    return str(Path(config["xx_cli"]).expanduser())


def is_qq_family(email, domains):
    e = (email or "").strip().lower()
    return "@.qq.com" in e or any(e.endswith("@" + d) for d in domains)


def init(args):
    ensure_dirs(args.workspace)
    config_path = p(args.workspace, "work/xianxin_mail_config.json")
    if not config_path.exists():
        write_json(config_path, DEFAULT_CONFIG)
    ensure_csv(p(args.workspace, "outputs/mail_send_history.csv"), HISTORY_HEADER)
    ensure_csv(p(args.workspace, "outputs/mail_suppression_list.csv"), SUPPRESSION_HEADER)
    ensure_csv(p(args.workspace, "outputs/customer_reply_price_leads.csv"), PRICE_LEADS_HEADER)
    ensure_csv(p(args.workspace, "outputs/customer_reply_needs_followup.csv"), FOLLOWUP_HEADER)
    print(f"initialized {args.workspace}")


def fetch_stock(args):
    config = read_config(args.workspace)
    out_json = p(args.workspace, f"work/stock_{args.date}.json")
    out_md = p(args.workspace, f"outputs/stock_{args.date}.md")
    pages = []
    page = 1
    while True:
        cmd = [xx(config), "stock", "list", "--start", args.date, "--end", args.date, "--page", str(page), "--size", "50", "--format", "json"]
        result = subprocess.run(cmd, text=True, capture_output=True, timeout=60)
        if result.returncode != 0:
            raise SystemExit(result.stderr or result.stdout)
        data = json.loads(result.stdout)
        pages.extend(data.get("list", []))
        if page * 50 >= int(data.get("allSize", 0)):
            break
        page += 1
    write_json(out_json, pages)
    with out_md.open("w", encoding="utf-8") as f:
        f.write(f"# Stock {args.date}\n\n")
        for r in pages:
            batch = f" / 批号: {r.get('batchName')}" if r.get("batchName") else ""
            f.write(f"- {r.get('modelName')} / {r.get('manufacturerName')} / {r.get('number')}{batch}\n")
    print(f"stock_rows={len(pages)} json={out_json} md={out_md}")


def clean_contacts(args):
    config = read_config(args.workspace)
    domains = config["qq_family_domains"]
    rows = read_rows(Path(args.source))
    kept, removed = [], []
    for r in rows:
        email = (r.get("邮箱") or r.get("email") or "").strip().lower()
        company = (r.get("公司") or r.get("companyName") or "").strip()
        name = (r.get("称呼") or r.get("linkmanName") or "").strip()
        if not email or is_qq_family(email, domains):
            removed.append([company, name, email])
            continue
        kept.append({"公司": company, "称呼": normalize_name(name), "邮箱": email})
    out = p(args.workspace, "outputs/contacts_no_qq_unique_send.csv")
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["公司", "称呼", "邮箱"])
        w.writeheader()
        for r in unique_by_email(kept):
            w.writerow(r)
    audit = p(args.workspace, "outputs/qq_email_filtered.csv")
    with audit.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["公司", "称呼", "邮箱"])
        w.writerows(removed)
    print(f"kept={len(unique_by_email(kept))} removed_qq={len(removed)}")


def normalize_name(name):
    if not name:
        return "您好"
    if re.search(r"[A-Za-z]", name):
        return name
    if any(x in name for x in ["小姐", "先生", "女士", "经理", "总", "采购", "工程"]):
        return name
    if re.fullmatch(r"[\u3400-\u9fff]{2,4}", name) and name not in {"姓名", "未知", "官网邮箱"}:
        return name[0] + "总"
    return name


def unique_by_email(rows):
    seen, out = set(), []
    for r in rows:
        e = r["邮箱"].lower()
        if e not in seen:
            seen.add(e)
            out.append(r)
    return out


def load_suppressed(workspace):
    return {(r.get("客户邮箱") or "").strip().lower() for r in read_rows(p(workspace, "outputs/mail_suppression_list.csv"))}


def current_round(history, contacts, suppressed, account):
    rounds = [int(r.get("轮次") or 1) for r in history if r.get("账号") == account and str(r.get("轮次") or "1").isdigit()]
    round_no = max(rounds) if rounds else 1
    eligible = {(r.get("邮箱") or "").lower() for r in contacts if (r.get("邮箱") or "").lower() not in suppressed}
    sent = {(r.get("客户邮箱") or "").lower() for r in history if r.get("账号") == account and r.get("状态") == "success" and str(r.get("轮次") or "1") == str(round_no)}
    return round_no + 1 if eligible and eligible.issubset(sent) else round_no


def generate_subject_and_intro(promoted_parts):
    """根据当日推广型号动态生成邮件标题和正文描述."""
    # 取品牌去重，最多取4个
    brands = []
    seen = set()
    for p in promoted_parts:
        b = p.get("brand", "").strip()
        if b and b not in seen:
            seen.add(b)
            brands.append(b)

    # 根据品牌数量生成标题
    if len(brands) == 0:
        title_brand = "现货"
    elif len(brands) <= 3:
        title_brand = "/".join(brands)
    else:
        title_brand = "/".join(brands[:3]) + " 等"

    # 判断主要品类
    models = [p.get("model", "").upper() for p in promoted_parts]
    all_models_text = " ".join(models)

    # 根据品牌和型号特征生成正文描述
    scenarios = []
    if any(b in seen for b in ["TI", "ADI", "ST", "MICROCHIP", "NXP", "INFINEON"]):
        scenarios.append("工控")
    if any(b in seen for b in ["TI", "ADI", "MAXIM"]):
        scenarios.append("仪器仪表")
    if any(b in seen for b in ["INFINEON", "ON", "VISHAY", "LITTELFUSE"]):
        scenarios.append("电源")
    if any(b in seen for b in ["RENESAS", "MICROCHIP", "GD", "ST"]):
        scenarios.append("嵌入式")
    if any("MCU" in m or "STM32" in m or "GD32" in m or "DSPIC" in m for m in models):
        scenarios.append("MCU/MPU")
    if any("MOS" in m or "IRF" in m or "BSC" in m or "IPT" in m for m in models):
        scenarios.append("MOS管")
    if any("OPA" in m or "ADA" in m or "AD" in m for m in models):
        scenarios.append("运放")
    if any("SN74" in m or "74LVC" in m or "74HC" in m for m in models):
        scenarios.append("逻辑")
    if any("TPS" in m or "LT" in m or "LM" in m for m in models):
        scenarios.append("电源管理")

    if not scenarios:
        scenarios = ["工控", "仪器仪表"]

    scenario_text = "、".join(scenarios[:4])

    return title_brand, scenario_text


def render_email(name, promoted_parts, scenario_text):
    rows = "\n".join(
        f"<tr><td>{part.get('model','')}</td><td>{part.get('brand','')}</td><td>{part.get('quantity','')}</td><td>{part.get('batch','')}</td></tr>"
        for part in promoted_parts
    )
    return f"""<html><body>
<p>{name or '您好'}，您好，</p>
<p>我司今日更新一批现货库存，适用于{scenario_text}等项目。</p>
<table border="1" cellspacing="0" cellpadding="6">
<tr><th>型号</th><th>品牌</th><th>数量</th><th>批号</th></tr>{rows}
</table>
<p>如您近期有 BOM、目标价或需求数量，欢迎直接回复。</p>
<p>如暂不方便接收库存推荐，回复"退订"即可移出后续列表。</p>
<p>谢谢！<br>May<br>闲芯</p>
</body></html>"""


def send_batch(args):
    config = read_config(args.workspace)
    init(args)
    contacts = read_rows(p(args.workspace, config["contact_source"]))
    history = read_rows(p(args.workspace, "outputs/mail_send_history.csv"))
    suppressed = load_suppressed(args.workspace)
    today = datetime.now().strftime("%Y-%m-%d")
    today_attempts = sum(1 for r in history if r.get("发送日期") == today and r.get("账号") == config["account"])
    remaining = max(0, int(config["daily_limit"]) - today_attempts)
    round_no = current_round(history, contacts, suppressed, config["account"])
    sent_this_round = {(r.get("客户邮箱") or "").lower() for r in history if r.get("账号") == config["account"] and r.get("状态") == "success" and str(r.get("轮次") or "1") == str(round_no)}
    selected = [r for r in contacts if (r.get("邮箱") or "").lower() not in suppressed and (r.get("邮箱") or "").lower() not in sent_this_round][:remaining]
    parts = json.loads(Path(args.parts).read_text(encoding="utf-8")) if args.parts else []
    if not parts:
        raise SystemExit("Provide --parts JSON with promoted parts before sending.")
    batch = datetime.now().strftime("%Y%m%d-%H%M%S")
    body_dir = p(args.workspace, "work/mail_bodies")
    body_dir.mkdir(exist_ok=True)

    # SMTP config
    smtp_host = config.get("smtp_server", "smtp.exmail.qq.com")
    smtp_port = int(config.get("smtp_port", 465))
    smtp_user = config.get("smtp_user", "may@chipslinking.com")
    smtp_pass = config.get("smtp_pass", "Xian20250701")
    smtp_from = config.get("smtp_from", "may@chipslinking.com")

    # 根据parts动态生成标题和正文场景描述
    title_brand, scenario_text = generate_subject_and_intro(parts)

    for i, c in enumerate(selected, 1):
        body = body_dir / f"{batch}-{i:03d}.html"
        body.write_text(render_email(c.get("称呼"), parts, scenario_text), encoding="utf-8")
        try:
            msg = MIMEText(body.read_text(encoding="utf-8"), "html", "utf-8")
            msg["Subject"] = Header(f"今日库存推荐：{title_brand} 现货", "utf-8")
            msg["From"] = smtp_from
            msg["To"] = c["邮箱"]
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=30) as smtp:
                smtp.login(smtp_user, smtp_pass)
                smtp.send_message(msg)
            status = "success"
            reason = ""
        except Exception as e:
            status = "failed"
            reason = str(e).replace("\n", " ")[:500]
        append_row(p(args.workspace, "outputs/mail_send_history.csv"), [today, batch, round_no, config["account"], c.get("公司"), c.get("称呼"), c.get("邮箱"), f"今日库存推荐：{title_brand} 现货", status, reason, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "daily inventory promotion"])
        print(f"{i}/{len(selected)} {status} {c['邮箱']}", flush=True)
        if i < len(selected):
            time.sleep(int(config["interval_seconds"]))


def check_replies(args):
    config = read_config(args.workspace)
    result = subprocess.run([xx(config), "mail", "new_mail", "--count", str(args.count), "--format", "json"], text=True, capture_output=True, timeout=60)
    if result.returncode != 0:
        raise SystemExit(result.stderr or result.stdout)
    data = json.loads(result.stdout)
    out = p(args.workspace, "work/new_mail_snapshot.json")
    write_json(out, data)
    print(f"new_count={data.get('newCount')} snapshot={out}")
    print("Read likely customer replies with xx_cli mail read_one --mark-read=false, then upload only model+price leads.")


def summarize(args):
    config = read_config(args.workspace)
    history = read_rows(p(args.workspace, "outputs/mail_send_history.csv"))
    today = datetime.now().strftime("%Y-%m-%d")
    today_rows = [r for r in history if r.get("发送日期") == today and r.get("账号") == config["account"]]
    summary = {
        "date": today,
        "attempts": len(today_rows),
        "success": sum(1 for r in today_rows if r.get("状态") == "success"),
        "failed": sum(1 for r in today_rows if r.get("状态") == "failed"),
    }
    write_json(p(args.workspace, f"outputs/daily_mail_task_summary_{today}.json"), summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.notify:
        webhook = os.environ.get(config.get("webhook_env", "XIANXIN_WECHAT_WEBHOOK"), "")
        if not webhook:
            print("notify skipped: webhook env var not set", file=sys.stderr)
            return
        content = (
            f"闲芯邮件任务日报（{today}）\n"
            f"发送尝试：{summary['attempts']}\n"
            f"发送成功：{summary['success']}\n"
            f"发送失败：{summary['failed']}"
        )
        payload = json.dumps({"msgtype": "text", "text": {"content": content}}, ensure_ascii=False)
        result = subprocess.run(["curl", "-sS", "-X", "POST", webhook, "-H", "Content-Type: application/json", "-d", payload], text=True, capture_output=True, timeout=20)
        print(result.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["init", "fetch-stock", "clean-contacts", "send-batch", "check-replies", "summarize"])
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--date")
    parser.add_argument("--source")
    parser.add_argument("--parts")
    parser.add_argument("--subject", default="今日优势库存推荐：工控/仪器仪表常用物料现货")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--notify", action="store_true")
    args = parser.parse_args()
    if args.command == "init":
        init(args)
    elif args.command == "fetch-stock":
        if not args.date:
            raise SystemExit("--date is required")
        fetch_stock(args)
    elif args.command == "clean-contacts":
        if not args.source:
            raise SystemExit("--source is required")
        clean_contacts(args)
    elif args.command == "send-batch":
        send_batch(args)
    elif args.command == "check-replies":
        check_replies(args)
    elif args.command == "summarize":
        summarize(args)


if __name__ == "__main__":
    main()
