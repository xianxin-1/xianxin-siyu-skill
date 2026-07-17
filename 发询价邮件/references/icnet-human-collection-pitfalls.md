# IC交易网人工采集补充：验证码、搜索框、去重发信

本参考记录 2026-06-29 会话中对 IC交易网采集方式的纠正，后续执行 `xianxin-factory-sales-rfq-workflow` 时优先遵守。

## 1. 不要后台跑 IC交易网

用户明确纠正：IC交易网不要用后台任务连续采集。原因是该站对搜索频率敏感，即使设置较长 sleep，后台连续跑也容易触发验证码。

正确方式：

- 前台可控地一次处理一个型号。
- 让用户能看到浏览器页面，随时介入验证码。
- 每个型号完成后再进入下一个型号，不要 `terminal(background=true)` 持续跑完整批。
- 遇到验证码立即停止，推送企业微信提醒，不自动重试。

## 2. 搜索必须像人工，但仍要精准校验

IC交易网搜索框 `#key` 有站点 JS 状态。只用 `Input.insertText` 或键盘 `Meta+A` 可能失效，导致新旧型号拼接，例如：

```text
IMT65R040M2EMWRJHSE-5380MC16G-MW28-03010
```

稳定做法：

```js
const i = document.querySelector('#key')
i.focus()
i.value = MODEL
i.setAttribute('value', MODEL)
if (window.$) $('#key').val(MODEL).trigger('input').trigger('change').trigger('keyup')
i.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: MODEL }))
i.dispatchEvent(new Event('change', { bubbles: true }))
```

然后用鼠标点击 `#btn_topSearch`，不要直接拼搜索 URL 采集。

搜索后必须校验：

- `location.href`
- `document.title`
- 页面正文里的 `型号查询<MODEL>`

三者至少要明确包含目标型号。若不匹配，立即停止，不采集、不写表，并推送企微。

## 3. 供应商识别坑

供应商和型号链接都混在：

```js
document.querySelectorAll('a.result_goCompany')
```

过滤规则：

- 排除 `ICGOO商城`。
- 排除文字等于/包含当前型号的链接。
- 供应商名通常包含中文。
- 去重 `company + href`。

重要坑：中文公司名执行：

```js
txt.toUpperCase().replace(/[^A-Z0-9]/g, '')
```

会变成空字符串。判断 `normModel.includes(normTxt)` 前必须先确认 `normTxt` 非空，否则所有中文公司名都会被过滤掉，造成大量误判为“无供应商结果”。

正确条件示例：

```js
if (normTxt && (
  normTxt === normModel ||
  normTxt.includes(normModel) ||
  normModel.includes(normTxt)
)) continue
```

## 4. 采集方式

每个型号最多采前 3 家真实供应商。

建议流程：

1. 搜索框输入型号，点击查询。
2. 校验页面型号一致。
3. 定位前 3 家真实供应商。
4. 像人工一样点击供应商公司名，进入供应商主页。
5. 在供应商主页导航点击 `联系方式`。
6. 只采集 `Email：` 后面的邮箱。
7. 关闭供应商页面。
8. 回到结果页继续下一家。

不要直接批量打开：

```text
<供应商主页>/userHomePage/contact.php
```

这是最快触发验证码的路径之一。

## 5. 验证码处理

检测到以下文本立即停止：

```text
验证码
安全验证
请完成验证
对不起！您的速度太快了，请慢一点搜索！
请输入验证码
```

停止后推送企业微信机器人，并等待用户手动处理后再继续。

## 6. 发信前必须按供应商/邮箱聚合

IC交易网大量供应商会在多个型号重复出现。采集完不要按“型号→邮箱”直接一封一封发。

发信前清洗规则：

- 先按邮箱去重。
- 同一个邮箱对应多个型号时，合并成一封 RFQ。
- 同一家供应商多个型号时，也应尽量聚合，避免对同一供应商频繁发送多封询价。
- 继续过滤 `quotes@newark.com`。

合并正文示例：

```text
Dear Sales:
Please check and quote:
BSS138-7-F          DIODES   6K
FDMS7620S           ONSEMI   9K
SN74LVC1G08DBVR     TI       9K
```
