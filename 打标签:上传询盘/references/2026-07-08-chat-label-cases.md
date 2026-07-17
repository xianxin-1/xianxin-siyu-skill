# 2026-07-08 AutoSale chat + label cases

Session scope: Cleo / Emily / Mige / Melo / Lydia / Allen / Julia / Jane / Chloe daily scan for AutoSale tagging + inquiry upload.

## Durable lessons

### 1) Customer asks for a substitute for a specific model = uploadable active inquiry
If a customer names a concrete part and asks for a domestic substitute / replacement / equivalent, treat it as a customer inquiry even if they are not asking “报价多少” directly.

Example:
- Cleo / 福澈电子廖小姐: customer discussed Infineon and named `BSC040N10NS5SC`, then asked whether there is a domestic replacement. Upload as active inquiry; no quantity given -> use quantity `1` and report “无数量，按1补录”. Brand tag: existing `英飞凌` / INFINEON equivalent.

### 2) Customer target price around a specific model = uploadable inquiry
When a concrete model is present and the customer gives an accepted/target price, upload even if quantity is missing.

Example:
- Cleo / 明轩微曾生: `BQ20Z45DBTR-R1`, customer said “客户接受15含税”. Upload active inquiry with quantity `1` if no quantity is visible. Brand: TI.

### 3) “This one, do you have it?” with model = uploadable inquiry
A customer replying with a model followed by “有吗” is an active inquiry even without quantity.

Example:
- Cleo / 国芯佳品颜先生: `STM32H723VGH6 这个 / 有吗`. Upload active inquiry with quantity `1`. Brand: ST.

### 4) “Send me advantageous stock / big quantity deals” is not an inquiry by itself
A customer saying they want future advantage models or large-quantity inventory pushes (e.g. “价格优势量大的直接推送给我”) is a sales lead / inventory push opportunity, not an uploadable inquiry unless a concrete model is requested. Record in analysis if relevant; do not upload or apply inquiry brand tags for that line alone.

### 5) Group-like channels may look like private chats
Some entries such as “米德高斯 - ADI现货/分货/排单” may pass simple name filters but the opened chat contains many different speakers and mixed 求购 / offer / 回收 posts. Enter and inspect; if 3+ speakers / channel-like content appears, treat as group/channel and skip upload/tagging.

### 6) Label verification can reveal cache-updated labels
After navigating/reloading LabelMgmt and pressing “刷新标签数据”, customer rows may already include labels that seemed missing earlier. Before adding labels, always read the full row text again. In this session:
- 福澈 row already showed `英飞凌` after refresh, so no extra add was needed.
- 国芯佳品颜先生 row already showed `ST`; do not rely on stale pre-refresh text.

### 7) TLS timeout during upload: retry the same single upload, then verify list
If `internal-active-upload` returns TLS handshake timeout, retry that individual customer/model once or twice, then verify via `internal-active-list --group 2 --start <date> --end <date>`. Do not re-run already successful uploads.
