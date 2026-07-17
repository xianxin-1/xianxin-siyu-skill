# IC交易网（ic.net.cn）CDP 采集补充说明

本参考记录本次会话跑通的 IC交易网第二采集源细节，供 `xianxin-factory-sales-rfq-workflow` 复用。

## 登录态与入口

- 使用用户登录过的 9222 Chrome：`--remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`
- 不保存 cookie/token 明文；只复用上述 user-data-dir。
- 首页：`https://www.ic.net.cn/`

## 搜索元素

首页搜索框：

```js
document.querySelector('#key')
```

首页搜索按钮：

```js
document.querySelector('#btn_topSearch')
```

结果页 URL 规律：

```text
https://www.ic.net.cn/search/<型号>.html
```

结果页顶部搜索框仍是 `#key`，按钮仍是 `#btn_topSearch`。

## 供应商列表定位

供应商和型号链接都会混在：

```js
document.querySelectorAll('a.result_goCompany')
```

必须过滤：

- `ICGOO商城`
- 文字等于/包含当前型号的链接
- 无中文、明显是纯料号的链接
- 重复 `company + href`

保留前 3 家真实供应商。

## 供应商联系方式页

公司链接形如：

```text
https://zhansheng16888.ic.net.cn/
```

联系方式页通常可直接打开：

```text
https://zhansheng16888.ic.net.cn/userHomePage/contact.php
```

也可从供应商主页导航栏点击：

```js
[...document.querySelectorAll('a.nav_link')]
  .find(a => a.innerText.trim() === '联系方式')
```

或导航 li：

```js
document.querySelector('#cocontact')
```

只采集正文 `Email：` 后面的邮箱，不采电话/手机/传真。

## 慢速与验证码

IC交易网采集过快会触发验证码。当前经验值：

- 每家供应商之间至少等待 35 秒。
- 每个型号之间至少等待 90 秒。
- 每个型号最多采 3 家真实供应商。
- 每采完一家供应商联系方式页就关闭该页。
- 一旦页面文本/标题出现 `验证码`、`安全验证`、`请完成验证`，立即停止采集，并推送企业微信提醒用户处理。

企微提醒内容建议：

```text
IC交易网采集触发验证码，已暂停。当前型号：<型号>，供应商：<供应商>。请打开 9222 Chrome 手动处理验证码后再继续。
```

## 写表列

写回两个表：

```text
factory_sales_today_aggregated.csv
factory_sales_today_raw.csv
```

新增列：

```text
ic.net.cn邮箱
ic.net.cn供应商
ic.net.cn状态
```

状态建议：

- `已采集`
- `无供应商结果`
- `前3家无邮箱`

## 本次实测注意

- 搜索结果页点击公司名有时只在当前行展开详情；进入完整供应商页后导航栏有 `联系方式`。
- 示例：`BSS138-7-F` → `深圳市展盛微电子有限公司` → `https://zhansheng16888.ic.net.cn/userHomePage/contact.php` → 邮箱 `2633424407@qq.com`。
- 不要事后清洗旧结果，除非用户明确要求；本次曾先按 5 家采集，后用户改为 3 家，保留旧结果。