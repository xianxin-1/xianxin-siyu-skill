---
name: "打标签:上传询盘"
version: "1.0.0"
description: AutoSale 微信打标签+询盘上传工作流 — LabelMgmt 页面操作，包括 Vue isTrusted 事件处理、TABLE 索引、标签树、完整代码元素
triggers:
  - autosale 打标签
  - 微信打标签
  - 询盘上传
  - LabelMgmt
  - 精准群发 标签
---
# AutoSale 微信打标签+询盘上传 v2.0

## ⚠️ 执行铁律（违反任何一条立即停止修正）

1. **每步必须验证通过才能继续**，不通过就重试，不能跳过
2. **同一操作连续 2 次失败 → 刷新页面重新初始化**，不能换方法绕
3. **切账号必须 findIndex 动态查**，不能用硬编码索引
4. **切账号后必须验证 `className === 'check'`**，不通过不继续
5. **首次点 添加标签 出套餐弹窗 → 关掉等 2s 重试**，不换点击方法
6. **勾选用 `.el-checkbox__input.click()`**，这是 skill 原版方法，已验证可靠
7. **执行每个 Step 前，先加载本 skill 确认该步的代码**，不能凭记忆执行
8. **打完标签必须验证**：刷新标签数据→重新搜客户→读textContent确认标签已出现，未验证不能说"完成"
9. **弹窗正常打开时关闭用「取消」按钮**，不用 dialog.remove()，更不能 navigate 刷新（会重置微信号）。只有 dialog.remove() 已破坏状态时才 navigate
10. **setTimeout链式打标后必须验证**：链式操作可能静默失败（如标签不存在导致中断），必须验证结果
11. **建品牌标签前先查变体**：用部分关键词模糊搜（如 SILABS 先搜「SI」），确认系统里没有标准全称（如 SILICON LABS/芯科）。品牌标签多为「英文全称/中文名」格式，别凭缩写直接建多余标签。**标签过滤可能大小写敏感且账号间命名不同**：如系统已有小写 `infineon` / `intel` 或首字母大写 `Samsung` 时，大写 `INFINEON` / `INTEL` / `SAMSUNG` 可能搜不到；必须同时尝试小写、首字母大写、前缀、中文别名（`infineon`/`infi`/`英飞凌`、`intel`/`英特尔`、`Samsung`/`三星`）后才能判定不存在。常见：SILABS→SILICON LABS、瑞芯微→ROCKCHIP、安森美→ON
12. **打标前先load skill确认步骤再操作**（2026-06-25）：用户发现操作不对时会说"看下skill"，说明对步骤不熟。执行每个 Step 前先加载本 skill 确认当前步骤的代码和方法
13. **标签验证必须精确匹配，避免子串误判**（2026-06-26/30 教训）：验证品牌标签时不要用裸子串（如 `ST` 会误命中 `JST/日压`），要匹配完整标签名/中文名/分隔符形式（如 `ST/意法半导体`、`TI/德州仪器`、`infineon`），并读取完整 `textContent`。注意不同微信号标签库命名可能不同：Emily 账号里 ST 可能显示为 `ST(72)`，这时可匹配弹窗候选的精确 `^ST\(\d+\)$`，不要误选 `STM` 或 `ST渠道商`，也不要因没有 `ST/意法半导体` 就新建重复标签。
14. **新建标签必须在目标账号上下文中执行**（2026-06-29 教训）：LabelMgmt 标签库按当前选中微信号加载。刷新/重载后先切目标账号并验证 `className === 'check'`，再点顶层「新增标签」。如果还开着「给好友/给客户添加标签」弹窗，先取消或重载；只有弹窗标题为「新增标签」且 input placeholder 为「请输入标签名称」才算进入正确的新建流程。新建后若客户添加标签弹窗仍搜不到，完整重载 LabelMgmt → 重新切账号 → 刷新标签数据 → 重新打开客户弹窗。
15. **候选列表单独输出**：不要埋在分析说明里，必须有独立小节（如 ### 待上传候选），每条一行
15. **报告时区分「有命中」和「可上传」**（2026-06-25 教训）：扫描报告必须两阶段：第一阶段报告「有今日私聊命中的客户」（每个号几条、名字）；第二阶段分析后报告「可上传的新需求」。不能把"无新需求可上传"笼统说成"无私聊命中"
16. **通过过滤后的今日私聊候选才需要逐个进聊天滚到顶读完**（2026-06-25 修正）：先按 Step 1 的 Python 过滤规则处理：rc > 10 精准群发跳过；去掉称谓后句子重复 >1 跳过；客户未回复/只有我方群发模板无实质回复跳过。只有客户有回复或列表摘要显示具体型号/价格/需求等实质内容的候选，才逐个进聊天滚到顶读完整 message-list-area。群聊/统货商/回收商继续跳过。遗漏通过过滤的候选=违规
17. **同日二轮/多轮复查只看新增/未处理客户**（2026-06-26 新增）：当天第一轮已进入聊天核实过的客户，二轮扫描时保留 skip list，不重复进入聊天；但仍要重新逐账号扫描今日列表，找出第一轮后新出现或未处理的客户。最终企微需说明“本轮只查看新增/未处理客户”。
18. **客户推库存只记录不上传，但必须进最终企微**（2026-06-25 新增）：客户/同行给我们发库存、到货清单、清库存、问有没有人收、优势出货等，属于供货/推库存信息，**不执行询盘上传、不打询盘标签**。但只有在**双方当天有交流/客户当天有实质回复**的情况下才记录；纯群发库存广告、客户未互动、群聊库存信息不记录。需记录客户名、型号/品牌/数量/批次/价格/备注，并在最终企微里单独列「客户推库存记录」。
19. **企业微信客户规则（2026-07-15 用户更正）**：头像 URL 含 `wework.qpic.cn` 的企业微信客户，若客户主动发具体型号/数量/找货/问价，**照常上传询盘**；但 **不进入标签页打标签**（企微客户不打标签）。最终企微需单独标注“企业微信客户：已上传询盘、不打标签”。
20. **AutoSale 2026-07-16 大更新页面路径**：旧 `/home/WeChatView` 已变为聚合聊天 `https://autosale.3amao.com/home/personal-workbench/chat`；旧 `/home/LabelMgmt` 已变为打标签 `https://autosale.3amao.com/home/personal-workbench/labels`。任务开始时必须打开新 URL；若旧 URL 返回“页面不存在/404”，不要继续扫描，改用新页面并重新确认 DOM 结构。
21. **新版聚合聊天消息读取（2026-07-16 适配）**：新版右侧消息 DOM 可能不再立即渲染旧 `.WeChatContentItems > div`，不要因 DOM 空就判定无消息。可用 API 读取：会话列表 `GET https://api.3amao.com/channel-api/wxMsgConv/getWxMsgConvPage?start=1&limit=50&wxId=<微信号wxId>&keyword=<关键词>&isShowUnread=false` 只用于筛候选/拿 `friendId`，它只有最后一条摘要，**不能据此判断完整需求**。聊天记录用 `POST https://api.3amao.com/channel-api/chatRecord/getChatRecordList`，JSON `{wxId, friendId, month:"YYYYMM", number:80, offset:""}`。接口返回的是月内最近消息；**判定时只看用户指定日期/当天的所有消息**（按 `createAt` 日期过滤），不能把历史消息当当天需求，也不能只看最后一条。若返回 80 条仍不足以覆盖当天 00:00，继续用当前结果最早一条 `createTime` 作为 `offset` 向前翻页，直到早于当天 00:00 或无更多数据。请求头从页面 localStorage 取 `Token` 与 `cid`；不要在最终报告暴露 token。
22. **新版标签页接口（2026-07-16 实测可用，优先接口打标）**：标签页 `https://autosale.3amao.com/home/personal-workbench/labels` 可用接口代替弹窗 DOM。认证同上：请求头 `Token`/`cid` 从 localStorage 取。只读：标签库 `GET /channel-api/wxLabel/getLabelsAndFriendNum?wxId=<wxId>` 返回 `labelId,labelName,friendNum`；搜客户/读当前标签 `POST /channel-api/wxFriend/getWxFriendPage`，JSON `{wxId,keyword,start:1,limit:10,type:0,labelIds:[]}` 返回 `friendId,remark,labelList,wxContacts`。写入：`POST /scrm/wechat/wxLabel/<wxId>/setContactLabel`，JSON `{toWxId:<friendId>,labelIds:[...]}`。**setContactLabel 已实测成功**：Jane 账号客户 `苏州-celesta@Jerry` 原 `labelList=7(沉默客户2)`，合并提交 `[6,7]` 后验证为 `6,7`，保留旧标签并新增 `沉默客户1`。注意：此接口是覆盖式保存，真实打标前必须先读取客户当前 `labelList`，与新增标签去重合并后再提交，禁止只传新增标签以免清空旧标签。建议 `labelIds` 用数字数组（如 `[6,7]`），提交后等 5-8 秒再复查；刚写完立即查可能仍是旧缓存。验证必须两步至少其一通过：①再次 `getWxFriendPage` 验证 `labelList` 包含目标 `labelId`；②用 `getWxFriendPage` 带 `labelIds:[目标labelId]` + 客户关键词过滤，确认目标 `friendId` 出现在该标签下。未验证不能说完成。新建标签接口：`POST /scrm/wechat/wxLabel/<wxId>/createLabel`，JSON `{wxId,labelName}`；删除标签接口存在但本流程禁用。新版聊天/标签/素材资源库接口的完整补充见 `references/2026-07-16-autosale-new-api-surfaces.md`。
23. **新版聚合聊天修改客户备注接口（2026-07-16 定位，写接口慎用）**：聚合聊天 `https://autosale.3amao.com/home/personal-workbench/chat` 的“修改备注”按钮前端调用 `ge({wxId,toWxId,remark})`，对应主包接口 `POST /scrm/wechat/commandSend/<wxId>/updateFriendRemark`，JSON `{wxId:<我方微信wxId>, toWxId:<客户friendId>, remark:<新备注>}`。真实修改前先用会话列表或 `POST /channel-api/wxFriend/getWxFriendPage` 精确确认目标账号、`friendId`、原 `remark`/昵称，避免同名误改；提交后等待几秒，再用 `getWxFriendPage` 或会话列表复查 `remark` 是否更新。企业微信/企微客户另有接口：`POST /scrm/wxwork/commandSend/<userId>/remark`、`PUT /scrm/wxwork/commandSend/<userId>/remarkExternal`，不要和个人微信接口混用。
24. **新版聚合聊天发消息接口（2026-07-16 定位，高风险写接口）**：个人微信客户发消息走 `/scrm/wechat/messageSend/<wxId>/...`，真实调用前必须精确确认目标账号 `wxId`、客户 `friendId/toWxId`、客户备注/昵称/头像，并由用户明确给出发送内容；发后用 `POST /channel-api/chatRecord/getChatRecordList` 复查当天聊天记录。文本：`POST /scrm/wechat/messageSend/<wxId>/text`，JSON `{wxId,toWxId,content,ats:""}`；图片：`/image` `{wxId,toWxId,url}`；视频：`/video` `{wxId,toWxId,url,thumb:"",duration:秒}`；语音：`/voice` `{wxId,toWxId,url,duration:秒}`；文件：`/file` `{wxId,toWxId,url,title}`；Emoji：`/emoji`；链接：`/link`；小程序：`/weApp`；视频号：`/videoChannels`。引用回复仅支持文本：`POST /scrm/wechat/messageSend/<wxId>/quote`，body `{toWxId,title:<文本>,month:"YYYYMM",msgId:<被引用消息ID>}`。撤回：`POST /scrm/wechat/messageSend/<wxId>/revokeMsg`，转发：`/forwardMsg`。文件/图片/音视频需先通过上传接口拿 URL（同素材库上传：`/auth/auth/upload/up?module=file`）。企微另走 `/scrm/wxwork/messageSend/<userId>/text|image|file|voice|video|gif|link|webApp|voiceChannels`，不要和个人微信接口混用。

