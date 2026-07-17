---
name: "发询盘邮件"
version: "1.0.0"
description: "Execute the Xianxin daily inventory email workflow for chip/electronic-component trading: fetch factory stock with xx_cli, dynamically choose promoted parts, reuse and rotate a cleaned CRM contact list, send daily inventory promotion emails with rate limits, filter QQ-family addresses, process bounces/replies, upload valid customer price replies through xx_cli price internal-passive-response, and notify an Enterprise WeChat robot. Use when the user asks to run, continue, package, debug, or automate the Xianxin/闲芯 daily stock email sales task."
---
# Xianxin Daily Inventory Email

Use this skill for the recurring 闲芯 inventory-promotion workflow.

## Core Rules

- Use `~/bin/xx_cli` as the source of truth for stock, CRM, mail (for checking replies only), and internal passive replies.
- **Fetch factory stock via `xx_cli price ab-company-stock-list` instead of `xx_cli stock list`.** The new `ab-company-stock-list` command filters by A/B grade (A = 分析总价 > 75,000, B = > 7,500). This replaces the old `stock list` for picking promoted parts — only A/B grade stock should be selected for promotion. Parameters: `--start`, `--end`, `--page`, `--size` (max 100).
  - ⚠️ **`ab-company-stock-list` does NOT return quantity or batch.** It only returns grade, model name, manufacturer. After selecting graded candidates, use `xx_cli stock list --model <model>` to look up actual `number` and `batchName`.
- **Send emails directly via SMTP (smtp.exmail.qq.com:465 SSL) instead of `xx_cli mail send`.** Using the enterprise WeChat email account avoids TLS handshake failures and login expiry issues. Credentials stored in memory and in workspace config (`smtp_user`/`smtp_pass`/`smtp_from`). The send-batch script uses smtplib to send directly.
- **Email subject and body are dynamically generated from promoted parts, NOT hardcoded.** The script's `generate_subject_and_intro()` function extracts brand names and model categories to produce a fitting subject line (e.g. "今日库存推荐：TI/ADI/Microchip 等 现货") and body description (e.g. "适用于工控、仪器仪表、运放、电源管理"). Do not pass `--subject` to `send-batch` — the argument exists only for backward compatibility; the script auto-generates the subject. **The subject line should never mention "A/B级" or grading** — removed per user preference.
- Dynamically select promoted parts from the A/B graded results. **只要有A/B级库存就发邮件，不足10个也发。** Prioritize A-grade items first, then B-grade. Choose models that are **hot-selling and scarce in the recent 3 months** (market demand, allocation status, lead times). Consider: common demand and customer inquiries, known brands with strong application fit, industrial/automotive/telecom/instrumentation/repair relevance, quantity large enough to sell, batch freshness.
- For NetCOMPONENTS RFQ workflows, use the user's Chrome on `--remote-debugging-port=9222` for single-model human-like search/click/email collection. Do not run a blind bulk scraping loop; process one model at a time and do not auto-skip ambiguous Sponsored Results.
- RFQ sending: send by round-robin with the user-requested interval (default 60s), log every attempt, and filter `quotes@newark.com` from recipients.
- Reply checking: only upload internal passive replies when the reply body directly lists a price. Ignore link-only price/availability emails or messages asking for target/best price.
- Direct USD RFQ replies uploaded through `xx_cli price internal-passive-response` should use `--money 3`; include MOQ/stock/date code/lead time/NCNR/COO details in `--remark`.
- **netCOMPONENTS enrichment preference:** When enriching today's factory-sales models with supplier RFQ emails from netCOMPONENTS, use the user's Chrome launched as `/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`. It is OK to use the 9222 Chrome DevTools Protocol for element-level clicking/reading, but process models one at a time as human-like steps. Do **not** write/run a bulk scraping loop that searches all models and auto-skips; the user explicitly corrected this. For each model: search, inspect Sponsored Results, click each visible Supplier entry (usually up to 7), read only the email(s) in the E-Mail RFQ/sales contact area, then write the email(s) to the corresponding model row before moving on.
- **CRM contacts: prefer user-provided CSV over xx_cli export.** The user typically has pre-cleaned CSV files at paths like `/Users/xianxin/Documents/Codex/<date>/xian/outputs/may_crm_contacts_email_no_qq_unique_send.csv`. Ask for one before attempting xx_cli CRM export. xx_cli's `crm my_linkman_mail` only returns the current account's assigned contacts, not all company contacts.
- Filter all QQ-family addresses before sending: `qq.com`, `vip.qq.com`, `foxmail.com`, `q.com`, and malformed `@.qq.com`.
- Send at most 200 messages per account per day unless the user changes the rule. Default interval is 90 seconds per message (60s triggered 535 rate-limiting from Exmail).
- Rotate contacts by round: within a round, send each eligible email once; when the list is exhausted, automatically start the next round. Always skip suppression-list emails.
- After sending, check replies. Only upload internal passive replies when model and price are present. Quantity is optional; if missing, use our stock quantity.
- Add unsubscribes, bounces, complaints, and suppressed domains to the suppression list. TLS timeout failures from the send batch should also be added as temporary bounces.
- Notify the Enterprise WeChat robot at task end. The webhook URL is `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ec9a764d-ec4c-492d-8cab-20007d2c3511` (explicitly provided by the user 2026-06-26; the old key `b9dba4bc-f1ab-4a40-b279-cf2878ce5b48` is a fallback). Do not rely on XIANXIN_WECHAT_WEBHOOK env var — it is not set. Push via `curl -sS -X POST` with JSON payload `{"msgtype":"text","text":{"content":"..."}}`; check errcode=0 in response.

