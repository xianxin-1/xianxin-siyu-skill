# AutoSale 操作 - agent-browser 命令速查

本文件列出在 AutoSale 平台上用 agent-browser --auto-connect 执行所有操作的具体命令。
使用方式：`~/.local/bin/agent-browser --auto-connect <command>`

## 核心原则

- 所有 DOM 查询用 `eval '<js>'` 中 IIFE 返回 JSON 字符串
- 链式操作：`agent-browser ... && sleep N && agent-browser ...`
- agent-browser daemon 有闲置超时，长时间推理间隔可能需要重连。尽量把相关操作打包到一个 terminal 调用中

## WeChatView 操作

### 获取账号列表（含索引和在线状态）
```bash
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");return JSON.stringify(Array.from(items).map(function(i,idx){return {idx:idx,text:i.innerText.split("\\n")[0],className:i.className};}).filter(function(x){return x.text;}));})()'
```

### 检测离线账号
```bash
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");var offline=[];for(var i=0;i<items.length;i++){if(items[i].className.indexOf("filter")!==-1)offline.push({idx:i,text:items[i].innerText.split("\\n")[0]});}return JSON.stringify(offline);})()'
```

### 切换账号（先 findIndex，再 scrollIntoView + click）
```bash
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");var idx=-1;for(var i=0;i<items.length;i++){if(items[i].innerText.indexOf("Cleo")!==-1){idx=i;break;}}if(idx<0)return "not found";items[idx].scrollIntoView({block:"center"});setTimeout(function(){items[idx].click();},300);return "switching:"+idx;})()' && sleep 3 && agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");for(var i=0;i<items.length;i++){if(items[i].innerText.indexOf("Cleo")!==-1)return items[i].className;}return "not found";})()'
```

### 扫描今日私聊客户（6/24 示例，替换日期）
```bash
agent-browser --auto-connect eval '(function(){var groupPattern=/讨论会|联盟|交流|采购|IC|供求|求购|出货|中介|回收|群|芯片|电子|华强北|明码标价|半导体|物料|停产料|对接/;var items=document.querySelectorAll(".topItem.chatUserListItem, .chatUserListItem");var result=[];for(var i=0;i<items.length;i++){var text=items[i].innerText.replace(/\\s+/g," ").trim();var name=items[i].innerText.split("\\n")[0]||"";if(text.length>0&&!groupPattern.test(name)&&(text.indexOf("6/24")!==-1||text.indexOf("2026-06-24")!==-1)){var img=items[i].querySelector("img");if(img&&img.src.includes("wework.qpic.cn"))continue;if(name.indexOf("闲芯")!==-1)continue;result.push({idx:i,name:name,text:text.substring(0,180)});}}return JSON.stringify(result);})()'
```

### 搜索客户并进入聊天
```bash
agent-browser --auto-connect eval '(function(){var s=document.querySelector("input[placeholder=\\"搜索\\"]");var setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set;setter.call(s,"厚兴");s.dispatchEvent(new Event("input",{bubbles:true}));return "searched";})()' && sleep 2 && agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".chatUserListItem");if(!items.length)return "no items";items[0].scrollIntoView({block:"center"});items[0].click();return items[0].innerText.split("\\n")[0];})()' && sleep 2 && agent-browser --auto-connect eval '(function(){var area=document.querySelector(".message-list-area");return area?area.innerText:"no area";})()'
```

## LabelMgmt 操作

### 打开 LabelMgmt 并注入 CSS 遮罩
```bash
agent-browser --auto-connect open https://autosale.3amao.com/home/LabelMgmt && agent-browser --auto-connect eval '(function(){if(!document.querySelector("#hermes-overlay-shield")){var style=document.createElement("style");style.id="hermes-overlay-shield";style.textContent=".el-overlay{pointer-events:none!important;}";document.head.appendChild(style);}return "ok";})()'
```

### 切账号 + 刷新
```bash
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");for(var i=0;i<items.length;i++){if(items[i].innerText.indexOf("Cleo")!==-1){items[i].scrollIntoView({block:"center"});items[i].click();return "switching";}}return "not found";})()' && sleep 3 && agent-browser --auto-connect eval '(function(){var btns=document.querySelectorAll("button");for(var j=0;j<btns.length;j++){var t=btns[j].textContent.trim();if(t==="全部好友"||t==="刷新标签数据"){btns[j].click();}}return "ready";})()'
```