## 触发条件
在 AutoSale 平台（autosale.3amao.com）对指定客户打标签。

> 📌 **姊妹流程位置（找 skill 别只搜 `~/.hermes/skills`）**：AutoSale「精准群发完整流程」是独立 skill，叫 `accurate-group-send`，存在 **OpenClaw workspace**：`~/.openclaw/workspace/skills/accurate-group-send/SKILL.md`。本用户同时跑 Hermes 和 OpenClaw，AutoSale 相关 skill 分散在两处，搜不到时两个目录都要查（`~/.hermes/skills/` 和 `~/.openclaw/workspace/skills/`）。

## 🔴 浏览器选择铁律（2026-06-24 用户强制要求）

**禁止使用 Hermes 内置 browser 工具**（browser_navigate / browser_cdp / browser_click / browser_type / browser_snapshot）。
默认统一用本机 agent-browser --auto-connect 通过 terminal 操作：
```bash
~/.local/bin/agent-browser --auto-connect <command>
```
所有 DOM 操作在 eval('...') 中执行，用 IIFE + return 输出结果。

**用户指定 9222 Chrome 时优先级更高（2026-07-15 补充）：** 如果用户明确说“用 9222 浏览器环境”或指出命令 `/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`，不要重新打开 Chrome，也不要继续默认 `--auto-connect`；直接连接用户已打开的 9222：
```bash
export NO_PROXY=127.0.0.1,localhost
export no_proxy=127.0.0.1,localhost
~/.local/bin/agent-browser --cdp 9222 <command>
```
若 `curl http://127.0.0.1:9222/json/version` 超时，先检查是否被 `http_proxy` 代理走；用 `curl --noproxy '*' http://127.0.0.1:9222/json/version` 验证。详见 `references/2026-07-15-9222-cdp-and-chat-cases.md`。

**不要为本流程创建临时脚本或批量自动化脚本**（用户已纠正）：skill 的执行方式是 `agent-browser --auto-connect open/eval` 一步步跑、用 `&& sleep` 链接必要步骤；不要额外写 `hermes-verify-*.py`、临时 Python/JS 文件来“验证 skill”或批量替代手工步骤。

### agent-browser 常用映射
| 场景 | 命令 |
|------|------|
| 导航到页面 | `~/.local/bin/agent-browser --auto-connect open <url>` |
| 执行 JS 查 DOM | `~/.local/bin/agent-browser --auto-connect eval '<js>'` |
| 搜索聊天列表 | eval 中 setter + input event → sleep 2 → read items |
| 点聊天列表项 | eval 中 scrollIntoView({block:'center'}) → .click() |
| 读聊天消息 | eval 中 document.querySelector('.message-list-area').innerText |
| LabelMgmt 切账号 | eval 中 findIndex + scrollIntoView + click → sleep 3 → verify className |
| LabelMgmt 搜客户 | eval 中 setter + input → sleep 2 → read TABLE[3] rows |
| 点添加标签按钮 | eval 中 dispatchEvent(MouseEvent) + .click() |

### 连续操作技巧
用 `&&` + `sleep` 链式执行（agent-browser 的后台 daemon 保持页面状态）：
```bash
agent-browser eval '...scrollIntoView...click()' && sleep 3 && agent-browser eval '...verify className...'
agent-browser eval '...setter...dispatchEvent...' && sleep 2 && agent-browser eval '...read tables...'
```

⚠️ 不要在每个 eval 调用间做复杂模型推理，agent-browser daemon 会在 eval 间隔断开连接（闲置超时）。尽量把相关操作打包到同一个 terminal 命令中用 `&&` 链。

---

## Step 0：登录 + 切换账号

**🔴 切换微信号前先确认：当前在扫描阶段（WeChatView）还是打标签阶段（LabelMgmt）？目标账号是哪个？** 不要在错误账号执行打标操作。如果拿不准，先查一遍 index 确认。

1. `agent-browser --auto-connect open` → https://autosale.3amao.com/login（账号密码已自动填充）
2. `agent-browser --auto-connect eval` 点击登录按钮；如果浏览器跳回 `/login` 且 `.WeChatListItems > div` 数量为 0，说明登录态过期/表单未填，先完成正常 AutoSale 登录，再继续
3. `agent-browser --auto-connect open` → https://autosale.3amao.com/home/personal-workbench/chat，并验证账号列表已加载（通常 20 个账号）；不要在 login 页直接扫描，否则会误报所有账号 not found
4. **检测目标账号是否离线**（执行JS检查class是否含`filter`）
   - 离线 → 发webhook → **暂停任务等人工**
   - 在线 → 继续
5. `agent-browser --auto-connect eval` 切换目标账号的 IIFE（scrollIntoView → click）
6. **等3秒**（用 `sleep 3 &&` 链到下一个 eval）
7. 验证 `className === 'check'` 确认切换成功

### 账号切换代码

**切换后必须清空搜索框：** 每次切完微信号后，左侧搜索框残留着上个客户的搜索关键词。不清空直接搜新客户，下拉列表可能混着旧结果。标准清空代码：

**切换后清空搜索框（在切完账号后、搜新客户前执行）：**
```js
var inp = document.querySelector('input[placeholder="请输入昵称搜索"]');
if(inp){
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, '');
  inp.dispatchEvent(new Event('input', {bubbles: true}));
}
```

**WeChatListItems索引（每次navigate后都要重新确认，数量和顺序可能变化）：**
```
// navigate后完整列表获取方式（返回所有账号的完整textContent）：
;(function(){
  var items = document.querySelectorAll('.WeChatListItems > div');
  return Array.from(items).map(function(i, idx){
    var lines = i.innerText.split('\n');
    return idx + ':' + i.className.split(' ')[0] + ' ' + lines[0] + ' | ' + (lines[1] || '').trim();
  }).join('\n');
})()

// 当前确认的账号（2026-05-26，列表共20项）：
// index 5 = Cleo（class=check时为已选中）
// index 7 = Emily
// index 11 = Mige（实际确认 2026-06-11；之前文档写的 index 10 已过时！）
// ⚠️ 每次navigate后索引可能变化（账号上下线、filter状态），必须用findIndex动态确认，不能用固定索引
// 🔴 2026-06-11 教训：硬编码 index=10 切到了 Chloe，实际 Mige 在 index=11。永远用 findIndex！
```

**检测离线状态：**
```js
;(function(){
  var container = document.querySelector('.WeChatListItems');
  var divs = container ? container.querySelectorAll(':scope > div') : [];
  var offline = [];
  for(var i=0; i<divs.length; i++) {
    if(divs[i].className.indexOf('filter') !== -1) {
      var name = divs[i].querySelector(':scope > div:last-child');
      offline.push({idx:i, name: name ? name.textContent.trim() : '?'});
    }
  }
  return JSON.stringify(offline);
})()
```
- `filter` class = 离线/头像灰色

**切换正确方式（必须先scrollIntoView再click）：**
```js
document.querySelectorAll('.WeChatListItems > div')[index].scrollIntoView({block:'center'});
// 等1秒
document.querySelectorAll('.WeChatListItems > div')[index].click();
// 等3秒
document.querySelectorAll('.WeChatListItems > div')[index].className  // 应为 'check'
```
⚠️ 直接点击不在可视区域内的账号，UI选中状态会变但账号实际没切换，必须先scrollIntoView

---

### Step 1：扫描今日私聊客户（WeChatView）

**🔴 第一步：确认今天日期！** 不要假设日期，必须从页面时间戳或系统时间确认今天是几号，再写入扫描 JS 的日期过滤条件。2026-06-16 教训：用了6/15扫描实际是6/16，漏掉整天客户。

⚠️ **第一步：确认今天日期！** 用户说的"今天"不一定等于会话开始日期。如果用户明确说了日期（如"6月17日"），以用户说的为准。不确定时问一句。2026-06-16 教训：用6/15扫了一圈全是旧数据，用户纠正后才发现当天是6/16。

⚠️ **日期过滤是强制步骤，不能跳过！** 2026-06-15 教训：对 Emily/Mige 执行扫描时没加日期条件，漏掉当日客户。先扫全量再手工筛日期=漏报。

🔴 **Step 1 第零步：确认今日日期**（2026-06-16 教训：用了 6/15 扫描实际是 6/16，浪费整轮扫描）
```js
new Date().toLocaleDateString('zh-CN')  // 返回如 "2026/6/16"
```
拿到日期后在下方扫描 JS 中替换 `6/16` 和 `2026-06-16`。**不要从对话开始时间推断日期，必须从页面实时获取。**

⚠️ **日期必须取当天实际日期（问用户确认或看系统时间），不能沿用上次扫描的日期或会话开始日期！** 2026-06-16 教训：会话开始于6/15，第二轮任务用户说"今天"时实际已是6/16，我仍用6/15扫描导致全部漏报。