## Pitfalls

- **netCOMPONENTS collection is manual-assist, not blind bulk scraping.** The user explicitly allows the Chrome `--remote-debugging-port=9222` browser/CDP for precise element clicking and reading, but does not want a silent batch script that races through models and auto-skips failures. Search/verify/click/collect one model at a time; if asked to finish all without interim reports, keep per-model verification and logs and stop for CAPTCHA or ambiguous pages.
- **Sponsored Results vs Additional Results.** netCOMPONENTS can show overall `N line items found` while `Sponsored Results:` says `0 line items found`; those Additional Results are behind registration and should not be treated as collectable supplier emails.
- **Stock may be empty on first check but appear later.** Stock data arrives asynchronously during the day. If today's stock returns allSize=0, report "no stock today" and offer to check again later — the user may say "再去看一次" to re-check. **只要有A/B级库存就发邮件（不限条数）。** Do NOT auto-expand date range.
- **Do not treat parser failure as no results.** netCOMPONENTS result pages vary by model. If Sponsored Results is visible but the script/DOM selector cannot find Supplier cells, mark it for manual inspection and adapt to the current page; never record “no Sponsored Results” just because `#trv_0` or a fixed selector is absent.
- **Use the user-provided debug browser when specified.** In this workflow the user may launch Chrome with `--remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`; attach to that browser/session rather than another Chrome profile/port.
- **"只看今天" 意为精确日期.** When the user says "执行任务", check only today's date. Do not expand the range proactively.
- **xx_cli price ab-company-stock-list is the new stock source.** Do not use `xx_cli stock list` for picking promoted parts — only `ab-company-stock-list` has the A/B grade filter. This command has `--size` max 100 (not 50). It only returns records with 分析总价 > 7,500; if allSize is 0 there is no promotable graded stock.
- **xx_cli stock list --size parameter caps at 50.** Always use --size 50 if you need to fall back to `stock list` for non-promotion queries. Paginate with --page N for larger datasets.
- **allSize can be null/absent.** Treat both null and 0 as "no data" and stop early.
- **CRM my_linkman_mail pagination is unreliable.** Many pages return empty or error out. allCount is the COMPANY total (16,912), not the account's count. Avoid this export path — ask the user for a CSV file instead.
- **清洗后的联系人 CSV 格式:** Must have columns `公司, 称呼, 邮箱` (UTF-8 BOM). Copy to `outputs/contacts_no_qq_unique_send.csv` and update config's `contact_source` if needed.
- **企微 webhook 直接发.** Don't use env var XIANXIN_WECHAT_WEBHOOK — the actual webhook URL is in memory. Use `curl -sS -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=<key>" -H "Content-Type: application/json" -d '<json_payload>'`. Check errcode=0 in response to confirm.
- **Update xx_cli before each task.** The user may ask to update xx_cli at the start of a session (`curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli && chmod +x ~/bin/xx_cli`). Do not assume the installed version is current. If the user updates mid-task, check `stock list --help` for any new parameters.
- **Verify promoted-parts JSON after writing.** When creating/updating `promoted_parts_*.json` with quantity/batch data, `write_file` can be silently blocked by timeout or approval gate. The file may still have old/empty data. Always `cat` the file and parse it immediately after writing to confirm quantity/batch fields are present. This bit us on 2026-06-30: quantity data was written to a new file but a background send-batch launched before the data actually landed, producing emails with empty cells.
- **SMTP 535 "authentication failed" errors are rate-limiting, NOT bounces.** Sending 200 emails with 60-second intervals through Tencent Exmail SMTP can trigger brief throttling. The script logs these as "failed" but the credentials are correct and the addresses are valid. Do NOT add 535 failures to suppression list. Only add addresses with `550 Mailbox not found or access denied` to suppression list as real bounces. When the user asks "怎么那么多退信的", do NOT say these are bounces — explain it's SMTP rate-limiting and the addresses are valid. If 535 errors persist, increase the interval (currently 90s) or retry failed addresses in the next batch.
- **Email subject is auto-generated.** Do not pass `--subject` to `send-batch`; the script uses `generate_subject_and_intro()` to create the subject from the parts file. Never include "A/B级" or grading terms in the subject line — the user explicitly removed this.

