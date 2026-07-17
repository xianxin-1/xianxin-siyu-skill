---
name: "精准群发"
version: "1.0.0"
description: "精准群发"
---
# AutoSale 精准群发完整流程

## 第一步：新建任务

1. 点击左侧「主动营销」→「精准群发」
2. 点击右上角「添加任务」
3. **写入任务名称**（Element UI v-model 必须用原型 setter）：
```javascript
var input = document.querySelector('.el-dialog input');
var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
setter.call(input, 'Mige-2');
input.dispatchEvent(new Event('input', {bubbles: true}));
```
4. **点击确定**：
```javascript
var btns = document.querySelector('.el-dialog').querySelectorAll('button');
btns[2].click(); // btns[0]=关闭X，btns[1]=取消，btns[2]=确定
```

---

## 第二步：添加素材

1. 点击任务的「添加素材」
2. **提前注入 toast 监听**：
```javascript
window._toastCaptured = null;
var obs = new MutationObserver(function() {
  var toast = document.querySelector('.el-message');
  if(toast && !window._toastCaptured) {
    window._toastCaptured = toast.textContent.trim();
  }
});
obs.observe(document.body, {childList: true, subtree: true});
```
3. 开启「插入称呼」switch
4. 点击 textarea，browser_type 写入内容
5. **定时设值**（JS setter + 三个事件）：
```javascript
var label = Array.from(document.querySelectorAll('label')).find(function(l){ return l.textContent.trim() === '开始时间'; });
var fi = label.parentElement;
var input = fi.querySelector('.el-form-item__content .el-date-editor input.el-input__inner');
var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
setter.call(input, 'YYYY-MM-DD HH:MM:SS');
input.dispatchEvent(new Event('input', {bubbles: true}));
input.dispatchEvent(new Event('change', {bubbles: true}));
input.dispatchEvent(new Event('blur', {bubbles: true}));
```
6. 「添加并预览」内容显示0，插入称呼关闭——点击「添加并预览」后重置是正常现象，继续下一步
7. **「保存营销内容」**，验证 `window._toastCaptured === "保存成功"`
8. **返回列表**：`document.querySelectorAll('button').forEach(function(b){ if(b.textContent.trim()==='返回') b.click(); });`

---

## 第三步：选择好友

### 3.1 进入弹窗后第一时间注入两个轮询

**账号切换轮询**：
```javascript
clearInterval(43);
var boxes = document.querySelectorAll('[class*="PaginationBox"]');
window.__pboxNum = parseInt(boxes[1].textContent.match(/\u5171(\d+)\u6761/)[1]);
window.__pboxChanged = false;
window.__timerId = setInterval(function() {
  var cur = parseInt(boxes[1].textContent.match(/\u5171(\d+)\u6761/)[1]);
  if(cur !== window.__pboxNum) {
    window.__pboxPrev = window.__pboxNum;
    window.__pboxNum = cur;
    window.__pboxChanged = true;
  }
}, 800);
```

**已选数字轮询**：
```javascript
clearInterval(44);
var footBox = document.querySelector('.footBox');
window.__selNum = 0;
window.__selChanged = false;
window.__timerId2 = setInterval(function() {
  var child = footBox ? footBox.children[0] : null;
  var m = child ? child.textContent.match(/\u5df2\u9009\uff1a(\d+)/) : null;
  var cur = m ? parseInt(m[1]) : null;
  if(cur !== null && cur !== window.__selNum) {
    window.__selPrev = window.__selNum;
    window.__selNum = cur;
    window.__selChanged = true;
  }
}, 500);
```

### 3.2 切换微信号（严禁用 ref 点）

```javascript
var metas = document.querySelectorAll('.WeChatListMeta');
for (var i = 0; i < metas.length; i++) {
  if (metas[i].textContent.indexOf('Emily') !== -1) {
    var item = metas[i].closest('.WeChatListItem');
    if (item) { item.click(); return 'clicked Emily'; }
  }
}
```
等待 2 秒，验证 `window.__pboxChanged === true`

### 3.3 勾选标签（精确匹配）

```javascript
var items = document.querySelectorAll('[role="treeitem"]');
for (var i = 0; i < items.length; i++) {
  if (items[i].textContent.trim() === '沉默客户2') {
    var checkbox = items[i].querySelector('.el-checkbox__input');
    if (checkbox) { checkbox.click(); return 'done'; }
  }
}
```
等待 `window.__selChanged === true`，验证 `window.__selNum` 非 0

### 3.4 保存好友选择

1. **提前注入 toast 监听**：
```javascript
window._toastCaptured = null;
var obs = new MutationObserver(function() {
  var toast = document.querySelector('.el-message');
  if(toast && !window._toastCaptured) {
    window._toastCaptured = toast.textContent.trim();
  }
});
obs.observe(document.body, {childList: true, subtree: true});
```
2. 点击「保存」按钮
3. 验证 `window._toastCaptured === "保存成功"`
4. **点击左上角「返回」按钮**：
```javascript
document.querySelectorAll('button').forEach(function(b) {
  if (b.textContent.trim() === '返回') b.click();
});
```

---

## 第四步：开启任务

1. 在任务列表找到对应任务
2. 点击「开启」按钮
3. 验证状态从"待执行"变为"执行中"

---

**核心要点**：账号切换必须用 JS 遍历 `WeChatListMeta`，严禁用 ref 点；已选数字必须用 `footBox.children[0]` 匹配；MutationObserver 严禁监听弹窗内部 DOM，只能监听 toast；标签勾选成功唯一判断标准是"已选 XXX条"数字变非 0。
