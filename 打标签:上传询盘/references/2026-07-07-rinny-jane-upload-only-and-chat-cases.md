# 2026-07-07 AutoSale cases: Rinny CLI, Jane upload-only, and chat filtering

Session learnings to reuse in future AutoSale 打标签+询盘上传 tasks.

## Per-account override: Jane upload-only
- If the user specifies an account-level override such as “Jane 只上传不打标签”, treat it as higher priority than the standard label workflow.
- Still scan/analyze Jane chats and upload valid inquiries normally.
- Do **not** enter LabelMgmt for Jane or attempt brand/inquiry labels for that account in that run.
- In the final report/webhook, explicitly state that Jane was upload-only by user request.

## CLI account / permission
- Current CLI account can be read safely from `/Users/xianxin/Library/Application Support/xianxin-erp/auth.json` by outputting only `employeeName` and `exceedTime`; never output `jwt`.
- Rinny (`opEmployeeId=64`) had market-flow upload permission in this run. Successful uploads showed `haveMe=true` in `internal-active-list`:
  - Group-40304: Mige / S霖野科技~张琪@张总 / `STM32F730V8T6`
  - Group-40305: Jane / 海德～芯链芯 / `PDTB114EUX`
- A list probe whose first row has `haveMe=false` does not alone prove no permission; it may simply be someone else’s recent upload. Actual upload or the uploaded group verification is decisive.

## Login state pitfall
- AutoSale may land on `/login` during a task. Detect this before scanning: `location.href` and whether `.WeChatListItems > div` count is 0.
- If on login page and fields are empty, perform the normal AutoSale login flow first, then re-open `/home/WeChatView` and verify the account list (20 items) before scanning.
- Do not start scanning from a login page; it will report every account as not found.

## Chat interpretation cases
- **Mige / 霖野**: customer asked on 7/6 for `STM32F730V8T6`, 5 packs, 2-week need; on 7/7 we replied no stock and customer acknowledged. This is a valid cross-day continuation inquiry and should be uploaded even though the model first appeared the prior day.
- **Jane / 海德**: customer asked on 7/6 for `PDTB114EUX` NEXPERIA/安世 30K and on 7/7 asked “有价格没”; upload as a valid continuation. If Jane is upload-only, do not label.
- **Mige / 厚兴**: asking the difference between `FEMDRW016G-88A43 000` and `Z08` after a prior inquiry is technical clarification. Do not duplicate upload unless a new quantity/need/action appears.
- **Cleo / kelly**: if we push a part (`K4ZAF325BM-HC14`) and customer says “现在没有呀”, it is not a buy signal; do not upload.
- **Emily / 科威芯创 / 米德高斯**: “Offer …” / large现货清单 from channels or suppliers is supply/offer information, not customer demand; skip upload and label.
- **Mige / 婷轩**: “这几天出一些公司现货” without specific model list is customer push-stock; record as push-stock only if substantive, but do not upload.

## Reporting
- For accounts with no valid upload, still summarize key checked chats and reasons: no model, group/advertisement, supplier offer, push-stock, or solved/no new demand.
- Mention uploaded groups and label verification separately.
