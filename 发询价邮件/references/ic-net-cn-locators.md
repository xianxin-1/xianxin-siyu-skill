# IC交易网 ic.net.cn 元素定位记录

用于闲芯工厂销售组 RFQ 工作流新增采集源 `https://www.ic.net.cn/`。

## 登录态

- 使用用户指定的 9222 Chrome：`--remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`
- 用户已登录后，首页正文会出现类似：`您好，xlxsj6退出`
- 缓存目录：`/tmp/chrome-debug-9222`
- Cookie 缓存文件：`/tmp/chrome-debug-9222/Default/Cookies`
- 不要保存 cookie/token/密码明文。

## 首页搜索框

页面：

```text
https://www.ic.net.cn/
```

标题：

```text
IC交易网
```

搜索框元素：

```html
<input id="key"
       type="text"
       class="head_searchInput"
       placeholder="请输入型号或参数">
```

精确选择器：

```js
document.querySelector('#key')
```

搜索按钮元素：

```html
<input id="btn_topSearch"
       type="button"
       class="search_bigbtn"
       value="查型号">
```

精确选择器：

```js
document.querySelector('#btn_topSearch')
```

定位到的页面坐标示例：

```text
搜索框 #key：x=778, y=300, w=365, h=30
搜索按钮 #btn_topSearch：x=1340, y=292, w=136, h=45
```

## 搜索测试方式

拿工厂销售组任一型号测试，例如：

```text
BSS138-7-F
```

CDP/页面执行逻辑：

```js
const input = document.querySelector('#key');
input.focus();
input.value = 'BSS138-7-F';
input.dispatchEvent(new Event('input', {bubbles: true}));
input.dispatchEvent(new Event('change', {bubbles: true}));
document.querySelector('#btn_topSearch').click();
```

## 后续采集规则

- 一个型号一个型号测试搜索与采集，不高速批量撞站。
- 用 9222 CDP 精准定位搜索框、结果列表、供应商联系方式。
- 只采集邮箱，不写电话/传真。
- 建议写回列：`ic.net.cn邮箱`、`ic.net.cn供应商`、`ic.net.cn状态`。
- RFQ 发信时合并 netCOMPONENTS + ic.net.cn 邮箱并去重，继续过滤 `quotes@newark.com`。