1. **高效方法：直接按日期筛选会话列表**（无需逐个搜索）
   ```js
   ;(function(){
     var items = document.querySelectorAll('.topItem.chatUserListItem, .chatUserListItem');
     var result = [];
     // 🔴 群聊检测关键词（仅靠「群」字会漏掉如"IC芯片讨论会""华强北联盟"等群聊）
     var groupPattern = /讨论会|联盟|交流|采购|IC|供求|求购|出货|中介|回收|群|明码标价|半导体|物料|停产料|对接/;
     for(var i=0; i<items.length; i++){
       var text = items[i].innerText.replace(/\\s+/g,' ').trim();
       var name = items[i].innerText.split('\\n')[0] || '';
       if(text.length > 0 && !groupPattern.test(name) && (text.indexOf('6/16') !== -1 || text.indexOf('2026-06-16') !== -1)){
         // 🔴 标记企业微信客户：头像URL含 wework.qpic.cn。企业微信客户可以上传询盘，但不打标签。
         var img = items[i].querySelector('img');
         var isWework = !!(img && img.src.includes('wework.qpic.cn'));
         // 🔴 排除内部账号（闲芯May/Susan/Cleo等系统通知）
         if(name.indexOf('\u95f2\u82af') !== -1) continue;
         result.push({idx: i, text: text.substring(0, 150)});
         if(name.indexOf('\u95f2\u82af') !== -1) continue;
         result.push({idx: i, text: text.substring(0, 150)});
       }
     }
     return JSON.stringify(result);
   })()
   ```
   - 会话列表偶数项可能为空行（idx=1,3,5...），`text.length > 0` 过滤空行
   - 🔴 企业微信客户：头像URL含 `wework.qpic.cn`，扫描时**不要跳过**；标记为企业微信，后续若有具体型号需求则照常上传询盘，但不打标签。
   - 🔴 内部账号：name 含「闲芯」前缀（闲芯May/Susan/Emily 等内部通知）→ 跳过。在 JS 中加 `if(name.indexOf('闲芯')!==-1) continue;`
   - 🔴 群聊检测已增强为多维关键词匹配（`/讨论会|联盟|交流|采购|芯片|IC|供求|求购|出货|电子|华强北|中介|回收|群|明码标价|半导体|物料|停产料|对接/`），仅靠「群」字检测会漏掉大量群聊
   - 🔴 **伪个人群聊**：有些群名看起来像个人（如「米德高斯 - ADI现货/分货/排单」），名字通过了所有过滤但实际是群。进入聊天后如果消息中出现 **3个以上不同 chatNikeName** → 判定为群聊，跳过不打标签
   - 🔴 **收货商/回收商（2026-06-22）**：名字或消息含 `收购`/`回收`/`高价找`/`高价收`/`高价收购`/`诚心收`（如「阿文收购XILINX ALTERA @老板」发「高价找：XCZU19EG...」）→ 这是同行在找货源/收料，不是客户向我们买 → **跳过不采集不打标**。注意 `收购`/`高价找` 不在旧 CUSTOMER_SELL_KEYWORDS 里，需手动判断
   - 🔴 **Emily/Mige 等账号 80%+ 聊天项是群聊，群名不含「群」字（如"IC芯片讨论会""芯片业务交流合作""华强北芯片联盟"，也可能是"军工芯片采购1群"这种数字插入形式），增强检测后私聊客户极少。执行时不要把 skill 的 groupPattern 缩窄成只匹配`采购群`，要保留`采购|讨论会|交流|联盟|IC|芯片`等宽匹配；漏判的伪个人/伪频道仍需进聊天后用 3+ chatNikeName 判群聊。
2. **旧方法（备选）：** 用搜索框逐个搜，搜索框 placeholder 是 `"搜索"`（无逗号）
3. 确认目标客户后 → 进聊天 → **滚到顶**（`wraps[3].scrollTo({top:0, behavior:'instant'})`）→ 读消息JSON
4. **过滤逻辑（先过滤，再决定是否进聊天）：**
   - rc > 10 → 精准群发 → **严格跳过**
   - 去掉称谓后句子重复 >1 → 跳过（但若客户当天有回复，仍要进入聊天核实，避免摘要漏掉后续型号）
   - 客户未回复、只有我方群发模板、或列表摘要显示仅我方发送内容 → **跳过，不需要进入聊天**
   - **客户当天有回复 → 进入逐个聊天确认**（即使列表摘要没有型号；摘要只能说明最后一条/片段，不能证明完整当天记录无型号）
   - rc ≤ 10 且客户有回复/列表摘要含型号、价格、需求、压价、问库存、问交期等实质信号 → 进入逐个聊天确认
   - 🔴 企业微信（头像URL含 `wework.qpic.cn`）→ **可以上传询盘，但不打标签**。若客户有具体型号/数量/找货/问价，按普通客户执行 `internal-active-upload --filiale 2`；上传成功后不要进入 LabelMgmt 给该客户打标签，最终报告写“企业微信客户：已上传、不打标签”。
5. **双方都说过话的定义：**
   - ✅ 我们报价 + 客户继续压价/追问/接受
   - ✅ 多轮讨价还价
   - ✅ 我们推荐型号，客户接受或继续问
   - ⚠️ 客户主动问具体型号，即使我们回无货/已出完、客户只回"👌"或"好的"，也属于客户主动求购，必须上传（意向=询价(无货)）
   - ❌ 客户只说"谢谢"且当天没有具体型号/求购
   - ❌ 客户第一条消息是群发模板且之后无实质回复

### 多账号批量扫描流程（2026-06-25 新增）

当需要同时扫多个微信号（如 Cleo/Emily/Mige/Melo/Lydia 等）时：

1. **先拿全部列表**（一次 eval 获取所有目标账号的索引、在线状态）
2. **逐个切换 → 扫描**：对每个在线账号，依次执行：
   - findIndex 定位 → scrollIntoView → click → sleep 3 → 验证 className === 'check'
   - **清空搜索框**（见上文的清空代码）
   - 执行扫描 JS 查今日日期命中
   - 记录结果，**切下一个时不需回到 WeChatView 首页**，直接在左侧列表切
3. **读完所有号后再回头看候选**：回到每个候选所在的账号，**先清空搜索框**，再搜索客户进聊天读今天内容
4. **一次性汇总**：所有号扫完后再决定上传/打标

⚠️ 关键注意：
- 每个号切完都要 verify className === 'check'，否则扫到的是上一个号的会话列表
- **每次搜索客户前都必须先清空搜索框**，不管是 WeChatView 搜索框（placeholder="搜索"）还是 LabelMgmt 搜索框（placeholder="请输入昵称搜索"）。不清空=可能搜到旧结果，这是 2026-06-25 被用户纠正过的问题

### 批量扫描执行模板

```bash
# Step 1: 获取所有目标账号的索引
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");return JSON.stringify(Array.from(items).map(function(i,idx){return {idx:idx,text:i.innerText,className:i.className};}).filter(function(x){return x.text.indexOf("Cleo")!==-1||...||x.text.indexOf("Lydia")!==-1;}));})()'

# Step 2: 逐一切换 + 扫描（每个号以下模板执行一次）
agent-browser --auto-connect eval '(function(){var items=document.querySelectorAll(".WeChatListItems > div");items[INDEX].scrollIntoView({block:"center"});setTimeout(function(){items[INDEX].click();},300);return "switching";})()'
sleep 3
agent-browser --auto-connect eval '(function(){return document.querySelectorAll(".WeChatListItems > div")[INDEX].className;})()'
agent-browser --auto-connect eval '(function(){/* 扫描JS, 同上文的日期过滤JS */})()'\n```\n\n**⚠️ 必须用日期筛选，不能依赖虚拟滚动可见区范围**

**JS代码 — 一次性获取所有今日客户：**
```js
;(function(){
  var items = document.querySelectorAll('.topItem.chatUserListItem, .chatUserListItem');
  var result = [];
  for(var i=0; i<items.length; i++){
    var text = items[i].innerText.replace(/\s+/g,' ').trim();
    // 偶数idx为空行，跳过；筛选今日日期
    if(text.length > 0 && (text.indexOf('5/27') !== -1 || text.indexOf('2026-05-27') !== -1)){
      result.push({idx: i, text: text.substring(0, 150)});
    }
  }
  return JSON.stringify(result);
})()
```
⚠️ 会话列表偶数idx为空行（如idx=1,3,5...），只取有内容的客户行
⚠️ 用日期"5/27"或"2026-05-27"筛选，比逐个搜索更完整，不会因虚拟滚动只渲染40个客户而漏掉

**账号索引参考（仅作参考，每次 navigate 后必须用 findIndex 动态确认！）：**
- Cleo ≈ index 5
- Emily ≈ index 7
- Mige ≈ index 11（⚠️ 2026-06-11 确认；之前文档的 index 10 是 Chloe！）
⚠️ 索引随时变化，**严禁硬编码**，必须用 `findIndex('账号名')` 动态查找

**确认wrap索引：**
```js
;(function(){
  var wraps = document.querySelectorAll('.el-scrollbar__wrap');
  return 'wraps count: ' + wraps.length + '\n' +
    Array.from(wraps).map(function(w, i){
      return i + ': parent=' + (w.parentElement ? w.parentElement.className : 'null') +
        ', sh=' + w.scrollHeight + ', st=' + w.scrollTop;
    }).join('\n');
})()
```
- wraps[3] 的 scrollHeight 通常最大（~3331px），st>0，即聊天消息的虚拟滚动容器
- wraps[0/1] 的 parentElement 含 `sidebar` 或 `leftSidebar`，是左侧标签列表的滚动
- wraps[2] 通常是聊天输入区域的滚动

**⚠️ WeChatView 搜索框搜索前必须先清空搜索框（防止残留上个客户的搜索词）：**\n\n```js\n// 1. 先清空搜索框\n;(function(){\n  var inp = document.querySelector('input[placeholder=\"搜索\"]');\n  if(inp){\n    var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;\n    setter.call(inp, '');\n    inp.dispatchEvent(new Event('input', {bubbles:true}));\n    return 'cleared';\n  }\n  return 'no input';\n})()\n```\n等0.5秒再搜索。\n\n**搜索客户（WeChatView）：**
```js
;(function(){
  var s = document.querySelector('input[placeholder="搜索"]');
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(s, '客户完整备注名');
  s.dispatchEvent(new Event('input', {bubbles: true}));
  return 'searched: ' + s.value;
})()
// 等1秒
;(function(){
  var items = document.querySelectorAll('.chatUserListItem');
  return items.length + ':' + Array.from(items).map(function(i){ return i.innerText.split('\n')[0]; }).join('|');
})()
```
⚠️ WeChatView 搜索框 placeholder 是 `"搜索"`（无逗号），LabelMgmt 是 `"请输入昵称搜索"`（有逗号）

