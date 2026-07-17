# 2026-07-02 AutoSale cases: repeated ICM threads, missing brand labels, and quote/stock intent

## Upload decision cases

- **Same pushed model across multiple customers can be uploaded separately**: Cleo pushed `ICM-42670-P 10K 26+ 9.4含税` to multiple customers. If each customer has their own substantive response/stock confirmation/price discussion, create separate `internal-active-upload` records per customer/group. Example: 驰芯世纪 asked whether it was spot stock / delivery timing; 北京福源惠通 asked whether factory stock was confirmable and later said price had no advantage. Both were uploaded separately.
- **Customer says price has no advantage after discussing a specific model**: still count as a valid inquiry/interest thread if the model and quote are explicit; upload, then note in the report that customer declined/price had no advantage.
- **Customer主动求购“2/3包”**: `xx_cli` quantity must be an integer. Use the lower concrete integer (`2`) in `--item`, and preserve original wording in the final report.
- **Prior-day model with same-day follow-up**: if customer sent a specific model the prior day and today we reply/follow up around the same model (e.g. no货/延续处理), treat as an effective same-day continuation and upload if it was not already captured.

## Skip / report cases

- **One-way customer inventory broadcast with no same-day interaction**: skip upload and do not include in 客户推库存记录. Example: 小马 sent a fresh stock list (`MP9447GL-Z`, `PIC16F1823T-E/SLV01`, `SGM61133XKB6G/TR`) but there was no same-day substantive response from us.
- **Model missing from readable text**: if chat has “200PCS / 2800含税 / 有价格吗” but the actual model appears only in unreadable image/reference, do not guess. Report “需人工补型号后再处理”.
- **Cooperation intent without part number**: production-line introduction, phone call, “有需求很大/想了解优势” is not an upload until a concrete model appears.

## LabelMgmt lessons

- **Partial long batch operations can succeed before timeout/busy**: after a long add-label eval times out or returns busy, first inspect dialog state and refresh/verify rows before retrying. Do not assume nothing happened. In this session, some tags (TDK, 一次询盘, MURATA/村田, GigaDevice/兆易创新) had already been applied when the batch got interrupted.
- **Per-account missing brand labels**: Cleo lacked `TDK`, `MURATA/村田`, and `GigaDevice/兆易创新`; Lydia lacked `Amazing/晶焱`. Create missing brand labels only after switching to the target account and verifying `className === 'check'`.
- **After creating labels, reload LabelMgmt**: new labels may not appear in the customer add-label dialog cache until a full LabelMgmt reload, reselect target account, click 全部好友/刷新标签数据, then reopen the customer’s add-label dialog.
- **Existing broad tags may be acceptable**: Lydia already had `SILICON`, which was used for Silicon Labs / SI4432-B1-FM rather than creating a duplicate if the account’s label library uses that shorter form.