### 搜索客户（LabelMgmt）
```bash
agent-browser --auto-connect eval '(function(){var inp=document.querySelector("input[placeholder=\\"请输入昵称搜索\\"]");var setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set;setter.call(inp,"厚兴");inp.dispatchEvent(new Event("input",{bubbles:true}));return "searched";})()' && sleep 2 && agent-browser --auto-connect eval '(function(){var tables=document.querySelectorAll("table");var rows=tables[3].querySelectorAll("tbody tr");if(!rows.length)return "no rows";return JSON.stringify(Array.from(rows).map(function(r,i){return {i:i,text:r.textContent};}));})()'
```

### 点添加标签按钮
```bash
agent-browser --auto-connect eval '(function(){var tables=document.querySelectorAll("table");var rows=tables[3].querySelectorAll("tbody tr");if(!rows.length)return "no rows";var btn=rows[0].querySelector(".FriendLabelAddButton");btn.dispatchEvent(new MouseEvent("mousedown",{bubbles:true,cancelable:true,view:window}));btn.dispatchEvent(new MouseEvent("mouseup",{bubbles:true,cancelable:true,view:window}));btn.click();return "clicked";})()' && sleep 3
```

### 弹窗中勾选标签
```bash
# filter + 勾选 + 确定 三步合一
agent-browser --auto-connect eval '(function(){var dialogs=document.querySelectorAll(".el-dialog");var dialog=dialogs[dialogs.length-1];var inp=dialog.querySelector(".el-input__inner");var setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set;setter.call(inp,"SAMSUNG");inp.dispatchEvent(new Event("input",{bubbles:true}));return "filtered";})()' && sleep 1 && agent-browser --auto-connect eval '(function(){var dialogs=document.querySelectorAll(".el-dialog");var dialog=dialogs[dialogs.length-1];var rows=dialog.querySelectorAll("table")[1].querySelectorAll("tbody tr");for(var i=0;i<rows.length;i++){var text=rows[i].textContent.replace(/\\s+/g," ").trim();if(text.indexOf("SAMSUNG")!==-1){var cb=rows[i].querySelector(".el-checkbox__input");if(cb.className.indexOf("is-checked")===-1)cb.click();var btns=dialog.querySelectorAll("button");for(var j=0;j<btns.length;j++){if(btns[j].textContent.trim()==="确定"){btns[j].click();return "done";}}}}return "not found";})()'
```

### 刷新验证
```bash
sleep 8 && agent-browser --auto-connect eval '(function(){var btns=document.querySelectorAll("button");for(var i=0;i<btns.length;i++){if(btns[i].textContent.trim()==="刷新标签数据"){btns[i].click();return "refreshed";}}return "no refresh";})()' && sleep 3 && agent-browser --auto-connect eval '(function(){var inp=document.querySelector("input[placeholder=\\"请输入昵称搜索\\"]");var setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set;setter.call(inp,"铧中");inp.dispatchEvent(new Event("input",{bubbles:true}));return "searched";})()' && sleep 2 && agent-browser --auto-connect eval '(function(){var tables=document.querySelectorAll("table");var rows=tables[3].querySelectorAll("tbody tr");if(!rows.length)return "no rows";return rows[0].textContent;})()'
```

## xx_cli 上传命令

### internal-active-upload
```bash
~/bin/xx_cli price internal-active-upload --company "公司名" --name "联系人"  --item "型号1:数量:品牌" --item "型号2:数量2:品牌2" --filiale 2 --weixin xianxin50 --format json
```

### internal-passive-response（⚠️ 不带 --name）
```bash
~/bin/xx_cli price internal-passive-response --model "型号" --company "公司名" --price <价格> --money 5 --weixin xianxin50 --format json
```

## 企微 webhook 推送
```bash
curl -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=b9dba4bc-f1ab-4a40-b279-cf2878ce5b48" -H "Content-Type: application/json" -d '{"msgtype":"markdown","markdown":{"content":"..."}}'
```
