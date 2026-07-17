# IC交易网 ic.net.cn 采集补充记录

本记录来自一次把 IC交易网加入闲芯工厂销售组 RFQ 采集源的实测。

## 浏览器和登录态

- 使用用户指定的 Chrome/CDP：`127.0.0.1:9222`
- user-data-dir：`/tmp/chrome-debug-9222`
- 登录后不要保存 cookie/token 明文，只复用该目录。
- 缓存存在性可用 `/tmp/chrome-debug-9222/Default/Cookies` 判断。

## 首页搜索框

首页：`https://www.ic.net.cn/`

搜索框：

```js
document.querySelector('#key')
```

实测元素：

```html
<input id="key" type="text" class="head_searchInput" placeholder="请输入型号或参数">
```

搜索按钮：

```js
document.querySelector('#btn_topSearch')
```

实测元素：

```html
<input id="btn_topSearch" type="button" class="search_bigbtn" value="查型号">
```

搜索结果 URL 规律：

```text
https://www.ic.net.cn/search/<URLENCODED_MODEL>.html
```

例如：

```text
https://www.ic.net.cn/search/BSS138-7-F.html
```

结果页顶部搜索框 class 会变为 `topsch_input`，按钮 class 会变为 `topsearchBtn`，但 id 仍然是：

```js
#key
#btn_topSearch
```

## 供应商列表定位

供应商和型号链接都可能共用：

```js
document.querySelectorAll('a.result_goCompany')
```

必须过滤出真实供应商，不能直接取前 5 个 `a.result_goCompany`。实测错误：脚本曾把型号链接误识别成供应商，如：

- `AS4C256M16D3LC-10BCNTR`
- `EMIF06-MSD02N16`
- `KUSBX-AS2N-B`

推荐过滤规则：

```js
const suppliers = [...document.querySelectorAll('a.result_goCompany')]
  .filter(a => {
    const txt = (a.innerText || a.textContent || '').trim()
    const r = a.getBoundingClientRect()
    if (!(r.width > 0 && r.height > 0)) return false
    if (!txt) return false
    if (txt === 'ICGOO商城') return false
    if (txt.toUpperCase() === MODEL.toUpperCase()) return false
    if (txt.toUpperCase().startsWith(MODEL.toUpperCase())) return false
    if (!/^https:\/\/[^/]+\.ic\.net\.cn\/?$/.test(a.href)) return false
    return true
  })
```

每个型号只取前 5 家真实供应商。

## 点击/联系方式路径

在搜索结果页点击公司名有两种表现：

1. 当前搜索结果页展开供应商详情卡片；或
2. 进入供应商主页。

更稳定的采集路径是从供应商主页 URL 直接拼接联系方式页：

```text
<供应商主页去掉末尾斜杠>/userHomePage/contact.php
```

例如：

```text
https://zhansheng16888.ic.net.cn/userHomePage/contact.php
```

供应商主页导航栏“联系方式”实测元素：

```html
<li id="cocontact" class="nav_li">联系方式</li>
<a class="nav_link" href="https://zhansheng16888.ic.net.cn/userHomePage/contact.php">联系方式</a>
```

定位：

```js
document.querySelector('#cocontact')
// 或
[...document.querySelectorAll('a.nav_link')].find(a => a.innerText.trim() === '联系方式')
```

## 邮箱采集

联系方式页面正文包含：

```text
Email：
2633424407@qq.com
```

只采集 `Email：` 后面的邮箱。不要采电话、手机、传真。

通用邮箱提取：

```js
[...document.body.innerText.matchAll(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/ig)].map(m => m[0])
```

## 页面关闭规则

用户明确要求：采集完每家供应商的 Email 后，关闭该供应商页面，再继续下一个供应商/型号。

使用 CDP 时建议：

1. 主搜索页保持打开。
2. 每家供应商联系方式页用 `/json/new?<contact_url>` 新开标签。
3. 采集邮箱。
4. 调 `/json/close/<targetId>` 关闭该供应商标签。
5. 回到主搜索标签继续。

## 表格列

写回：

- `ic.net.cn邮箱`
- `ic.net.cn供应商`
- `ic.net.cn状态`

状态建议：

- `已采集`
- `前5家无邮箱`
- `无供应商结果`

多个邮箱和供应商用 `; ` 分隔，写入前去重。