**⚠️ WeChatView 搜索结果为空时的处理：** 搜索"芯皓电子@晓妮"返回0结果，但搜"芯皓电子"可以找到。这是搜索算法问题——完整备注名可能包含日期或手机号导致匹配失败。遇到搜不到时，尝试逐步缩短关键词（去掉@后的部分、去手机号、去日期）

**进入聊天（常规方法）：** `document.querySelectorAll('.chatUserListItem')[0].scrollIntoView({block:'center'}); document.querySelectorAll('.chatUserListItem')[0].click();`

**⚠️ 点击列表项后聊天不切换的 CDP 鼠标方案（优先级高于 browser_vision）：**
症状：搜索后列表显示正确客户在 item[0]，但 `.click()` / `dispatchEvent(MouseEvent)` / `mousedown+mouseup+click` 三连均不切换，聊天区域停留在上一个客户。这是已知的 WeChatView 搜索列表 bug（2026-06-09发现）。

修复：先等2秒重试 click，仍无效时用 setTimeout 链式 double-click：scrollIntoView → setTimeout 300 → click → setTimeout 1500 → click。**不要用 CDP Input.dispatchMouseEvent（用户已禁用 Hermes 内置 browser）**。
⚠️ 这是一个已知的 WeChatView 搜索列表 bug（2026-06-09发现），用 setTimeout 链式 double-click 即可绕过。

**⚠️ 搜索结果多行时的处理
var rect = item.getBoundingClientRect();
var cx = Math.round(rect.left + rect.width / 2);
var cy = Math.round(rect.top + rect.height / 2);
// 3. 用 browser_cdp + target_id 发送鼠标事件
//    method=Input.dispatchMouseEvent
//    params={"button":"left","clickCount":1,"type":"mousePressed","x":cx,"y":cy}
//    再发 mouseReleased 同坐标
```
⚠️ 坐标获取在 Runtime.evaluate 中完成，鼠标事件在 Input.dispatchMouseEvent 中发送，两步都在同一个 target_id 下

**⚠️ 搜索结果多行时的处理**：搜索"陈小姐"等通用词可能匹配大量结果（34+条），包含多个同名不同人。必须从 `cells[2].innerText` 判断是否是目标客户（可能不是 items[0]）。找到目标行后用 `items[index].scrollIntoView({block:'center'})` 定位再点。如果两个客户同名（如君云达电子有两个），用 `cells[2].innerText` 精确区分：
```js
var tables = document.querySelectorAll('table');
var rows = tables[3].querySelectorAll('tbody tr');
for(var i=0;i<rows.length;i++){
  var cells = rows[i].querySelectorAll('td');
  if(cells[2].innerText === '君云达电子 瑞昱 @卢先生'){
    rows[i].querySelector('button').click();
    break;
  }
}
```

⚠️ **Emily账号有80+聊天项**：包括大量群聊（微信群/工厂货源对接群/华强北交流群等），私聊客户很少。🔴 **群聊过滤 `text.indexOf('群')` 不够！** Emily 的群名如"IC芯片讨论会""芯片业务交流合作""华强北芯片联盟"不含"群"字但仍为群聊。**只需依赖日期过滤兜底**——只要日期匹配且非内部/群聊/回收统货商，都算候选；企业微信客户也要进入核实，有具体型号则上传但不打标签。群聊会在后续"进入聊天确认"环节被识别和排除。

**进聊天后滚到顶：**
```js
var wraps = document.querySelectorAll('.el-scrollbar__wrap');
wraps[3].scrollTo({top:0, behavior:'instant'});
```

**读取聊天消息（WeChatView）：**
- 搜索后聊天列表项 class = `chatUserListItem`（不是 `topItem.chatUserListItem`）
- 点击 `.chatUserListItem` 进入聊天
- 聊天消息容器 class = `message-list-area`（不是 `.WeChatContentItems`）
- 读取方式：`document.querySelector('.message-list-area').innerText`

**搜索后遍历聊天列表：**
```js
;(function(){
  var chatList = document.querySelector('.chatUserList');
  var items = chatList.querySelectorAll(':scope > *');
  var r = [];
  for(var i=0; i<items.length; i++){
    r.push({i:i, class: items[i].className, text: items[i].innerText.substring(0,80)});
  }
  return JSON.stringify(r);
})()
```

**进入聊天后滚到顶：**
```js
var wraps = document.querySelectorAll('.el-scrollbar__wrap');
wraps[3].scrollTo({top:0, behavior:'instant'});
```

**读取聊天消息（WeChatView v3 — 2026-05-26验证正确）：**
```js
;(function(){
  var msgs = document.querySelectorAll('.WeChatContentItems > div');
  var r = [];
  msgs.forEach(function(m){
    var n = m.querySelector('.chatNikeName');
    var c = m.querySelector('.chatItemsContentBox');
    if(n) r.push({
      name: n.innerText,
      content: (c ? c.innerText : '').substring(0, 200)
    });
  });
  return JSON.stringify(r);
})()
```
⚠️ `.WeChatContentItems > div`（带 `> div`）是正确选择器，`.message-item` / `.message-list-area` 是旧版/错误选择器
⚠️ 进入聊天后必须先 `wraps[3].scrollTo({top:0, behavior:'instant'})` 滚到顶再读，否则只读到可见区（约40条）
⚠️ 虚拟滚动重叠可能导致消息重复（读到40条中有部分重复），需注意去重

**wraps[3] 确认是聊天消息的虚拟滚动容器**，parentElement.className 不含特殊标识，但 scrollHeight 最大（~3331px）且 st>0 的通常就是它。进入聊天后必须先 `wraps[3].scrollTo({top:0, behavior:'instant'})` 滚到顶再读消息，否则只读到可见区（约40条）

**聊天列表项 class = `chatUserListItem`**，点击进入聊天

### Python过滤逻辑

```python
def stripGreeting(msg):
    msg = re.sub(r'^[A-Za-z0-9\u4e00-\u9fa5]{1,10}(总|小姐|经理|先生|老板|美女)[，,]', '', msg)
    msg = re.sub(r'\s*(Bin|Leon|Cannon|Daisy|Gavin|Mark|Alisa|Bruce|Jason|Tom|Kevin|Andy|Lucy|Amy|Tony|Black|White|Wong|Leo|Halen)\s*$', '', msg, flags=re.I)
    return msg.strip()

# 先做批量过滤，再决定是否进入聊天；不要把“今日命中”当成“必须逐个点开”
msg_count = {}
for c in customers:
    if c['name'] in skip_names: continue
    key = stripGreeting(c.get('content', ''))
    msg_count[key] = msg_count.get(key, 0) + 1

need_check = []
for c in customers:
    if c['name'] in skip_names: continue
    key = stripGreeting(c.get('content', ''))
    if msg_count[key] > 10:  # rc > 10 = 精准群发，严格跳过
        continue
    if not c.get('customer_replied') and not c.get('has_substantive_signal'):
        # 客户未回复/只有我方群发模板，不需要进聊天
        continue
    if c.get('customer_replied'):
        # 客户当天有回复：必须进聊天核实；列表摘要没型号不代表完整聊天无型号
        need_check.append(c)
        continue
    if msg_count[key] > 1 and not c.get('has_substantive_signal'):
        # 客户未回复且去称谓后重复问候，跳过
        continue
    need_check.append(c)
