# IC交易网人工模拟采集修正记录

## 背景

IC交易网 `ic.net.cn` 用 CDP 直接拼搜索 URL、直接打开供应商 `/userHomePage/contact.php`，即使放慢到 35 秒/供应商、90 秒/型号，仍容易触发验证码。用户明确要求改成“模拟人工点击浏览器”的方式。

## 必须采用的流程

对 IC交易网，后续不要用高速脚本批量采集，也不要直接批量打开联系方式 URL。改用浏览器人工动作链：

1. 点击搜索框 `#key`。
2. 清空原型号。
3. 输入当前型号。
4. 点击查询按钮 `#btn_topSearch` 或按 Enter。
5. 搜索后强校验：页面 URL / title / `型号查询...` 文本必须等于当前型号。
6. 定位前 3 家真实供应商。
7. 点击供应商公司名进入/打开供应商页。
8. 在供应商页导航栏点击 `联系方式`。
9. 读取 `Email：` 后邮箱。
10. 关闭供应商页，等待后继续下一家。

## 关键坑：搜索框旧值残留/型号拼接

本次出现过错误搜索：

```text
IMT65R040M2EMWRJHSE-5380MC16G-MW28-03010
```

原因是 CDP 的 `Meta+A` / Backspace / `Input.insertText` 没有可靠替换 IC交易网搜索框中的旧值，导致多个型号拼接。后续必须：

- 输入前确认搜索框内容已清空或已被当前型号覆盖。
- 搜索后必须校验页面型号是否等于当前型号。
- 校验不一致时立即停止，不写表。

可用的安全校验：

```js
const expected = MODEL.toUpperCase();
const page = (location.href + ' ' + document.title + ' ' + document.body.innerText.slice(0, 500)).toUpperCase();
if (!page.includes(expected)) throw new Error('搜索结果页型号与当前型号不一致，停止写表');
```

## 真实供应商过滤坑

供应商名和型号链接都混在：

```js
document.querySelectorAll('a.result_goCompany')
```

过滤型号链接时，中文公司名经过：

```js
txt.toUpperCase().replace(/[^A-Z0-9]/g, '')
```

会变成空字符串。不能直接判断：

```js
normModel.includes(normTxt)
```

因为 `someString.includes('') === true`，会把所有中文公司名误过滤，造成大量“无供应商结果”。正确写法：

```js
if (normTxt && (
  normTxt === normModel ||
  normTxt.includes(normModel) ||
  normModel.includes(normTxt)
)) continue;
```

## 采集与发信规则

- 每个型号只采前 3 家真实供应商。
- 速度要像人工，触发验证码即停止并推送企微。
- 采集完先清洗重复供应商/邮箱。
- 同一家供应商或同一个邮箱对应多个型号时，把多个型号合并成一封 RFQ 邮件，不要一型号一封反复骚扰。
- 正文无直接价格的报价链接邮件继续忽略。