## Files And Script

Use `scripts/xianxin_mail_task.py` for repeatable actions. It writes task state into the chosen workspace:

- `outputs/mail_send_history.csv`
- `outputs/mail_suppression_list.csv`
- `outputs/customer_reply_price_leads.csv`
- `outputs/customer_reply_needs_followup.csv`
- `work/xianxin_mail_config.json`

Read `references/workflow.md` when you need the full operational checklist or field mapping.
Read `references/netcomponents-rfq-workflow.md` for the NetCOMPONENTS → supplier email → RFQ send → reply price check → `xx_cli price internal-passive-response` workflow (including 工厂销售 enrichment and Exmail RFQ sending).
Read `references/netcomponents-supplier-email-enrichment.md` when enriching factory-sales model rows with netCOMPONENTS Sponsored Results supplier RFQ emails.
Read `references/netcomponents-sponsored-results.md` when the workflow needs to take today's 工厂销售组型号 from `xx_cli`, search netCOMPONENTS, and precisely locate Sponsored Results fields such as Supplier.

## Internal Factory-Sales Group Data Extraction

When the user asks to pull today's data from `内部被动回复-工厂销售组` or asks for factory-sales group model/brand/quantity data, use `xx_cli price internal-active-list` as the discovery step and group `1` as 工厂销售:

```bash
~/bin/xx_cli price internal-active-list \
  --group 1 \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --size 100 \
  --page 1 \
  --format json
```

Then download each returned `askPriceQueryGroupId` with:

```bash
~/bin/xx_cli price internal-active-download --bom <askPriceQueryGroupId> --output <workspace>/Group-<id>.xlsx
```

Parse the Excel columns `型号`, `厂商`, and `数量`; for a user-facing working table, aggregate by `型号 + 厂商` and keep the source `Group-<id>` values for traceability. `internal-passive-response` is for replying/uploading a response by model; it is not the list/query command for this discovery step.

See `references/factory-sales-netcomponents.md` for the tested extraction pattern and netCOMPONENTS search element details.

## Typical Workflow

1. **（仅首次/登录过期时执行）** Ensure `xx_cli` is installed and logged in.
   - Install: `curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli && chmod +x ~/bin/xx_cli`
   - Login: `~/bin/xx_cli login sendcode --mobile 13128836814` then `~/bin/xx_cli login login --mobile 13128836814 --code <验证码>`
   - Login lasts ~1 year (当前有效期至 2027-06-30). Only re-login if `账户密码错误` appears.
   - Test connectivity: `~/bin/xx_cli price ab-company-stock-list --start YYYY-MM-DD --end YYYY-MM-DD --size 1 --format json`. If TLS timeout, retry.