```

**批量过滤原则：先跳过群聊/内部号/回收统货商/精准群发/无回复模板；企业微信客户不要因 `wework.qpic.cn` 跳过，需照常进入核实，有具体型号需求则上传询盘但不打标签。只有客户有回复或摘要有型号、价格、需求、压价、问库存、问交期等实质信号，才进入逐个聊天确认。**

---

## Step 2：逐个进聊天确认（Batch模式）

> 过滤细则与本次纠正案例见 `references/filtering-and-confirmation-rules.md`。
> 2026-06-26 跨日延续报价、客户推库存有/无交流、标签新增失败处理案例见 `references/2026-06-26-chat-analysis-cases.md`。
> 2026-06-26 二轮复查 skip list、大小写标签、`ST`/`JST` 子串误判、上传数量整数要求见 `references/2026-06-26-second-pass-and-label-pitfalls.md`。
> 2026-06-29 per-account 标签库、VISHAY 新建、add-tag 弹窗缓存、passive-response fallback、未知数量按1补录见 `references/2026-06-29-vishay-label-and-passive-fallback.md`。
> 2026-06-30 账号分流企微、跨日未处理求购补录、Emily账号 `ST(72)` 标签、伪个人频道/回收广播判断见 `references/2026-06-30-routing-and-chat-cases.md`。
> 2026-07-01 我方推库存后客户“我推下”的上传判断、引用/图片缺型号时暂不上传、`Samsung`/`intel` 大小写标签、上传 TLS 超时后逐条重试见 `references/2026-07-01-chat-and-label-cases.md`。
> 2026-07-02 同一我方推料多客户分别上传、价格无优势仍记录、2/3包数量处理、缺品牌标签按账号创建、批量打标超时后先验证部分成功见 `references/2026-07-02-chat-label-cases.md`。
> 2026-07-02 Allen/Julia/Jane 账号扫描、Jane 标签库稀疏且打标不持久化、上传重试和最终报告写法见 `references/2026-07-02-allen-julia-jane-cases.md`。
> 2026-07-03 市场流通上传返回 403 时的处理、企业微信客户旧规则案例已被 2026-07-15 用户更正覆盖（现规则：企微有效需求可上传、不打标签）、Jane 类稀疏标签库、客户推库存记录案例见 `references/2026-07-03-permission-and-enterprise-cases.md`。
> 2026-07-06 `xx_cli` 登录态跨任务共享导致 403、同名客户打标需头像/备注安全匹配、客户发库存文件只记录不上传、已有标签验证即完成等案例见 `references/2026-07-06-cli-account-and-chat-cases.md`。
> 2026-07-06 Melo 同名 `@李经理` 标签定位、分页按头像匹配、创建 `YAGEO/国巨` 后重载验证、以及从本地 auth 文件只读当前 `employeeName` 的补充见 `references/2026-07-06-melo-same-name-label-and-cli-account.md`。
> 2026-07-07 Rinny CLI 上传权限、Jane“只上传不打标签”账号级覆盖、AutoSale 登录态过期检测、跨日延续询价和供货/广告/推库存判断案例见 `references/2026-07-07-rinny-jane-upload-only-and-chat-cases.md`。
> 2026-07-07 Jane 标签库缓存延迟、创建品牌标签要慢速等待、创建后重建添加标签弹窗、以及二轮/三轮 cutoff 复查案例见 `references/2026-07-07-jane-label-cache-and-multiround-review.md`。
> 2026-07-08 客户问国产替代/目标价/“有吗”的上传判断、优势库存请求不上传、频道伪私聊判断、标签刷新后再验已有标签、TLS 超时逐条重试案例见 `references/2026-07-08-chat-label-cases.md`。
> 2026-07-08 二轮复查 cutoff、Jane 可打标后的 `ADI/亚德诺` 慢缓存创建、数量范围按整数上限补录、以及 supplier/offer/回收信息跳过案例见 `references/2026-07-08-second-pass-jane-adi-and-supplier-cases.md`。
> 2026-07-09 泛品牌/库存询问无具体型号不上传、非文本/语音触发但可读内容无型号不猜、延续锁货只见数量无型号时标“缺型号待人工补充”、已上传询盘次日只跟进批次不重复上传等案例见 `references/2026-07-09-missing-model-and-generic-brand-cases.md`。
> 2026-07-13 多轮复查中图片/非文本缺可读型号时不上传、二轮重复追问仍标“需人工补型号”、客户推库存记录与内部群跳过案例见 `references/2026-07-13-multiround-image-missing-model-and-inventory-cases.md`。
> 2026-07-15 指定 9222 Chrome 连接、NO_PROXY 避免本机 CDP 被代理劫持、Jane 宇通 ISSI/CYPRESS 延续询盘、企业微信有效需求按用户更正应上传但不打标签等案例见 `references/2026-07-15-9222-cdp-and-chat-cases.md`。
> 2026-07-16 第三轮新版接口复查：`/scrm/wechat/wx/getWxInfoList` 获取账号 `wxId`、Chloe 苏州@陈总 Lattice 询盘上传+接口打标、图片缺型号不猜、我方向供应侧询价不上传等案例见 `references/2026-07-16-third-pass-api-scan-upload-label-cases.md`。

**⚠️ 用户明确要求：先集中把客户聊天看完，再统一去LabelMgmt打标签。不要看一个打一个。**

**🔴 账号级用户覆盖优先（如 Jane 只上传不打标）：** 如果用户在任务里对某个微信号给出特殊规则（例如“Jane 的微信号，只上传不打标签”），该覆盖优先于默认打标签流程。仍要扫描、核实、上传该账号的有效询盘；但不要进入 LabelMgmt 给该账号打标签。最终报告/企微需明确写出该账号按用户要求只上传不打标。

**🔴 执行规范（2026-06-25 修正）：** 扫描 JS 返回的是「今日命中」，不是全部都要点进去。先执行 Step 1 过滤：
- rc > 10 精准群发 → 严格跳过
- 去掉称谓后句子重复 >1 → 跳过
- 客户未回复/只有我方群发模板无实质回复 → 跳过
- 企业微信客户不再作为跳过条件：若头像 URL 含 `wework.qpic.cn`，照常核实和上传有效询盘，但后续不打标签。内部账号/群聊关键词/统货商/回收商 → 跳过
- **客户只要当天有回复，就进入聊天核实**；列表摘要没型号不代表完整聊天里没型号，不能因摘要无型号直接跳过

对过滤后剩余的「需要确认候选」，**每一个都必须**进入聊天：
1. **进入聊天**：搜索客户 → scrollIntoView → click → sleep 3
2. **先确认是否为群聊**：看 `message-list-area` 中是否有 3+ 个不同 chatNikeName。如果是群聊 → 跳过
3. **滚到顶**：用 `document.querySelector('.el-scrollbar__wrap')[3].scrollTo({top:0})` 或动态找到包裹聊天内容的 wrap 滚到顶
4. **读完整消息**：用 `document.querySelector('.message-list-area').innerText` 读取全部内容
5. **判断当天有无型号**：只看当天日期戳后的消息中是否有具体型号
6. **绝对禁止**：
   - 凭扫描阶段的 `text.substring(0,180)` 列表摘要就断言“无型号”；摘要只能用于过滤“无回复模板”和挑出需要确认候选
   - 把客户未回复的纯群发模板逐个点开浪费时间；这类按过滤规则跳过
   - 对通过过滤的候选不进聊天就判断
   只有以下情况可以跳过进聊天：
   - ✅ 群聊确认（3+不同 chatNikeName）或群聊关键词明显命中
   - ✅ 内部账号（企业微信客户不能因企微身份跳过；有回复/型号信号必须进聊天核实，确认有效后上传但不打标签）
   - ✅ 统货商/回收商（已贴标签或消息含关键词）
   - ✅ 客户未回复/只有我方群发模板/去称谓后重复问候
   - ✅ 同一客户同一天只跟进同一条旧型号（如昨天上传过的型号）
7. **记录证据**：每个确认过的客户，在最终报告中标 ✅（已进聊天确认）或自动跳过理由

进入聊天后**必须滚到顶**读完整历史，逐条判断。

**标签规则：**
| 情况 | 标签 |
|------|------|
| 新客户刚加好友 | 新客户 |
| 第一次发需求 | 一次询盘 |
| 多次发需求（多轮对话） | 多次询盘 |
| 我们发出含金额的报价单 | 报价 |
| 之前合作过 | 成交 |
| 多次合作 | 复购 |
| 打包回收料号 | 统货商 |
| 固定品牌备货 | 渠道商 |
| 工厂/现货客户 | 现货商 |
| 海外市场 | 外贸商 |
| 客户提到具体品牌 | 打该品牌标签（TI/ST/ADI/NXP等，**英文格式**） |
| 客户提到具体品类 | 打该品类标签（MCU/MOS/IGBT/FPGA/DDR等） |

---

## Step 3：进入LabelMgmt页面

🔴 **Step 3 检查点（必做，漏一步全部白做）：**

1. `agent-browser --auto-connect open` → https://autosale.3amao.com/home/personal-workbench/labels
2. **注入CSS清遮罩**（agent-browser eval 中创建 #hermes-overlay-shield style 元素）
3. **批量创建不存在的品牌标签**（BOSCH/WINBOND/TDK等）— 先在全量标签列表确认哪些不存在，一次性全部新建完，避免后续打标时 dialog.remove() 破坏页面状态。**判定不存在前必须搜大小写/前缀/中文变体**（如 `INFINEON` 搜不到时继续搜 `infineon`/`infi`/`英飞凌`），不要因大小写敏感误建重复标签。详见 `references/2026-06-26-labelmgmt-case-sensitive-labels.md`。
4. **切换目标微信号** — 🔴 navigate/刷新页面后账号会重置！必须重新切！
   - 用 `findIndex('Mige')` / `findIndex('Cleo')` / `findIndex('Emily')` 动态定位
   - scrollIntoView({block:'center'}) → 等300ms → click → 等3秒 → 验证 `className === 'check'`
   - ⚠️ 2026-06-11 教训：多次忘记切账号就直接打标签，所有操作打在错误账号上。**每切一次账号都必须验证 class=check！**
4. 点「全部好友」加载客户列表
5. 点「刷新标签数据」→ 等3秒

---

## Step 4：搜索客户

**⚠️ 搜下一个客户前，必须先清空搜索框！** 搜索框残留着上一个客户的搜索关键词，不清空直接搜新客户可能混着旧结果或搜不准。

**⚠️ 同名客户必须安全匹配，不确定就跳过**：如 Melo 账号多个 `@李经理`，不能直接给搜索第一页或同名第一行打标签。先在 WeChatView 读取目标聊天行的头像 URL 片段和唯一摘要；LabelMgmt 搜同名后逐页按头像匹配，找到后记录完整唯一昵称（如 `Lizhang @李经理`），后续验证优先搜唯一昵称。头像/唯一昵称匹配不到时不要打标签，避免误打；用户中途明确“跳过某微信/账号”时立即停止该对象。

```js
// 清空搜索框
var inp = document.querySelector('input[placeholder="请输入昵称搜索"]');
if(inp){
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, '');
  inp.dispatchEvent(new Event('input', {bubbles:true}));
}
```
等0.5秒后再搜索。  

1. 用JS在搜索框输入客户完整备注名（用setter绕过Vue绑定）
2. 等2秒让搜索结果渲染

**搜索客户代码：**
```js
;(function(){
  var inp = document.querySelector('input[placeholder="请输入昵称搜索"]');
  inp.value = '客户完整备注名';
  inp.dispatchEvent(new Event('input', {bubbles:true}));
  return 'searched: ' + inp.value;
})()
```

---

## Step 5：点「添加标签」按钮

1. **先验证现有标签**：在`TABLE[3]`行中读取**完整**"已贴标签"列，确认目标标签不在其中
   - ⚠️ **重要**：`TABLE[3]` 每行标签很多，用 `textContent` 完整读取整行，**不要截断**
   - 验证方式：直接 `rows[i].textContent.includes('目标标签名')`，不截断
2. 找到行内 `button` 元素并点击
3. 等3秒
4. 验证`.el-dialog`弹窗是否出现

**LabelMgmt 搜索客户（打标签前必做）：**
```js
;(function(){
  var s = document.querySelector('input[placeholder="请输入昵称搜索"]');
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(s, '客户完整备注名');
  s.dispatchEvent(new Event('input', {bubbles:true}));
  return 'searched: ' + s.value;
})()
// 等2秒
;(function(){
  var tables = document.querySelectorAll('table');
  var rows = tables[3].querySelectorAll('tbody tr');
  return 'tables: ' + tables.length + ' rows: ' + rows.length;
})()
```
⚠️ LabelMgmt 和 WeChatView 的搜索框 placeholder 不同，不能混淆

**LabelMgmt 点打标按钮（TABLE[3] 行中）：**

⚠️ **FriendLabelAddButton 点击方法：只用 `dispatchEvent(MouseEvent)` + `.click()`，不用 CDP `Input.dispatchMouseEvent`**

```js
// ✅ 正确：在 Runtime.evaluate 中用 dispatchEvent(MouseEvent) + .click()
;(function(){
  var tables = document.querySelectorAll('table');
  var rows = tables[3].querySelectorAll('tr');
  var targetRow = Array.from(rows).find(function(r){ return r.textContent.indexOf('客户名') !== -1; });
  var btn = targetRow.querySelector('.FriendLabelAddButton');
  btn.dispatchEvent(new MouseEvent('mousedown', {bubbles:true, cancelable:true, view:window}));
  btn.dispatchEvent(new MouseEvent('mouseup', {bubbles:true, cancelable:true, view:window}));
  btn.click();
  return 'clicked';
})()
```

❌ **不要用 CDP `Input.dispatchMouseEvent`！** 虽然 WeChatView 的聊天列表切换需要 CDP 坐标点击才能生效，但 LabelMgmt 的 `FriendLabelAddButton` 不同——`Input.dispatchMouseEvent` 经常触发套餐弹窗或完全不生效。正确方式是在页面内用 `dispatchEvent(new MouseEvent(...))` + `.click()`。

⚠️ TABLE[3] 只有一行时直接用 `tables[3].querySelector('tbody tr')`，多行时用 find 遍历

**弹窗中勾选标签：**
```js
;(function(){
  var dialog = document.querySelector('.el-dialog');
  var rows = dialog.querySelectorAll('table')[1].querySelectorAll('tbody tr');
  for(var i=0;i<rows.length;i++){
    if(rows[i].innerText.includes('目标标签名')){
      rows[i].querySelector('.el-checkbox__input').click();  // ⚠️ 是 .el-checkbox__input，不是 .el-checkbox__original
      break;
    }
  }
  var btns = dialog.querySelectorAll('button');
  for(var i=0;i<btns.length;i++){
    if(btns[i].innerText.trim() === '确定'){ btns[i].click(); break; }
  }
})()
```

**验证弹窗是否打开：**
```js
;(function(){
  var dialog = document.querySelector('.el-dialog');
  return dialog ? 'open: ' + dialog.textContent.substring(0,100) : 'closed';
})()
```

---

## Step 6：弹窗勾选标签

1. **过滤标签**：用setter在弹窗输入框填标签名 → 等1秒
2. filter结果在`table[1]`（不是table[0]！）
3. 检查目标标签行 `is-checked`：
   - true → 直接点确定
   - false → 点击 `.el-checkbox__original` → 点确定
4. **⚠️ 打标签前先验证现有标签**：
搜索客户后，先读 `TABLE[3]` 行中 `已贴标签` 列，确认目标标签不在其中再操作。
如果标签已存在（如"现货嘉联电子"已有"多次询盘"），直接跳过不打。

**⚠️ 弹窗中 checkbox 点击方式**：
直接 click `.el-checkbox__original`（不是 label，不是 span）

**⚠️ 弹窗过滤结果定位**：
过滤后用 `textContent.includes('标签名')` 遍历查找行，不用固定索引。

**⚠️ 多弹窗 targeting（必须用:last-child取最新弹窗）：**
```js
// ✅ 正确：取最后一个弹窗（当前活跃的）
var dialogs = document.querySelectorAll('.el-dialog');
var dialog = dialogs[dialogs.length - 1];

