# 2026-07-08 second-pass AutoSale cases: Jane ADI, quantity ranges, supplier/offer filtering

## Context
Second-round review of Cleo / Emily / Mige / Melo / Lydia / Allen / Julia / Jane / Chloe after the first-round upload window. Cutoff was the first-round completion/upload time (about 13:42). The pass scanned all accounts but only entered new/unhandled candidates after the cutoff.

## Durable lessons

### 1) Multi-round cutoff rule
For same-day second/third passes, use the previous pass completion/upload time as the cutoff and explicitly report that the pass only reviewed new/unhandled chats after that time. Still scan every requested account, but do not re-open already processed first-round customers unless they have a newer timestamp.

### 2) Jane can now be tagged when user permits it
Earlier task-specific overrides may say “Jane only upload, no label”; if the user later says Jane can be tagged, follow the latest task instruction. For Jane label creation, cache can be slow:
- create label in Jane account context only;
- click 确定;
- wait at least 8–10s;
- click 刷新标签数据 and wait ~5–6s;
- if still missing, reload LabelMgmt, re-select Jane, refresh again before deciding creation failed.

### 3) Jane / 郑州宇通@张总 case
Chat: customer asked for `AD DZ14-00023 隔离电源_ADUM5000WARWZ_RW16_SH` and then said `50-100个`.
Handling:
- Upload model text as `ADUM5000WARWZ`.
- Brand: `ADI`.
- Quantity field must be an integer; for a range `50-100个`, upload `100` and report “原始需求：50-100个，按100补录”.
- Verified group: Group-40369 in that session (do not rely on this ID later; use current CLI output).
- Jane label library initially had `询盘` but no ADI. Created `ADI/亚德诺`, waited for cache, then verified row: `郑州-宇通@张总 ADI/亚德诺 询盘`.

### 4) Supplier/offer vs demand filtering from this pass
Do not upload or tag as inquiry when the message is supplier-side stock/offer or recovery/collection:
- Cleo / 丘景周: “卖点库存散货”, “料不缺”, then empty/emoji → no concrete demand.
- Emily / 科威芯创 -郭总Xilinx@詹总: repeated “优势Offer …” lists → supplier offer, not customer demand. If no same-day back-and-forth, do not even record as customer push-stock.
- Emily / ic电子: many different speakers and recovery/offer content → group/channel, skip.
- Mige / 聚芯能: “有库存呆滞料处理的发来 / 收购各类电子元器件” → recovery/collector, skip.

### 5) CLI permission probe interpretation
A list probe can show other employees’ rows with `haveMe=false`; that does not mean current upload permission is invalid. After upload, verify the newly created row has `employeeName` matching the current CLI user and `haveMe=true`.
