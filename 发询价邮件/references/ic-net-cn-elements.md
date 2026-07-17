# IC交易网 ic.net.cn 元素定位与测试记录

本参考记录已登录状态下（9222 Chrome，`/tmp/chrome-debug-9222`）对 `https://www.ic.net.cn/` 的搜索与供应商列表定位。

## 登录状态确认

首页正文会显示类似：

```text
您好，xlxsj6退出
```

不要保存 cookie/token 明文；只复用 Chrome user-data-dir。

## 首页搜索框

首页地址：

```text
https://www.ic.net.cn/
```

搜索框：

```html
<input id="key" type="text" class="head_searchInput" placeholder="请输入型号或参数">
```

选择器：

```js
document.querySelector('#key')
```

搜索按钮：

```html
<input id="btn_topSearch" type="button" class="search_bigbtn" value="查型号">
```

选择器：

```js
document.querySelector('#btn_topSearch')
```

测试型号 `BSS138-7-F`：

```js
const input = document.querySelector('#key')
const btn = document.querySelector('#btn_topSearch')
input.focus()
input.value = 'BSS138-7-F'
input.dispatchEvent(new Event('input', {bubbles: true}))
input.dispatchEvent(new Event('change', {bubbles: true}))
btn.click()
```

实际跳转规律：

```text
https://www.ic.net.cn/search/<型号>.html
```

例：

```text
https://www.ic.net.cn/search/BSS138-7-F.html
```

## 搜索结果页顶部搜索框

结果页搜索框仍然是：

```html
<input id="key" type="text" class="topsch_input" value="BSS138-7-F">
```

结果页按钮：

```html
<input id="btn_topSearch" type="button" class="topsearchBtn" value="查询">
```

继续使用：

```js
document.querySelector('#key')
document.querySelector('#btn_topSearch')
```

## 供应商列表公司名定位

公司名和型号链接都可能使用 `a.result_goCompany`，所以必须过滤掉型号链接。

统一候选选择器：

```js
document.querySelectorAll('a.result_goCompany')
```

过滤真实公司名：

```js
const companies = [...document.querySelectorAll('a.result_goCompany')]
  .filter(a => a.offsetWidth > 0 && a.offsetHeight > 0)
  .filter(a => a.innerText.trim())
  .filter(a => !/^BSS138/i.test(a.innerText.trim()))
```

更泛化时，把型号变量带入：

```js
const model = 'BSS138-7-F'
const companies = [...document.querySelectorAll('a.result_goCompany')]
  .filter(a => a.offsetWidth > 0 && a.offsetHeight > 0)
  .filter(a => a.innerText.trim())
  .filter(a => !a.innerText.trim().toUpperCase().startsWith(model.split('-')[0].toUpperCase()))
```

示例结果（`BSS138-7-F`）：

```text
深圳市展盛微电子有限公司 -> https://zhansheng16888.ic.net.cn/
深圳市尚想信息技术有限公司 -> https://sunshine1.ic.net.cn/
深圳英晓智能科技有限公司 -> https://cxc88.ic.net.cn/
深圳市安玛科技有限公司 -> https://anma.ic.net.cn/
深圳市英特翎科技有限公司 -> https://ytl888.ic.net.cn/
```

建议先点击真实供货商而非 `ICGOO商城`。例如：

```js
const target = [...document.querySelectorAll('a.result_goCompany')]
  .find(a => a.innerText.trim() === '深圳市展盛微电子有限公司')
target.click()
```

或者用人工模拟点击坐标：

```js
const r = target.getBoundingClientRect()
// 点击中心点：x = r.x + r.width / 2, y = r.y + r.height / 2
```

## 已确认测试

- 测试型号：`BSS138-7-F`
- 搜索成功页面：`https://www.ic.net.cn/search/BSS138-7-F.html`
- 页面标题：`BSS138-7-F IC交易网 - 型号查询`
- 搜索结果包含大量供货商行，行内可读到型号、品牌、批号、数量、封装、地区、更新时间等。

## 下一步待完善

进入公司页后继续定位联系方式/邮箱。保持原则：

- 先用代码+元素定位，再点击。
- 只采邮箱，不采电话/传真。
- 不保存登录凭据或 cookie 明文。