// ❌ 错误：document.querySelector('.el-dialog') 在多弹窗时返回第一个，不一定是活跃的
var dialog = document.querySelector('.el-dialog');
```

**⚠️ 任何弹窗状态变化后（关闭/新建/确定），都要重新获取 dialog 引用：**
- 创建新标签关闭"新增标签"弹窗后
- 点击确定关闭"添加标签"弹窗后
- 都必须重新 query `.el-dialog` 再操作

**弹窗过滤标签（多弹窗安全写法）：**
```js
;(function(){
  var dialogs = document.querySelectorAll('.el-dialog');
  var dialog = dialogs[dialogs.length - 1];  // 取最新弹窗
  var inp = dialog.querySelector('.el-input__inner');
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, '目标标签');
  inp.dispatchEvent(new Event('input', {bubbles:true}));
  return 'filtered: ' + inp.value;
})()
```

**Step 5.2：在 table[1] 的 tbody tr 中找到标签行并勾选**

```js
;(function(){
  var dialog = document.querySelector('.el-dialog');
  var tables = dialog.querySelectorAll('table');
  var rows = tables[1].querySelectorAll('tbody tr');
  for(var i=0; i<rows.length; i++){
    var text = rows[i].textContent.replace(/\s+/g,' ').trim();
    if(text.indexOf('目标标签名') !== -1){
      var cb = rows[i].querySelector('.el-checkbox__input');  // ⚠️ 是 .el-checkbox__input 不是 .el-checkbox__original
      if(cb && cb.className.indexOf('is-checked') !== -1) return '已有标签跳过 row['+i+']';
    }
  }
  return '标签行 not found';
})()
```

⚠️ **filter 结果为空 ≠ 标签不存在！** Vue 过滤器可能未匹配，先 clear filter 再全量扫描：
1. 清空 filter 输入框 → 等1秒 → 检查 table[1] 总行数
2. 如果 total rows > 0 但 filter 结果空，说明标签存在但名称未匹配
3. 全量扫描所有 rows 确认标签是否真的不存在

**filter 结果为空的处理流程：**
```js
// 先 clear filter 扫描全部
var inp = dialog.querySelector('.el-input__inner');
var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
setter.call(inp, '');
inp.dispatchEvent(new Event('input', {bubbles:true}));
// 等1秒
// 全量扫描 rows
for(var i=0;i<rows.length;i++){
  if(rows[i].textContent.indexOf('目标标签名')!==-1) return 'found at row '+i;
}
return '标签真的不存在，需要新建';
```

**点确定：**
```js
;(function(){
  var dialogs = document.querySelectorAll('.el-dialog');
  var dialog = dialogs[dialogs.length - 1];  // 取最新弹窗
  var btns = dialog.querySelectorAll('button');
  var ok = Array.from(btns).find(function(b){ return b.textContent.trim() === '确定'; });
  if (!ok) return '确定 button not found';
  ok.click();
  return 'clicked 确定';
})()
```

---

## Step 7：点确定后等6秒

（让后端完成持久化，5秒不够）

---

## Step 8：刷新 + 验证

1. 点「刷新标签数据」按钮
2. 等3秒
3. 重新搜索客户，验证标签出现在列表中

**刷新标签数据按钮：**
```js
;(function(){
  var btns = Array.from(document.querySelectorAll('button'));
  var target = btns.find(function(b){ return b.textContent.trim() === '刷新标签数据'; });
  if (target) { target.click(); return 'refreshed'; }
  return '刷新标签数据 button not found';
})()
```

**重新搜索验证：**
```js
;(function(){
  var inp = document.querySelector('input[placeholder="请输入昵称搜索"]');
  inp.value = '客户完整备注名';
  inp.dispatchEvent(new Event('input', {bubbles:true}));
  return 'searched';
})()
// 等2秒
;(function(){
  var tables = document.querySelectorAll('table');
  var custTable = tables[3];
  var rows = custTable.querySelectorAll('tbody tr');
  for (var i = 0; i < rows.length; i++) {
    // ⚠️ 用完整textContent，不截断，避免漏看靠后的标签
    if (rows[i].textContent.includes('客户完整备注名')) {
      return rows[i].textContent;  // 完整读取
    }
  }
  return 'not found';
})()
```

---

## Step 9：标签不存在时新建

1. 关闭弹窗（同时移除overlay遮罩）
2. 点「新增标签」按钮
3. 输入新标签名（用setter）
4. 点确定 → **慢一点，至少等8-10秒**（用户纠正：创建标签有缓存，太快刷新会看不到/误判失败）
5. 点「刷新标签数据」→ 等5秒；如果没出现，不要马上重复创建，先完整重载 LabelMgmt → 重切目标账号 → 再刷新标签数据
6. 重新搜索客户，再次打标签

**同时移除overlay（防止残留遮罩）：**
```js
;(function(){
  var overlays = document.querySelectorAll('.el-overlay');
  Array.from(overlays).forEach(function(el){
    var rect = el.getBoundingClientRect();
    if (rect.width > 50 && rect.height > 50) el.remove();
  });
  return 'overlays cleaned';
})()
```

**点「新增标签」按钮：**
```js
;(function(){
  var btns = Array.from(document.querySelectorAll('button'));
  var target = btns.find(function(b){ return b.textContent.trim() === '新增标签'; });
  if (target) { target.click(); return 'ok'; }
  return 'not found';
})()
```

**输入新标签名（setter绕过Vue）：**
```js
;(function(){
  var dialogs = document.querySelectorAll('.el-dialog');
  var dialog = dialogs[dialogs.length - 1];
  var inp = dialog.querySelector('input');
  var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(inp, 'FPGA');
  inp.dispatchEvent(new Event('input', {bubbles:true}));
  inp.dispatchEvent(new Event('change', {bubbles:true}));
  return 'value: ' + inp.value;
})()
```

**⚠️ Vue filter 异步渲染 — 批量勾选多条标签的正确方式：**

filter 后 Vue 需要时间（~1秒）重新渲染 DOM。在同一 Runtime.evaluate 调用中连续 filter → check → filter → check，第二次 check 看到的是旧 DOM。

✅ 正确：用 `setTimeout(fn, 1000)` 嵌套延迟勾选（参考 `references/labelmgmt-pitfalls.md` 中的 "async-filter" 章节，以及 `references/batch-tagging-chain.md` 中的链式 setTimeout 完整示例）。
❌ 错误：在同一 JS 调用中两次 setter 后立即 querySelectorAll，第二次看到的是第一次 filter 的残留 DOM。

**⚠️ 标签不存在先创建，别硬打：**

filter 返回 0 rows 且 clear filter 全量扫描也找不到 → 标签真的不存在。立即走 Step 9 创建标签（关闭弹窗 → 新增标签 → input → 确定 → 等5秒 → 刷新 → 重新搜索打标签）。不要反复 filter 同一个不存在的标签名。

**🔴 建品牌标签前必查标准全称变体（2026-06-22 教训）：**
品牌标签在系统里存的是**标准英文全称 + 中文**（如 `SILICON LABS/芯科`、`ROCKCHIP/瑞芯微`），不是简写。建之前先用**部分关键词模糊搜**确认有没有现成的标准标签：
- 例：Si8641 是 Silicon Labs 的料，filter 精确 `SILABS` → 0 rows，但 filter 模糊 `SI` → 列表里有 `SILICON LABS/芯科`（7）。**应该勾这个，不要建 SILABS！**
- 2026-06-22 实际踩坑：没先模糊搜就建了多余的空 `SILABS` 标签，正确标签其实是已存在的 `SILICON LABS/芯科`。
- 常见映射：SILABS→`SILICON LABS`、RV/RK系列→`ROCKCHIP/瑞芯微`、瑞芯微=ROCKCHIP。建标签前先 filter 品牌词头 2-3 字母看全量候选。

**🔴 标签不存在时关弹窗：用「取消」按钮，不要 navigate（2026-06-22 教训）：**
当前「添加标签」弹窗还正常打开着、只是发现标签不存在需要新建时——点弹窗的**「取消」按钮**关闭（保 Vue 状态、保微信号选择），然后直接点「新增标签」。**不要用 browser_navigate 刷新页面**，那会把微信号重置回默认，得重新切账号。只有 `dialog.remove()` 已经破坏了 Vue 状态、按钮失灵时才用 navigate。

**🔴 新建的标签当轮弹窗可能刷不出来（2026-06-22）：**
刚 `新增标签` 创建的标签，回到客户「添加标签」弹窗 filter 时可能仍是 0 rows（弹窗标签列表用的是页面加载时的缓存）。表现：链式打标里这个新标签静默跳过。解决：创建后 `browser_navigate` 重载页面（账号会重置，需重新切）或多刷新几次「刷新标签数据」让弹窗标签源更新。**所以更优做法是优先用已有标准标签（见上一条），避免建新标签。**
创建完新标签并点确定后，"添加标签"弹窗的搜索input reference会失效（指向错误位置），需要完整重建弹窗状态：
1. 关闭所有弹窗（`dialog.remove()` + overlay清理）
2. 等2秒
3. 重新搜索客户（setter + input）
4. 重新点「添加标签」按钮
5. 在全新的弹窗中重新filter标签 → 勾选 → 确定
6. 等6秒 → 刷新验证

---

## Step 10：webhook通知

任务完成后 POST 到企微webhook，发送完成报告。

```bash
curl -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=b9dba4bc-f1ab-4a40-b279-cf2878ce5b48" \
  -H "Content-Type: application/json" \
  -d '{"msgtype":"markdown","markdown":{"content":"## 🤖 微信打标签+询盘上传完成\n\n**日期：** 2026-06-16\n**账号：** Cleo / Emily / Mige\n\n---\n\n### 打标签\n| 账号 | 客户 | 标签 | 状态 |\n|------|------|------|------|\n| Mige | join | ST+TI+多次询盘 | ✅ |\n\n### 微信询盘上传明细\n| 账号 | 客户 | 型号 | 品牌 | 数量 | 批次 | 价格 | 意向 | group |\n|------|------|------|------|------|------|------|------|-------|\n| Mige | join | STM32F405RGT6 | ST | 10k | 25+/26+ | 17.4含税 | 询价(无货) | 39726 |\n| Mige | join | INA139NA/3K | TI | 20k | 25+/26+ | 1.3含税 | 询价(无货) | 39726 |\n| Mige | join | STM32H743VIT6 | ST | 5包 | 25+/26+ | 34未税 | 询价(无货) | 39726 |\n\n---\n\n> 由 AI 自动完成" }}'
