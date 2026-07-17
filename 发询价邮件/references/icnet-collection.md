# IC交易网（ic.net.cn）邮箱采集细节

## 登录与缓存

- 网站：`https://www.ic.net.cn/`
- 使用用户登录后的 9222 Chrome：`--remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`
- 不保存 cookie/token 明文，只复用 user-data-dir。
- 登录后首页可见类似：`您好，xlxsj6退出`。

## 搜索框定位

首页搜索框：

```js
document.querySelector('#key')
```

首页按钮：

```js
document.querySelector('#btn_topSearch')
```

搜索结果 URL 规律：

```text
https://www.ic.net.cn/search/<URLENCODED_MODEL>.html
```

搜索结果页顶部搜索框仍是：

```html
<input id="key" class="topsch_input" value="型号">
```

搜索结果页顶部查询按钮：

```html
<input id="btn_topSearch" class="topsearchBtn" value="查询">
```

## 供应商列表定位

公司名和型号链接都会使用：

```js
document.querySelectorAll('a.result_goCompany')
```

必须过滤掉型号链接：

```js
const model = 'BSS138-7-F'
const normModel = model.toUpperCase().replace(/[^A-Z0-9]/g, '')
const companies = [...document.querySelectorAll('a.result_goCompany')].filter(a => {
  const r = a.getBoundingClientRect()
  const txt = (a.innerText || a.textContent || '').trim()
  if (!(r.width > 0 && r.height > 0) || !txt) return false
  if (txt === 'ICGOO商城') return false
  const normTxt = txt.toUpperCase().replace(/[^A-Z0-9]/g, '')
  if (normTxt === normModel || normTxt.includes(normModel) || normModel.includes(normTxt)) return false
  if (!/[\u4e00-\u9fa5]/.test(txt)) return false
  return /\.ic\.net\.cn\/?$/.test(a.href)
})
```

## 点击与联系方式页

点击供应商公司名后可能直接进入供应商主页，也可能先在搜索结果页展开公司详情。稳定方式是直接打开供应商联系方式页：

```text
<供应商主页 URL 去掉尾部 />/userHomePage/contact.php
```

示例：

```text
https://zhansheng16888.ic.net.cn/userHomePage/contact.php
```

导航栏“联系方式”定位：

```js
document.querySelector('#cocontact')
```

或：

```js
[...document.querySelectorAll('a.nav_link')]
  .find(a => a.innerText.trim() === '联系方式')
```

联系方式页面正文格式示例：

```text
联系方式
深圳市展盛微电子有限公司
联系人：
0755-23944991  陈先生
手机：
13510066803
传真：
0755-23944991
地址：...
Email：
2633424407@qq.com
```

邮箱用正文正则提取即可：

```js
[...document.body.innerText.matchAll(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/ig)].map(m => m[0])
```

## 速度与验证码

IC交易网对连续访问很敏感。用户明确纠正：速度太快会出现验证码。

推荐慢速节奏：

- 每个型号只采集前 **3** 家真实供应商。
- 每打开一个供应商联系方式页后采集邮箱，采完立即关闭该供应商页面。
- 供应商之间至少等待 **35 秒**。
- 型号之间至少等待 **90 秒**。
- 发现 `验证码` / `安全验证` / `请完成验证` 立即停止，等用户手动处理后再继续。

## 写表列

写入：

```text
ic.net.cn邮箱
ic.net.cn供应商
ic.net.cn状态
```

状态建议：

```text
已采集
前3家无邮箱
无供应商结果
验证码暂停
```

采集后后续 RFQ 发信可把 `netCOMPONENTS邮箱` 与 `ic.net.cn邮箱` 合并去重，并继续过滤 `quotes@newark.com`。
