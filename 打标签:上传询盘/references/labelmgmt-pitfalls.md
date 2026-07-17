# LabelMgmt 弹窗坑汇总 (2026-06-11 实战, 2026-06-18 更新)

## 关闭弹窗的优先级（2026-06-18 教训）

| 优先级 | 方法 | 效果 |
|--------|------|------|
| 1 | 点弹窗「取消」按钮 | ✅ Vue 状态完好，微信号不变 |
| 2 | 点弹窗关闭图标（×） | ✅ 同上 |
| 3 | `dialog.remove()` | ⚠️ 破坏 Vue 状态，后续 FriendLabelAddButton 可能失效 |
| 4 | `browser_navigate` 重载 | ❌ 微信号重置为默认！只在 dialog.remove() 已破坏状态时才用 |

🔴 **教训**：弹窗正常打开时，直接 navigate 刷新 = 杀鸡用牛刀，微信号白切。点取消就够了。

## setTimeout 链式打标的静默失败（2026-06-18 新发现）

- **现象**：链式 `setTimeout(filter→click→filter→click→确定)` 返回 "chained" 但标签没打上
- **根因**：链中任一步 filter 返回 0 rows（标签不存在），`.querySelector('.el-checkbox__input')` 为 null，后续 setTimeout 全部不执行
- **症状**：Runtime.evaluate 返回成功，但验证时标签未出现
- **处理**：
  1. 链式操作后 **必须验证**（刷新 → 搜客户 → 读 textContent）
  2. 如果验证失败，检查标签是否存在（可能需要先创建）
  3. 创建标签后重新执行整个流程
- **预防**：打标前先确认所有目标标签都已存在（特别是品牌标签如 BOSCH/WINBOND/ALTERA 等不常见的）

## dispatchEvent+click 返回 "clicked" 但弹窗不出现（2026-06-15 新发现）

- **现象**：`btn.dispatchEvent(MouseEvent)+.click()` 返回 "clicked, tags:..."，但 `document.querySelectorAll('.el-dialog').length === 0`
- **触发条件**：页面状态被前期操作污染（包括之前的 dialog.remove()、多次重复点击、弹窗残留等），**不必有显式的 remove() 也会触发**
- **唯一修复**：`browser_navigate` → LabelMgmt URL 完整重载页面。不要在当前脏页面继续尝试不同的点击方法
- **侦查方法**：点击后 sleep 3s，用 `.el-dialog` 数量判断。0 = 刷新页面
- **预防**：打完一个客户标签后，不要直接 remove dialog → 用「确定」正常关闭；每个客户操作完成后等 6s 刷新再下一个

## dialog.remove() 破坏页面状态（2026-06-15 新发现）

- **现象**：用 `dialog.remove()` 强行关闭弹窗后，后续点 `FriendLabelAddButton` 返回 "clicked" 但 `.el-dialog` 不出现
- **症状确认**：`dispatchEvent(MouseEvent)+.click()` 返回 "clicked"，但 `document.querySelectorAll('.el-dialog').length === 0`
- **根因**：`remove()` 破坏了 Vue 组件内部状态，按钮事件处理器失效
- **唯一修复**：`browser_navigate` → LabelMgmt URL 完整重载页面。不要在当前脏页面继续操作。
- **避免**：尽量用「确定」按钮或点弹窗的关闭图标（×）关闭弹窗，少用 `dialog.remove()` 暴力移除

## 套餐弹窗（标题："给好友添加标签"）

- **现象**：点「添加标签」后弹窗标题不含客户名
- **特征**：dialog 内 table tbody 为 0 rows，filter 任何标签都无结果
- **根因**：页面状态污染（多次重复操作后出现），正常初始化流程不会触发
- **处理**：`dialog.remove()` → 清理 overlay → 等2秒 → 重新点「添加标签」
- **注意**：如果在同一客户上反复尝试失败（特别是一个标签打不上反复试），页面状态会逐渐恶化。此时应刷新页面重来

## 缓存延迟
- 点「确定」后标签实际已写入后端，但 TABLE[3] 刷新后可能不显示
- 有时需等 **10秒以上** 才能看到新标签（DDR/MICROCHIP 实测）
- 验证时刷新 2-3 次仍看不到 → 多等一等，不要立即重打

## FriendLabelAddButton 点击方法（2026-06-11 纠正）