```

⚠️ **微信询盘上传推送必须详细**：每条型号都要列出 型号/品牌/数量/批次/价格/意向/group，不能只写一行概括。

⚠️ **最终企微推送要包含客户聊天分析结果**（2026-06-25 教训）：不仅列上传明细，还要按账号列出已核实客户的聊天结论（如：客户主动求购/无具体型号/对方推库存/群聊跳过/纯寒暄）。如果内容超过企微 markdown 4096 字限制，默认**不拆分**，而是在 4096 字内压缩成一条，保留：上传明细、打标验证、客户推库存记录、各账号关键客户聊天分析、最终结论。只有用户明确要求拆分时才拆分推送。

⚠️ **客户推库存记录必须进企微，但仅限双方有交流**（2026-06-25 新增）：客户给我们发库存/到货/清库存/问收价时，即使不上传询盘，也要在最终企微单独列出「客户推库存记录」；但前提是双方当天有交流/客户当天有实质回复。纯群发库存广告、客户未互动、群聊库存信息不记录也不推送。格式建议：账号｜客户｜型号/品牌｜数量｜批次｜价格｜备注。型号太多时按最大限制摘要关键型号，不要完全省略。

## 🔴 执行原则（2026-06-24 用户强制要求）

**一步到位原则**：扫描 → 分析 → 打标签 → 询盘上传 → 验证 → 企微推送，**一口气跑完全流程，不在上传前等用户核对**。用户明确要求「上传也不需要跟我确认，直接一口气跑完整个流程」。

**🔴 上传判断规则（按发起方分流）：**
- ✅ **客户主动求购（有具体型号）** → `internal-active-upload --filiale 2`（即使我们回复无货/已出完，也要上传；意向写“询价(无货)”）
- ✅ **我们主动发料号 + 客户有意向购买** → `internal-passive-response`（客户回复了具体价格数字）
- ⚠️ **我们推销 + 客户问价/问交期但没给价格** → `internal-active-upload --filiale 2`（有兴趣但无具体报价）
- ❌ **纯闲聊/无具体型号/贷款推销等无关内容** → 不上传
- ❌ **引用/图片/上一条不可读导致没有具体型号文本** → 不上传、不猜型号；在最终企微注明“需人工补型号后再处理”（例如客户只说“这个有货吗/什么批次/整包吗”，但可读聊天里没有型号）
- 📝 **客户/同行给我们推库存、到货清单、清库存、问有没有人收、优势出货** → 不上传询盘、不打询盘标签；仅当双方当天有交流/客户有实质回复时，记录为「客户推库存记录」并最终企微单独推送；纯群发库存广告、客户未互动、群聊库存信息不记录

判断依据：**当天出现具体型号后，先判断发起方和语义**：客户主动发型号问价/问库存/找货=上传；我们推型号且客户明确购买/给价=上传；对方发型号是在推库存/清货/问我们有没有人收=不上传；只有泛需求无具体型号=不上传。

🔴 **只看「当天」消息有无型号；但延续报价线程例外**（2026-06-22/26 教训）：客户当天可能只聊价格/批次/现货/原盒（如"现在什么价格""你们现货是吗""啥批次的"），但当天没出现具体型号——历史聊天里的型号通常不算。**例外：如果昨天/更早客户已发具体型号，今天双方继续围绕同一型号报价、压价、问交期/批次/库存，或我方今天报价中明确带出同一型号，则算今日有效延续询盘，要上传/记录。**判断时在最终分析里写清「延续某型号报价/交期」。

🔴 **收货商/统货商/对方向我们推库存 不上传；有交流才记录**：名字含「收购」或消息含「高价找/高价收/优势出货/刚到货…价格优势/清库存/有没有人要/什么价格收」=对方在向我们推销库存或求收货，不是客户求购也不是我们卖给客户 → **不上传、不打询盘标签**。只有在**双方当天有交流/客户当天有实质回复**时，才记录到「客户推库存记录」并在最终企微推送；纯群发库存广告、客户未互动、群聊库存信息不记录。记录字段尽量包括：账号、客户、型号、品牌、数量、批次、价格、货地/货况、备注（如“对方推库存/清库存/问市场收价”）。如型号很多，企微按最大限制摘要列关键型号。

🔴 **即使当天出现一长串具体型号，也要先判断是谁在推**（2026-06-23 补充）：
- 对方发「这些看看有需求没 / 这些料有没需求 / 有兴趣要吗 / 刚到货价格优势」+ 一串型号 → 这是**对方向我们推库存**，不是客户向我们买 → **不上传、不打询盘标签**
- 我们发「这颗有兴趣要吗」而客户当天没回复 → **不上传**
- 只有**客户主动发型号并问价/问库存/要货**，或**我们先推型号后客户明确表达购买意向**，才进入上传判断
- 例：`芯浩@许总` 6/23 发大量 TI 型号并说「这些看看有需求没」→ 跳过；`六胜世纪@陈总` 当天只有我方推 `K4B2G1646F-BYMA`、客户未回 → 跳过。

**🔴 命令选择（按谁先发起）：**
| 场景 | 命令 | filiale |
|------|------|---------|
| 客户主动发需求 | `internal-active-upload` | **2**（市场流通） |
| 我们推销+客户回复具体价格 | `internal-passive-response` | — |

- 🔴 **xx_cli 上传数量必须是正整数**：客户说“10包/几包/一包”等包装单位时，`internal-active-upload --item` 的数量字段只能填数字（如 `STM32F103C8T6:10:ST`），不要写 `10包`，否则报 `数量必须为正整数`。在最终企微保留原始话术（如“原始需求：10包”）。客户没有提供数量但有明确型号/问价/问库存时，用数量 `1` 占位上传，并在最终企微注明“无数量，按1补录”。

- 🔴 **xx_cli 上传前先验证当前登录账号/权限（2026-07-06；2026-07-16 补充）**：`xx_cli` 登录态是 macOS 用户级全局共享，其他 Hermes 任务或终端重新登录会影响本流程。执行 `internal-active-upload --filiale 2` 前，优先用当前版本可用的只读/列表命令做小探针；若该版本没有列表子命令，则先看 `xx_cli price internal-active-upload --help` 确认参数，再执行真实上传并以返回/错误为准。若上传返回 `403 无市场流通操作权限`，说明当前 CLI 账号不是市场流通可上传账号。需要回答“当前 CLI 账号是谁”时，可只读 `/Users/xianxin/Library/Application Support/xianxin-erp/auth.json` 的 `employeeName`/`exceedTime`，不要输出 `jwt`。此时**不要改用 BOM/内部错误分组**，把有效候选列为“待补传”，并在企微说明需切回有市场流通上传权限的 CLI 账号。

- 🔴 **passive-response 失败时的 fallback**：我们推料后客户给目标价时优先 `internal-passive-response`。如果返回 `code 510` / `1周内未找到型号 ... 的询价记录`，说明系统无法挂到近期询价记录；不要假装 passive 成功，改用 `internal-active-upload` 补录，并在最终报告说明“passive 找不到记录，已 active 补录”。

⚠️ filiale 统一 2（市场流通）。区分命令的唯一依据：**谁先发起**。客户先问=active-upload，我们先推+客户回价格=passive-response。

**🔴 internal-passive-response 正确参数格式（2026-06-24 踩坑）：**
```bash
xx_cli price internal-passive-response --model <型号> --company <公司名> --price <价格> --money 5 --weixin xianxin50 --format json
```
- ⚠️ 这个命令**不接受 `--name` 参数**！联系人信息自动从询价记录中获取。
- `--money 5` = 人民币（不传可能默认其他货币）。
- 输出的是回复的询价记录数量（`count`），不是 group ID。

详见 `references/upload-command-selection.md`（含真实案例和易混淆场景）。

---

## 黑屏遮罩清理

**防御性注入CSS（彻底免疫）：**
```js
;(function(){
  if(document.querySelector('#hermes-overlay-shield')) return 'already injected';
  var style = document.createElement('style');
  style.id = 'hermes-overlay-shield';
  style.textContent = '.el-overlay { pointer-events: none !important; }';
  document.head.appendChild(style);
  return 'CSS injected — overlay点击被屏蔽';
})()
```

**清除已存在的block遮罩：**
```js
;(function(){
  var blockers = document.querySelectorAll('.el-overlay');
  var removed = [];
  blockers.forEach(function(el){
    var s = window.getComputedStyle(el);
    if(s.display === 'block' && s.pointerEvents === 'auto'){
      el.remove(); removed.push(el.className);
    }
  });
  return removed.length > 0 ? '移除遮罩: ' + removed.join(', ') : '无遮罩';
})()
```

---

## 页面结构

### LabelMgmt 页面 TABLE 索引
| TABLE | 内容 |
|-------|------|
| TABLE[0] | 占位空行（表头） |
| TABLE[1] | 左侧标签列表（标签树）或弹窗内标签过滤结果 |
| TABLE[2] | 占位空行（表头但rows=0） |
| TABLE[3] | 右侧好友列表（**搜索结果用这个**） |

**TABLE[1] 在两个不同上下文中含义不同：**
- **左侧标签树**（sidebar，页面加载后默认显示）：TABLE[1] 含全部323个标签，索引固定
- **弹窗内过滤后**：dialog 内也有 table，dialog.querySelectorAll('table')[1] 是弹窗内的标签过滤结果tbody

**⚠️ 不要混淆**：在 LabelMgmt 主页面 querySelectorAll('table') 获取的是左侧标签树 TABLE[1]，而在弹窗中 querySelectorAll('table')[1] 是弹窗的标签过滤结果。进入弹窗后必须用 `dialog.querySelectorAll('table')[1]` 而不是 document 级别的

**弹窗中标签行索引（过滤后动态，不能用固定索引）：** 过滤"一次询盘"时出现在 row18（一次询盘12），row306 是 row249 附近（统货商130）。必须用 `textContent.includes('标签名')` 遍历查找，不能用固定 row index

### 标签树索引（左侧边栏，非弹窗）
| 标签名 | idx |
|--------|-----|
| 现货商 | 30 |
| 多次询盘 | 15 |
| 一次询盘 | 16 |
| 统货商 | 29 |
| 渠道商 | 32 |
| 复购 | 约270 |
| 复购(45) | 约270 |

⚠️ **重要区分**：
- **左侧标签树**（sidebar）有固定索引，用于 TABLE[1] 渲染全量标签列表
- **弹窗过滤结果**的索引是动态的（随过滤关键字变化），不能用固定 idx
- 弹窗中用 `dialog.querySelectorAll('table')[1]` 获取过滤结果tbody，再用 `textContent.includes('标签名')` 定位行
- 示例：过滤"渠道商"时出现在索引36（非32），必须遍历查找

---

## 关键警告汇总

0. **⚠️ 扫描必须含日期过滤**：2026-06-15 对 Emily/Mige 第一次扫描没加日期条件，漏掉今日客户。扫描 JS 的 `text.indexOf('6/15')` 是强制的，不能先扫全量再手工筛。
1. **⚠️ browser_console 默认在 Chrome 新标签页执行，不在 AutoSale 页面！** 当 AutoSale 和 Chrome 新标签页在不同 tab 时，`browser_console` 的 JS 在新标签页的 DOM 中运行，返回空结果。正确做法：先用 `browser_cdp(method='Target.getTargets')` 找到 title 为 "AutoSale三销冠3.0" 的 targetId，后续所有 JS 都通过 `browser_cdp(method='Runtime.evaluate', target_id=...)` 执行。这是 2026-06-11 发现的环境陷阱，症状为所有 DOM 查询返回空或无结果。
1. **navigate后账号状态重置** → 必须重新切WeChatListItems验证className==='check'
- **打完标签必须等6秒再刷新**（不是5秒）
- **等8秒后再点"刷新标签数据"**（不是6秒）；如果等10秒后dialog仍然存在，说明后端卡住了，需要 `browser_navigate` 到 LabelMgmt URL 重新加载页面（不要尝试Esc关闭dialog，Esc无效）
3. **TABLE[3]的添加标签按钮synthetic事件无效** → 用FriendLabelAddButton+dispatchEvent
4. **overlay遮罩用getBoundingClientRect判断大小再remove**
5. **filter结果在table[1]不是table[0]**
6. **LabelMgmt搜索支持部分匹配**，无需完整备注名（如"金宏源"可搜到"金宏源-@黄小姐"，"驰芯世纪"可搜到"S驰芯世纪@王总"）；WeChatView搜索同理，部分名称搜不到时可缩短关键词
7. **直接点击不在可视区域内的账号** → UI状态变但实际没切换 → 必须先scrollIntoView
8. **聊天列表项 class 是 `chatUserListItem`**（不是 `topItem.chatUserListItem`）
9. **聊天消息容器 class 是 `message-list-area`**（不是 `.WeChatContentItems`）
10. **⚠️ 用户明确要求：先看完所有客户聊天，再统一去LabelMgmt打标签。不要看一个打一个。**
11. **⚠️ TABLE[3]每行标签很多，验证已有标签时必须完整读取textContent，不要截断**（.substring(0,N) 会把靠后的标签切掉，导致重复打标签）
12. **⚠️ 多弹窗同时存在时，必须用 `dialogs[dialogs.length - 1]` 定位当前/最新弹窗**：`document.querySelector('.el-dialog')` 返回DOM中第一个弹窗，不一定是当前活跃的。当"新增标签"和"添加标签"弹窗共存时，必须用:last-child或length-1取最新弹窗
13. **⚠️ 新建标签后弹窗搜索失效**：创建完新标签并关闭"新增标签"弹窗后，原"添加标签"弹窗的搜索input reference会指向错误位置，filter结果不正确（TABLE[1]仍显示全量59行）。处理方式：关闭所有弹窗 → 等2秒 → 重新搜索客户 → 重新点添加标签 → 在新弹窗中重新filter
14. **⚠️ FriendLabelAddButton点击后overlay遮挡**：点击后有时会出现 `.el-overlay display:block; pointer-events:auto` 的遮罩挡住弹窗。点击按钮前先执行清理：`var ov = document.querySelector('.el-overlay'); if(ov) ov.remove();`
15. **⚠️ `dialog.remove()` 破坏 Vue 状态**（2026-06-15）：用 `dialog.remove()` 强行关闭弹窗后，Vue 组件状态残留异常，后续 `FriendLabelAddButton` `dispatchEvent(MouseEvent)+.click()` 返回 "clicked" 但 `.el-dialog` 不存在。**唯一修复：`browser_navigate` 完整重载 LabelMgmt 页面。不要在当前脏页面继续操作。**

---

## 遇到卡点时的处理原则

详见 `references/labelmgmt-pitfalls.md`（弹窗坑汇总）。

1. 注入CSS清遮罩（防御性清除 + 移除已存在的block遮罩）
2. 刷新浏览器页面，使页面干净重新执行；**刷新/重新 open LabelMgmt 后必须重新切目标微信号并验证 `className === 'check'`**，不能继续沿用刷新前的账号状态
3. 重复2次仍无法解决 → 暂停等人工

**常见卡点解决方案：**
- **wraps[3] 不是聊天消息容器**：先执行 wraps 索引确认脚本，看 sh最大的那个（通常sh>3000且st>0）才是聊天消息虚拟滚动
- **搜索客户搜不到**：尝试缩短关键词（去掉手机号/日期/@后缀），LabelMgmt支持部分匹配
- **TABLE[3] 没有数据行**：搜索后等2秒让结果渲染，再查 tables[3].querySelectorAll('tbody tr')
- **弹窗确定后没反应**：等6秒再刷新（不是5秒），后端持久化需要时间。⚠️ **缓存延迟可能长达10秒以上**（2026-06-11实测：DDR/MICROCHIP 打了3次刷新都没出来，实际已成功写入，只是等10秒后才显示）。验证时看不到新标签别急着重打——多刷新两次或等10秒以上再验证。
- **弹窗打开但标题是"给好友添加标签"（套餐弹窗）或标签"添加标签"按钮点击后无弹窗**：正确弹窗标题为"给XXX添加标签"含客户名。套餐弹窗 table 的 tbody 为空（0 rows），filter 无效。处理：`dialog.remove()` 关闭 → 清理 overlay → 等2秒 → 重新点「添加标签」按钮。**⚠️ 如果 `dialog.remove()` 后「添加标签」按钮仍然不弹窗（返回 clicked 但 dialog 不存在），说明页面状态已破坏，立即 `browser_navigate` 重载 LabelMgmt。**
- **⚠️ `dialog.remove()` 后按钮失灵**：强行 remove 弹窗可能破坏 Vue 组件状态，后续点「添加标签」返回 clicked 但不弹窗 → `browser_navigate` 重载页面。不要在当前脏页面反复操作。

---

## JS代码规范

```js
// ✅ 正确：IIFE + return
;(function(){
  var x = document.querySelector('.foo');
  return x ? x.innerText : 'not found';
})()

// ❌ 错误：console.log不被捕获
;var x = document.querySelector('.foo'); console.log(x);
```

---

## 企微 webhook

### AutoSale 结果推送路由（按微信号分机器人）

以后 AutoSale 打标签/询盘上传任务结果不要再统一推旧机器人；按本次涉及账号分组推送：

| 微信号 | webhook |
|---|---|
| Susan / Cleo | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=30ba07fa-d0ea-41ff-bbab-da5ba7b3a69e` |
| May / Emily | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ec9a764d-ec4c-492d-8cab-20007d2c3511` |
| Rinny / Mige | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=4437e5cd-f9f7-46a2-8708-5e65929933d4` |
| Melo / Lydia / Allen / Julia / Jane / Chloe | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=cbadd1c8-dcb3-484f-abe1-23ef352c31f3` |

执行规则：
- 任务结果按涉及微信号拆到对应机器人；同一个机器人下的账号可合并一条推送。
- 如果任务同时包含未在上表的微信号，先不要默认发旧机器人；需要问用户或使用当次明确指定的机器人。
- 离线/异常通知也优先按账号归属发对应机器人。
- POST JSON 示例：`{"msgtype":"text","text":{"content":"[AutoSale离线] 账号XXX"}}`
