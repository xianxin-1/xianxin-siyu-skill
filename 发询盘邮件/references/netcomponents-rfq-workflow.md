# NetCOMPONENTS RFQ Workflow Notes

Use for 闲芯工厂销售组 RFQ tasks that start from `xx_cli price internal-active-list --group 1` data and require supplier emails, RFQ sending, reply checking, and internal passive replies.

## 1. Source data

- Query today's 工厂销售组 with:
  ```bash
  ~/bin/xx_cli price internal-active-list --group 1 --start YYYY-MM-DD --end YYYY-MM-DD --size 100 --page 1 --format json
  ```
- Download each `askPriceQueryGroupId` with:
  ```bash
  ~/bin/xx_cli price internal-active-download --bom <group_id> --output <file.xlsx>
  ```
- Build a table with at least: 型号, 品牌, 数量, 来源组号.

## 2. NetCOMPONENTS supplier email collection

User preference: do **not** run a bulk scraping loop. Use the user's Chrome launched with:

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222
```

Use the 9222 DevTools/CDP connection only to simulate human single-step work:

1. Search one model at a time.
2. Inspect Sponsored Results.
3. Click Supplier rows one by one.
4. Read only the E-Mail RFQ email address(es).
5. Write the email(s) back to the corresponding model row.
6. Continue to the next model.

Important distinctions:

- `Sponsored Results: 0 line items found` means no accessible sponsor emails even if `Additional Results` exists. Do not treat Additional Results as usable email data.
- If a sponsored supplier page exposes multiple regional emails, record all directly visible email addresses unless the user narrows the rule.
- Filter `quotes@newark.com` for future RFQ sending; do not send to it.

## 3. RFQ subject/body generation

For each model row, generate separate columns, not combined text:

- `邮件主题`: `RFQ：<型号> <品牌> <数量>`
- `邮件正文`:
  ```text
  Dear Sales:
  Please check and quote:
  <型号>    <品牌>    <数量>
  ```

Quantity formatting preference: whole thousands can be shortened to `K` (e.g. `6000` -> `6K`, `10000` -> `10K`). Non-even thousands can remain numeric unless the user specifies otherwise.

## 4. RFQ sending

- Use the Tencent Enterprise mailbox credentials provided by the user for the current run.
- Verify IMAP and SMTP login before sending.
- Send only rows with supplier emails, excluding filtered addresses such as `quotes@newark.com`.
- Send by round-robin across models: first email for each model, then second email for each model, etc.
- Default interval: 60 seconds between messages.
- Log every send attempt with timestamp, model, recipient, subject, status, and error.

## 5. Reply checking

- Check INBOX for replies to the RFQ emails.
- Inspect the actual reply body before the quoted original message.
- Only treat a reply as a valid quote if the body directly lists a price (examples: `$0.57 each`, `USD 0.57`, `$0.0046 each`).
- Ignore emails that only contain a login link or “price and availability” link with no direct price in the body.
- Categorize no-stock, no-bid, MOQ-only, auto-reply, and “send target price/best quote” messages as no direct price.

## 6. Internal passive reply upload

For direct price replies, upload via:

```bash
~/bin/xx_cli price internal-passive-response \
  --model '<original model>' \
  --company '<supplier company>' \
  --price '<price>' \
  --money 3 \
  --number '<quoted MOQ or requested quantity>' \
  --now-stock '<quoted stock or table qty>' \
  --batch '<quoted DC/batch if present>' \
  --query-model '<quoted replacement model if different>' \
  --query-mfr '<quoted manufacturer if present>' \
  --linkman '<contact name>' \
  --email '<contact email>' \
  --remark '<condensed quote details>' \
  --format json
```

Notes:

- Use `--money 3` for USD quotes.
- For drop-in replacements, pass the original RFQ model to `--model` and the quoted replacement to `--query-model`.
- Include MOQ, stock, date code, trace/cert status, NCNR, COO, and lead time in `--remark` when present.
- Success is `{"status":"ok","count":...}`.

## 7. WeCom notification

At task end, send a concise summary to the Enterprise WeChat webhook with:

- source rows/models,
- supplier emails collected,
- RFQ send success/failure counts,
- direct-price replies found,
- internal passive replies uploaded,
- output folder path.
