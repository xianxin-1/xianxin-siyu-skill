# 2026-07-06 AutoSale cases: global xx_cli login, same-name label ambiguity, push-stock files

## Durable lessons

### xx_cli login is shared across Hermes tasks
- `xx_cli` login state is macOS-user-global, not per Hermes session/task.
- Another task/terminal logging into a different `xx_cli` account can silently change the account used by this workflow.
- Before `internal-active-upload --filiale 2`, run a small market-flow probe (for example `xx_cli price internal-active-list --group 2 --start <today> --end <today> --size 1 --format json`) and inspect whether the current login appears to have market-flow rights.
- If uploads return `403 无市场流通操作权限`, treat it as a credential/permission blocker. Do not switch to BOM/internal wrong groups. Record all valid candidates as 待补传 and report that the CLI account must be switched back to one with market-flow upload permission.

### LabelMgmt same-name customers: do not guess
- WeChatView can show multiple customers with the same display name (e.g. several `@李经理`).
- If LabelMgmt search returns many same-name rows, match by stable evidence before tagging: full remark/company, phone if visible, or avatar URL from WeChatView vs LabelMgmt row image.
- If the target avatar/remark cannot be safely matched in LabelMgmt, skip tagging and report `同名过多，未安全匹配到客户行`; do not tag a likely-but-unverified row.

### Existing tags can satisfy the task
- If LabelMgmt verification shows a customer already has the required brand + inquiry tags, do not reopen/retag unnecessarily. Report as `原已有所需标签，已验证`.
- Example: Cleo/华芯顿 already had `MARVELL + 多次询盘/询盘`; Cleo/同芯顺 already had `TI + 一次询盘/多次询盘`.

### Push-stock files are records, not inquiries
- Customer message like `库存出，看下有没有需求` plus an Excel file (e.g. `DLN260706.xlsx`) is customer push-stock.
- If there was real same-day interaction, record in final WeCom under `客户推库存记录`; do not upload inquiry and do not apply inquiry tags.

### Jane/NEXPERIA sparse tag library still occurs
- Jane account may have an `询盘` tag but no searchable `NEXPERIA/nexperia/安世/NE` brand tag in the add-label dialog.
- Try reasonable variants once. If all return empty, do not repeatedly recreate/retry in a dirty dialog; report brand tag not verified.
