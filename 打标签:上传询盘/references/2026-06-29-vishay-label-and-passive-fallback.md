# 2026-06-29 AutoSale cases: per-account label creation, VISHAY, passive fallback

## Context
During the 6/29 Cleo / Emily / Mige / Melo / Lydia scan, several durable workflow lessons surfaced while following the normal `auto-label` process.

## Per-account label libraries: create labels only after switching the target account
LabelMgmt tag libraries are effectively scoped to the selected WeChat account. Creating a brand tag before switching, or after a page refresh that resets selection, can create the tag under the wrong/default account. Symptom:

- After creating `VISHAY/威世`, the global/left label table showed `VISHAY(5)` / `VISHAY/威世(0)` before switching.
- After switching to Lydia, the left label table had no VISHAY row and the customer add-tag dialog filter returned `[]` for `VISHAY`, `vishay`, `VIS`, and `威`.
- Correct fix: reload LabelMgmt → switch to Lydia → verify `className === 'check'` → only then click `新增标签` → create `VISHAY/威世` → refresh tag data → search customer → add label.

### Rule
When a brand label is missing, **create it in the selected target account's LabelMgmt context**:
1. Reload only if page is dirty.
2. Switch target account with `findIndex` and verify `className === 'check'`.
3. Confirm no customer add-tag dialog is open.
4. Click top-level `新增标签`, verify dialog title is `新增标签` and input placeholder is `请输入标签名称`.
5. Create the tag.
6. Click `刷新标签数据`.
7. Search the customer and open a fresh add-tag dialog.
8. Filter/add the new tag and verify in the customer row.

## Avoid creating labels while an add-tag dialog is open
If the current dialog title is `给好友添加标签` or `给<客户>添加标签`, clicking `新增标签` can target the wrong modal or leave Vue state dirty. Close/cancel the customer add-tag dialog or reload before creating a new label. Do not proceed unless the new dialog text starts with `新增标签` and has placeholder `请输入标签名称`.

## New label may require full reload before it appears in add-tag dialog
After `新增标签` succeeds and left label tree shows the new tag, the currently open or cached customer add-tag dialog may still filter to empty. Fix: reload LabelMgmt, switch the target account again, refresh labels, then reopen the customer add-tag dialog.

## VISHAY label naming
For Vishay parts such as `70TPS12`, use/create `VISHAY/威世` when no existing VISHAY/Vishay/威世 variant exists for the selected account.

## Passive-response fallback
For a we-pushed item where the customer gives a target price, `internal-passive-response` is preferred. If it returns `code 510` / `1周内未找到型号 ... 的询价记录`, do not invent a successful passive response. Upload as `internal-active-upload` with a note in the final report that passive fallback was used because no recent询价记录 existed.

Example from 6/29:
- We pushed `ICM-42670-P 20k`; customer `何杰` gave target price `7`.
- `internal-passive-response --model ICM-42670-P ...` returned code 510.
- Fallback uploaded: `ICM-42670-P:20000:TDK`, group `40043`.

## Customer quantity unknown
When customer asks price/availability with no quantity (e.g. `TXB0108PWR`, `DRV8874PWPR`, `70TPS12`), `xx_cli internal-active-upload` still requires a positive integer quantity. Use quantity `1` as a placeholder and clearly note in the final report: “无数量，按1补录”.