- ❌ **不要用 CDP `Input.dispatchMouseEvent`！** 虽然这招对 WeChatView 聊天列表点击有效，但对 LabelMgmt 的 FriendLabelAddButton 经常触发套餐弹窗或完全不生效。
- ✅ **正确方法：skill 原版 `mousedown+mouseup+click` 三连**
```js
btn.dispatchEvent(new MouseEvent('mousedown', {bubbles:true, cancelable:true, view:window}));
btn.dispatchEvent(new MouseEvent('mouseup', {bubbles:true, cancelable:true, view:window}));
btn.click();
```
- 按钮 class 为 `el-button el-button--primary is-link FriendLabelAddButton`，用 `targetRow.querySelector('.FriendLabelAddButton')` 定位

## 新建标签后弹窗搜索失效
- 新增标签关闭后，原"添加标签"弹窗的 search input reference 指向错误
- 处理：关闭所有弹窗 → 等2秒 → 重新搜索客户 → 重新点添加标签

## 标签不存在 → 必须先创建再打（2026-06-11）

- filter 返回 0 rows + clear filter 全量扫描也找不到 → **标签真的不存在**
- **不要反复 filter 同一个不存在的标签名！** 直接走 Step 9：
  1. 点弹窗的「取消」按钮关闭（⚠️ 不要用 navigate！保持微信号不变）
  2. 点「新增标签」
  3. 输入标签名（setter + input + change event）
  4. 点确定（用 `document.querySelectorAll('.el-dialog .el-button')` 定位）→ 等 5 秒
  5. 刷新标签数据 → 等 3 秒
  6. 重新搜索客户 → 重新点「添加标签」
  7. 在新弹窗中 filter 新标签 → 勾选 → 确定
  8. **验证**：刷新 → 搜客户 → 确认 textContent 含新标签

## Vue filter 异步渲染（2026-06-11 新发现）

- **不能在同一个 JS 调用中连续 filter 多个标签！** Vue 的 filter 是异步的，在一个 Runtime.evaluate 中连续改 filter 值 + 立即 query table[1] rows 时，DOM 还没更新
- 症状：`checkAndClick('标签A')` OK，紧接 `checkAndClick('标签B')` 返回 "not found"
- 正确做法：**每个标签单独 filter → sleep 1s → check+click**
- 一个弹窗可以连续勾选多个标签（不需要反复开关），但每次切换 filter 后必须等 Vue 渲染完成

### async-filter 模式（2026-06-11 验证，2026-06-15 实战）

用 `setTimeout` 嵌套延迟勾选可以在一个 Runtime.evaluate 调用中完成多个标签的 filter+check+确定：

```js
;(function(){
  var d=document.querySelector('.el-dialog');
  var inp=d.querySelector('.el-input__inner');
  var setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
  // 第1个标签
  setter.call(inp,'报价');inp.dispatchEvent(new Event('input',{bubbles:true}));
  setTimeout(function(){
    var tables=d.querySelectorAll('table');
    var rows=tables[1].querySelectorAll('tbody tr');
    for(var i=0;i<rows.length;i++){
      if(rows[i].textContent.indexOf('报价')!==-1){
        rows[i].querySelector('.el-checkbox__input').click();
        break;
      }
    }
    // 第2个标签
    setter.call(inp,'多次询盘');inp.dispatchEvent(new Event('input',{bubbles:true}));
    setTimeout(function(){
      var rows2=tables[1].querySelectorAll('tbody tr');
      for(var j=0;j<rows2.length;j++){
        if(rows2[j].textContent.indexOf('多次询盘')!==-1){
          rows2[j].querySelector('.el-checkbox__input').click();
          break;
        }
      }
      // 点确定
      var ok=Array.from(d.querySelectorAll('button')).find(function(b){return b.textContent.trim()==='确定';});
      if(ok)ok.click();
    },1000);
  },1000);
  return 'SCHEDULED';
})()
```

⚠️ setTimeout 间隔必须 ≥1000ms，500ms 不够 Vue 渲染。勾选完所有标签后再点确定。
⚠️ **此模式会静默失败**：如果标签不存在（rows 为空），后续 setTimeout 链不执行但不报错。执行后必须验证！

## 新建标签的「确定」按钮选择器（2026-06-11 坑）

- ❌ `d.querySelectorAll('button')`（dialog-scoped）→ 点不动或无效
- ✅ `document.querySelectorAll('.el-dialog .el-button')`（document-level）→ **新建标签弹窗的确定按钮在 body 根级**，必须用 document 选择器
```js
// 正确代码
var btns = document.querySelectorAll('.el-dialog .el-button');
var ok = Array.from(btns).find(function(b){ return b.textContent.trim() === '确定'; });
if(ok) ok.click();
```
