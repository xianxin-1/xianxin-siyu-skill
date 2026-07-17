# 2026-07-16 第三轮复查：新版接口扫描、补传、打标案例

## 适用场景
AutoSale 新版聚合聊天 `/home/personal-workbench/chat` 多轮复查时，优先用接口扫描目标微信号、拉取当天完整聊天记录、过滤群聊/我方触达/供货信息，只处理新增有效客户询盘。

## 关键接口补充

### 账号列表 / wxId 获取
```http
GET https://api.3amao.com/scrm/wechat/wx/getWxInfoList?keyword=&isUnreadNum=true
```
认证头同聚合聊天：`Token` + `cid`。返回字段：
- `wxId`：我方微信号 ID
- `nickName`：微信显示昵称
- `wxExt.wxName`：业务账号名（May/Rinny/Jane/Chloe 等）
- `state`：1 在线，0 离线

以后扫描前可先用该接口按 `wxExt.wxName || nickName` 匹配目标账号，避免依赖 DOM 左侧索引。

### 会话与聊天记录
- 会话列表：`GET /channel-api/wxMsgConv/getWxMsgConvPage?start=1&limit=200&wxId=<wxId>&keyword=&isShowUnread=false`
- 聊天记录：`POST /channel-api/chatRecord/getChatRecordList`，body `{wxId, friendId, month:"YYYYMM", number:80/160, offset:""}`

会话列表只用于拿 `friendId` 和筛 `updateAt`，最终判断必须基于聊天记录中当天消息。

## 本轮有效上传案例

### Chloe｜苏州@陈总
聊天内容：客户问 `LCMXO3LF-4300C-6BG324I Lattice，这个你们有货嘛？`，数量 `1K`，我方后续报价 `200含税单价，1000个，交期3-5天`。

处理：
```bash
xx_cli price internal-active-upload \
  --company "苏州" \
  --name "陈总" \
  --filiale 2 \
  --item "LCMXO3LF-4300C-6BG324I:1000:Lattice" \
  --format json
```
返回成功：`askPriceQueryGroupId=40621`。

打标：Chloe 标签库没有通用“一次询盘”或 LATTICE 标签，但有：
- `询盘` id=58
- 原标签 `162,133`

先创建品牌标签：
```http
POST /scrm/wechat/wxLabel/<wxId>/createLabel
{"wxId":"<wxId>","labelName":"LATTICE/莱迪思"}
```
等待约 8 秒刷新标签库，得到 `LATTICE/莱迪思` id=165。然后覆盖式合并提交：
```http
POST /scrm/wechat/wxLabel/<wxId>/setContactLabel
{"toWxId":"tidar_chen","labelIds":[162,133,58,165]}
```
验证：`getWxFriendPage` 返回 `labelList=162,133,165,58`。

## 本轮跳过/不上传案例

- Lydia｜成都-讯维信息@唐经理：客户发图片并说“这颗料有吗？”，文本无具体型号；图片未 OCR/不可读时不要猜型号，不上传，报告“需人工补型号”。
- Melo：大量我方触达后客户仅泛聊（如“你现在负责哪块？”、“没有什么压力”），无具体型号，不上传。
- Allen：客户问“你这边主要出哪些料号”，属于泛询问/业务介绍，无具体型号，不上传。
- Julia：全为我方触达，客户无实质回复，不上传。
- Jane：
  - 广东-双翼科技@谢红胡Anney：当日只有旧库存价格沟通，无当天明确型号，不上传。
  - 郑州-宇通@张总：旧 ISSI 线程延续，未出现本轮新增型号需求时不重复上传。
  - 清欢 / Michael 魏先生：新好友验证/寒暄，无型号。
- Chloe：
  - 深圳-航嘉@叶柏森、海康微影-丁楚：我方向对方询价/供货侧沟通，不是客户求购。
  - 闲芯@李亚丽：内部/供货信息，不作为客户询盘。

## 注意事项

1. `getChatRecordList` 中消息方向字段可能随消息类型变化，判断发起方时优先结合聊天语义，不要只靠单一字段机械判断。
2. 多轮复查报告要分清：今日命中数、候选、已上传、需人工补型号、跳过原因。
3. 标签接口是覆盖保存；必须先读取客户旧 `labelList`，合并新标签再提交。
4. 对图片/名片/文件等非文本消息，除非已经有可读型号文本或 OCR 明确型号，否则不猜、不上传。
