# 2026-07-03 AutoSale cases: upload permission, enterprise WeChat, and sparse tag libraries

## 1. `internal-active-upload` returns `403 无市场流通操作权限`

Observed while processing valid 7/3 candidates. `internal-active-list --group 2` could still query market-circulation records, but every `internal-active-upload --filiale 2` attempt returned:

```json
{"code":403,"message":"无市场流通操作权限"}
```

Handling rule:
- Do **not** switch to another `filiale` just to make the command succeed. `filiale 2` is the correct group for market-circulation active uploads.
- Retry once or twice to rule out a transient command issue, but if the response remains 403, treat upload as blocked by permissions.
- Continue the parts of the workflow that are still valid: chat analysis, customer-push-inventory recording, and LabelMgmt tagging for non-enterprise-WeChat customers.
- In the final report/webhook, list the affected items under **待补传候选** with model/brand/qty/customer and explicitly say upload was blocked by `403 无市场流通操作权限`.
- Do not claim the item was uploaded, and do not invent group IDs.

## 2. Enterprise WeChat (`wework.qpic.cn`) customers

Example: Chloe / 大洋电机健聪 was an enterprise-WeChat customer and asked for `MPS MP174AGJ-Z 100K`. Because the account is enterprise WeChat:

- Skip LabelMgmt tagging (the system may show the row but the tag will not reliably persist).
- Keep the skill's default skip rule: do not upload/tag enterprise-WeChat customers unless the user explicitly overrides this class of customer.
- Still mention the meaningful signal in the final analysis as a skipped enterprise-WeChat demand, so the user can manually follow up if desired.

## 3. Sparse or delayed label libraries on Jane-like accounts

Jane's LabelMgmt account can have a very sparse tag library (e.g. only `询盘`) and newly created tags may not appear inside the customer add-tag dialog immediately, even after a page refresh.

Handling rule:
- Prefer existing available labels (e.g. `询盘`) when precise `一次询盘/多次询盘` labels are absent.
- If a newly created brand tag (e.g. `NEXPERIA/安世`) does not appear in the add-tag dialog after reload, report it as "品牌标签未能验证补上" rather than repeatedly creating duplicates.
- If the user later confirms a failed-looking tag was actually persisted and only the UI display was stale, accept the user's confirmation and do not keep retrying that customer.

## 4. Customer-push-inventory examples

Cleo / 丰骏源 Kevin sent inventory such as `S40FC008C3B1I00000`, `NT5AD256M16E4-JRI`, `NT5AD512M16C4-JRI`, `SDINBDG4-8G-ZAT`. This is customer-to-us inventory promotion, not a buy inquiry.

Handling rule:
- Do not upload as inquiry and do not add inquiry tags.
- Because both sides had same-day interaction, record it in the final webhook under **客户推库存记录**.
