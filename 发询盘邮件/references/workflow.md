# Xianxin Daily Inventory Email Workflow

## State Files

Use the task workspace, not the skill folder, for data:

- `work/xianxin_mail_config.json`: account, SMTP credentials, limits, contact source.
- `outputs/mail_send_history.csv`: one row per send attempt.
- `outputs/mail_suppression_list.csv`: bounces, unsubscribes, complaint-risk emails, and domain filters.
- `outputs/customer_reply_price_leads.csv`: replies with model + price.
- `outputs/customer_reply_needs_followup.csv`: replies that need manual handling.

Do not store passwords, authorization codes, or full webhook URLs in skill files. Prefer workspace config.

## Dynamic Hot-Part Selection (A/B Grade Only)

**Step 1 — Get A/B graded list:**
```bash
xx_cli price ab-company-stock-list --start YYYY-MM-DD --end YYYY-MM-DD --page 1 --size 100 --format json
```

Grading rules:
- **A级**: 分析总价 > 75,000
- **B级**: 分析总价 > 7,500 (剩余)
- Records with 分析总价 ≤ 7,500 are not returned.

⚠️ **Note:** `ab-company-stock-list` returns only: grade, model name, manufacturer. It does **NOT** include quantity (`number`) or batch (`batchName`).

**Step 2 — Enrich with quantity and batch:**
After selecting candidate models from the A/B list, look up their actual quantity and batch using `xx_cli stock list`. Paginate through pages (max 50 per page), match by `modelName`, and extract `number` and `batchName`:

```bash
xx_cli stock list --start YYYY-MM-DD --end YYYY-MM-DD --page 1 --size 50 --format json
```

For each run, fetch the current stock and choose promoted parts. Consider:

- **Hot-selling and scarce parts in the recent 3 months** (market demand, allocation status, lead times),
- common demand and customer familiarity,
- known brands or strong application fit,
- industrial/automotive/telecom/instrumentation/repair relevance,
- quantity large enough to sell,
- batch availability and freshness,
- whether the part is good for email body display.

Brands from previous runs are examples only, not fixed rules.
**只要有A/B级库存就发邮件，不足10个也发。** Prioritize A-grade items first, then B-grade.

## Contact Handling

CRM extraction is one-time per account unless refreshed. Clean contacts as follows:

- Keep `公司 / 称呼 / 邮箱`.
- Convert pure Chinese full names to `姓 + 总`.
- Keep existing titles such as `小姐`, `先生`, `经理`, `总`.
- Keep English or mixed English/Chinese names.
- Remove system/generic contacts: `官网邮箱`, `姓名`, `未知`, `sales`, `团队`, `no-reply`, SaaS notifications, bounces.
- Remove QQ-family domains: `qq.com`, `vip.qq.com`, `foxmail.com`, `q.com`, malformed `@.qq.com`.

## Sending

Default rules:

- account: configured per run,
- daily limit: 200 attempts,
- interval: 90 seconds (60s triggered 535 rate-limiting from Exmail),
- rotate by round,
- stop if the user changes the rules,
- write every attempt to history immediately.

**Transport:** Direct SMTP via `smtp.exmail.qq.com:465` SSL using `may@chipslinking.com` credentials. Not via xx_cli. Credentials in config (smtp_user/smtp_pass/smtp_from).

Use HTML body with a plain business tone. Include:

- personalized salutation,
- small promoted-parts table,
- model, brand, quantity, batch if available,
- request for BOM, target price, and quantity,
- unsubscribe sentence.

Avoid large attachments and spammy wording.

## Replies

After sending, inspect unread mail and same-day replies. Categorize:

- bounce: add to suppression list,
- unsubscribe: add to suppression list,
- auto-reply/system: ignore or follow-up table,
- customer reply without price: follow-up table,
- customer reply with model + price: price lead.

Quantity rule:

- If customer writes quantity, use it.
- If no quantity, use our stock quantity for the model.

## Internal Passive Reply Upload

Use:

```bash
xx_cli price internal-passive-response \
  --model "<model>" \
  --company "<customer company>" \
  --price "<price>" \
  --money 5 \
  --number "<quantity>" \
  --now-stock "<our stock quantity>" \
  --batch "<batch if any>" \
  --linkman "<customer name>" \
  --email "<customer email>" \
  --remark "客户邮件回复报价" \
  --format json
```

Log successful and failed uploads. Never upload without explicit price.
