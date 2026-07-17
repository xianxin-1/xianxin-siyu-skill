# 批量打标签链式 setTimeout 模式

## 原理

Vue filter 异步渲染：setter → dispatchEvent('input') 后 DOM 需要 ~1秒 重新渲染。
在同一 Runtime.evaluate 中连续 filter→check→filter→check，第二次看到的是旧 DOM。

必须用 `setTimeout(fn, 1000)` 嵌套延迟，每个标签之间留 1 秒渲染间隔。

## 单标签（最简）

```js
(function(){
  var dialogs = document.querySelectorAll('.el-dialog');
  var dialog = dialogs[dialogs.length - 1];
  var inp = dialog.querySelector('.el-input__inner');
  var s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  s.call(inp, '标签名');
  inp.dispatchEvent(new Event('input', {bubbles:true}));
  setTimeout(function(){
    var d = document.querySelectorAll('.el-dialog');
    var dg = d[d.length-1];
    var rows = dg.querySelectorAll('table')[1].querySelectorAll('tbody tr');
    for(var i=0; i<rows.length; i++){
      if(rows[i].textContent.indexOf('标签名') !== -1){
        rows[i].querySelector('.el-checkbox__input').click();
        var btns = dg.querySelectorAll('button');
        for(var j=0; j<btns.length; j++){
          if(btns[j].textContent.trim() === '确定') btns[j].click();
        }
        break;
      }
    }
  }, 1000);
  return 'done';
})()
```

## 三标签链式（验证可靠，2026-06-17 实测）

```js
(function(){
  var dialogs = document.querySelectorAll('.el-dialog');
  var dialog = dialogs[dialogs.length-1];
  var inp = dialog.querySelector('.el-input__inner');
  var s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
  // 第1个标签
  s.call(inp, 'TAG1'); inp.dispatchEvent(new Event('input',{bubbles:true}));
  setTimeout(function(){
    var d=document.querySelectorAll('.el-dialog'); var dg=d[d.length-1];
    var tbl=dg.querySelectorAll('table'); if(!tbl[1])return;
    var rows=tbl[1].querySelectorAll('tbody tr');
    for(var i=0;i<rows.length;i++){
      if(rows[i].textContent.indexOf('TAG1')!==-1){
        rows[i].querySelector('.el-checkbox__input').click();
        // 第2个标签
        setTimeout(function(){
          var d2=document.querySelectorAll('.el-dialog'); var dg2=d2[d2.length-1];
          var inp2=dg2.querySelector('.el-input__inner');
          var s2=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
          s2.call(inp2,'TAG2'); inp2.dispatchEvent(new Event('input',{bubbles:true}));
          setTimeout(function(){
            var d3=document.querySelectorAll('.el-dialog'); var dg3=d3[d3.length-1];
            var tbl3=dg3.querySelectorAll('table'); if(!tbl3[1])return;
            var rows3=tbl3[1].querySelectorAll('tbody tr');
            for(var j=0;j<rows3.length;j++){
              if(rows3[j].textContent.indexOf('TAG2')!==-1){
                rows3[j].querySelector('.el-checkbox__input').click();
                // 第3个标签
                setTimeout(function(){
                  var d4=document.querySelectorAll('.el-dialog'); var dg4=d4[d4.length-1];
                  var inp4=dg4.querySelector('.el-input__inner');
                  var s4=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
                  s4.call(inp4,'TAG3'); inp4.dispatchEvent(new Event('input',{bubbles:true}));
                  setTimeout(function(){
                    var d5=document.querySelectorAll('.el-dialog'); var dg5=d5[d5.length-1];
                    var tbl5=dg5.querySelectorAll('table'); if(!tbl5[1])return;
                    var rows5=tbl5[1].querySelectorAll('tbody tr');
                    for(var k=0;k<rows5.length;k++){
                      if(rows5[k].textContent.indexOf('TAG3')!==-1){
                        rows5[k].querySelector('.el-checkbox__input').click();
                        // 点确定
                        var btns=dg5.querySelectorAll('button');
                        for(var b=0;b<btns.length;b++){
                          if(btns[b].textContent.trim()==='确定'){btns[b].click();break;}
                        }
                        break;
                      }
                    }
                  },1000);
                },1000);
                break;
              }
            }
          },1000);
        },1000);
        break;
      }
    }
  },1000);
  return 'TAG1+TAG2+TAG3 chained';
})()
```

## 工作流优化（2026-06-17 验证）

**先创建不存在的标签，再统一打标：**
1. 页面刷新后，逐个点「新增标签」创建所有缺失标签（BOSCH/WINBOND/XILINX 等）
2. 每个创建完等 5 秒
3. 创建完毕后 `browser_navigate` 重载页面（清除残留弹窗状态）
4. 重新 inject CSS + 切账号 + 全部好友 + 刷新标签数据
5. 再批量打标（此时所有标签都已存在，链式 setTimeout 一次成功）

⚠️ 不要在打标过程中发现标签不存在再去创建 — 那会导致 `dialog.remove()` 破坏 Vue 状态，后续按钮点击全部失效。

## 搜索+点击+弹窗 合并调度模式

```js
// 搜索客户 + 2秒后点添加标签按钮（减少 tool call 数量）
(function(){
  var inp = document.querySelector('input[placeholder="请输入昵称搜索"]');
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
  setter.call(inp, '客户名');
  inp.dispatchEvent(new Event('input',{bubbles:true}));
  setTimeout(function(){
    var tables = document.querySelectorAll('table');
    var rows = tables[3].querySelectorAll('tbody tr');
    if(rows.length > 0){
      var btn = rows[0].querySelector('.FriendLabelAddButton');
      btn.dispatchEvent(new MouseEvent('mousedown',{bubbles:true,cancelable:true,view:window}));
      btn.dispatchEvent(new MouseEvent('mouseup',{bubbles:true,cancelable:true,view:window}));
      btn.click();
    }
  }, 2000);
  return 'search + click scheduled';
})()
```

## 等待时间参考

| 操作 | 最小等待 |
|------|---------|
| 搜索渲染 | 2 秒 |
| 弹窗出现 | 3 秒 |
| filter 渲染 | 1 秒 |
| 确定后持久化 | 6 秒 |
| 刷新标签数据 | 3 秒 |
| 新增标签保存 | 5 秒 |