2. Initialize or inspect workspace config:
   - `python scripts/xianxin_mail_task.py init --workspace <workspace>`
3. Fetch current A/B graded factory stock, then enrich with quantity and batch:
   - Step A: `~/bin/xx_cli price ab-company-stock-list --start YYYY-MM-DD --end YYYY-MM-DD --page 1 --size 100 --format json`
     - This returns A/B grade, model, brand. **It does NOT include quantity or batch**.
   - Step B: For the selected models, look up quantity and batch from `xx_cli stock list --start YYYY-MM-DD --end YYYY-MM-DD --page 1 --size 50 --format json` (paginate if needed, max 50 per page). Match by `modelName` to get actual `number` and `batchName`.
   - Only A/B grade stock (A = 分析总价 > 75,000, B = > 7,500) should be used for promotion.
   - Dynamically review the graded results and select promoted parts. **只要有AB级库存就发，不限条数。** Fill in quantity and batch for each selected part.
4. Prepare contacts only when needed:
   - `python scripts/xianxin_mail_task.py clean-contacts --workspace <workspace> --source <crm_csv>`
   - Or use an already-cleaned contact file in `outputs/`.
5. Send the daily batch via SMTP (do NOT pass `--subject` — auto-generated from parts):
   - `python scripts/xianxin_mail_task.py send-batch --workspace <workspace> --parts <parts.json>`
   - The script auto-generates subject (e.g. "今日库存推荐：TI/ADI/Microchip 等 现货") and body description from the parts file. No `--subject` argument needed.
   - Sends via smtplib (smtp.exmail.qq.com:465 SSL). No need for xx_cli to be logged in.
   - If all 200 fail, check network connectivity (`curl -s smtp.exmail.qq.com:465`), then check credentials in workspace config.
   - If 535 "authentication failed" errors appear on some sends, it's SMTP rate limiting — the server may briefly throttle. The script continues; failed addresses can be retried in the next batch.
   - Verify the JSON file content after writing — the `write_file` can be silently blocked by timeout. Always `cat` and confirm quantity/batch fields are present.
   - Stop immediately if the user changes rules mid-run.
6. Process replies and bounces:
   - `python scripts/xianxin_mail_task.py check-replies --workspace <workspace>`
   - Upload valid price replies with `xx_cli price internal-passive-response`.
7. Summarize and notify:
   - `python scripts/xianxin_mail_task.py summarize --workspace <workspace> --notify`

## Internal Factory Sales Group Data Pull

When the user asks to pull today's data from “内部被动回复-工厂销售组” or factory-sales-group data containing model/brand/quantity, use the internal active list endpoints first; `price internal-passive-response` is for submitting replies by model, not for listing the group data.

1. Confirm today's date with `date` and install/update `~/bin/xx_cli` if the user provides the download command.
2. Query 工厂销售 group records for the exact date only:

```bash
~/bin/xx_cli price internal-active-list \
  --group 1 \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --size 100 \
  --page 1 \
  --format json
```

3. For each returned `askPriceQueryGroupId`, download the Excel details:

```bash
~/bin/xx_cli price internal-active-download \
  --bom <askPriceQueryGroupId> \
  --output <workspace>/Group-<askPriceQueryGroupId>.xlsx
```

4. Parse each Excel using columns `型号`, `数量`, `厂商` (brand), and optionally keep `封装`, `批号`, `添加人`, `创建时间`, `Group-*` for traceability.
5. Produce both raw rows and a deduplicated summary grouped by `型号+品牌`, summing numeric `数量`. Keep source group IDs in the summary so duplicate uploads are auditable.
6. If a download hits a transient TLS timeout, retry the same `internal-active-download` a few times before treating it as failed.

## Reply Upload Mapping

When a customer reply has a model and price:

- `model` -> `--model`
- customer company -> `--company`
- price -> `--price`
- currency -> `--money` (`5` for RMB by default)
- customer quantity or our stock quantity -> `--number`
- our stock quantity -> `--now-stock`
- batch -> `--batch`
- customer name -> `--linkman`
- customer email -> `--email`
- remark -> `客户邮件回复报价`

Never upload replies with no explicit price or no identifiable model.
