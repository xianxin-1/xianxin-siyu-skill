---
name: "内部询价采集"
version: "1.0.0"
description: 内部询价回复采集流程。从 chipsresale 接口获取询价列表，在各网站搜索采集型号数据，汇总后统一提交回复。触发条件：用户要求采集询价数据、回复内部询价、从接口获取询价列表、整理核对表、提交询价回复。
---
# 采集执行准则

## ⚠️ 采集前必读：每个网站专用规范

**采集每个网站前，必须先读取该网站的专用规范文件，严格按照规范执行。**

```
采集 Findchips → 先读 findchips.md → 严格按 findchips.md 执行
采集 云汉芯城  → 先读 ickey.md → 严格按 ickey.md 执行
采集 圣禾堂   → 先读 bomman.md → 严格按 bomman.md 执行
采集 嘉立创   → 先读 szlcsc.md → 严格按 szlcsc.md 执行
```

**不得跳过阅读规范直接凭感觉采集。** 规范中的搜索方式、数据提取方法、字段映射规则、JS代码等都是实测验证过的，必须严格遵守。

**❌ 禁止只读开头/部分内容就凭感觉采集。** 每个规范文件都包含该网站特有的搜索方式、数据提取JS代码、字段映射规则，必须**从头到尾完整阅读**并确认理解后，才能开始该网站的采集。

**⚠️ moneyTypeId 对照表（每次采集前必读，禁止凭记忆填写）：**

| 网站 | 显示币种 | moneyTypeId | 提交规则 |
|------|---------|------------|---------|
| **Findchips** | USD（$符号） | **3** | 直接用美元数字，moneyTypeId=3，**不要÷1.13** |
| **云汉芯城** | USD（$符号）或 RMB（￥符号） | **USD→3，RMB→5** | $价格→moneyTypeId=3；￥价格→÷1.13后moneyTypeId=5 |
| **圣禾堂** | RMB（￥符号） | **5** | ÷1.13 后提交，moneyTypeId=5 |
| **嘉立创** | RMB（￥符号） | **5** | ÷1.13 后提交，moneyTypeId=5 |

**每次采集任何网站前，必须先对照上表确认该网站该币种的 moneyTypeId，再开始提交。严禁凭上一次的成功经验惯性填写。**

**阅读规范时必须确认以下问题（答不上来不开始采集）：**
1. 这个网站的搜索用哪个URL格式？(/search/ 还是 /detail/ 还是搜索框输入？)
2. number 字段填什么？（MOQ？价格档位？还是客户询价数量？）
3. 这个网站的价格币种是什么？moneyTypeId 填几？
4. 数据必须用什么方式提取？（浏览器DOM？JS提取？web_fetch？）
5. 超过多少个型号算批量？（各网站限制不同）

---

# 通用采集规则（所有网站适用）

| # | 规则 | 说明 |
|---|------|------|
| 1 | **型号：精准匹配** | 必须100%一致，后缀差异即为不同型号（如 NRF52832-QFAA ≠ NRF52832-QFAA-R） |
| 2 | **品牌：模糊匹配** | 支持简称/全称/中英文，不要求精确 |
| 3 | **价格档位选取** | 取与客户询价数量（接口 number 字段）**最接近**的档位 |
| 4 | **无货判定标准** | 以下所有情况均视为"无货"：①型号不匹配（搜索结果型号≠客户询价型号，后缀差一个字符都不算）②没有库存（stock=0或页面无库存数字）③没有价格（页面无价格数据/价格为空）④没有结果（网站返回"无结果"）。以上统一记录为"无货"。 |

| 4B | **noReturn提交时机** | 4站全部采完后，才对每个型号判断：任何一站出现过"精准匹配+有货+有价格"的型号→不提交noReturn，只提交有货数据；全部4站都是"无货"的型号→提交noReturn: true；部分有货部分无货→只提交有货数据，不提交noReturn |
| 5 | **RMB价格：当场换算** | 所有显示含税价的网站（云汉/圣禾堂/嘉立创），读取数字后**立即÷1.13**换算为不含税价格，再记录到汇总表。严禁先记含税价，事后换算。 |
| 6 | **每个网站批量搜完再换站** | 进入某网站后，把所有待采集型号一次性搜完，再换下一个网站。不要搜1个型号就切走。 |

---

# 网站采集规范（各网站独立）

- **云汉芯城（ickey.cn）**：见同目录 `ickey.md`
- **圣禾堂在线（bomman.com）**：见同目录 `bomman.md`
- **嘉立创（szlcsc.com）**：见同目录 `szlcsc.md`
- **Findchips（findchips.com）**：见同目录 `findchips.md`
- 其他网站：单独建立规范文件，**不可与其他网站混用逻辑**

**⚠️ 登录凭证要求：每个网站必须预存登录凭证（Cookie/Token），采集前先确认凭证有效，避免触发图形验证码导致自动化中断。**

---

## ⚠️ 执行准则（必须遵守，2026-04-13 + 2026-04-14 双重教训）

**2026-04-14 新增教训（今日已修复）：**

| 问题 | 原因 | 解决 |
|------|------|------|
| Findchips 价格单位混淆 | moneyTypeId=3(USD)却填了换算后的人民币价格（¥27.82） | USD渠道→填原始美元数字；RMB渠道→填换算后人民币数字，moneyTypeId 对应填写 |
| 圣禾堂误判"无货" | JS把"S105493"（账户号）、"SOT-23"（封装）识别为型号；stock=0没有过滤 | 新JS增加封装类型过滤列表；增加 stock>0 才纳入结果 |
| 云汉芯城搜索框无法操作 | React输入框value属性绑定，fill()无法触发onChange | 改用URL直接导航：`https://search.ickey.cn/site/index.html?keyword={型号}` |
| Findchips数据漏提交 | JS提取到了但没有立即提交，页面切走后就忘了 | 执行JS提取→**立即调用API提交**→再继续下一个 |
| 嘉立创库存误读"22000" | 把「现货 22000个/圆盘」的包装单位当作实际库存提交 | JS增加逻辑：「现货」后有独立数字才作为库存；「现货」紧跟「个/圆盘」的视为库存极少或0 |

---

**2026-04-13 教训：**
❌ **严禁使用子任务/后台任务/spawn 执行采集。** 子任务方式容易中断、无法实时响应页面异常。全部在主会话执行，遇到问题立即处理。

**2026-04-30 重大教训（精准匹配+noReturn时机+嘉立创漏采+web_fetch违规）：**

| 问题 | 原因 | 解决 |
|------|------|------|
| 型号非精准匹配就提交 | OPA1678IDGT→提交OPA1678IDGKT、MX66L2G45GMI→提交MX66L2G45GMI00/TR、RK3568→提交RK3568B2 | **提交前必须字符串比对，100%一致才算匹配，差一个字符都跳过** |
| noReturn提前提交 | Findchips单站后就提交了noReturn | **noReturn统一放到4站全部采完后最后一步处理，提交前逐ID核对是否有有货数据** |
| 批量noReturn误杀有货ID | MX66L2G45GMI已有Findchips数据但被noReturn覆盖 | **提交noReturn前先列出所有已有有货数据的ID，排除后再批量提交** |
| 用web_fetch替代浏览器 | 云汉14个型号用curl批量检查 | **无论任务多大，一律浏览器+JS，不绕过规范** |
| 嘉立创采集跳过 | 简单JS判断返回false就认为无结果 | **嘉立创必须用snapshot读取，不信任简单JS的innerText检查** |
| 目标ID错乱 | 多tab并发导致evaluate提取到错误tab的数据 | **每个evaluate前先focus目标tab，并在返回结果中验证URL匹配** |

**2026-04-27 新增强制规则（批量采集导致数据错误）：**
❌ **禁止批量采集：每次同时采集的型号不超过5个。** 超过5个会导致浏览器标签目标ID失效、数据丢失。5个采完提交后，再开下一批。
❌ **禁止用 web_fetch 采集任何网站数据。** 必须用浏览器DOM提取（不仅SZLCSC，所有网站都禁止web_fetch）。
❌ **采集后必须抽检验证：每批采集完成后，立即抽检≥10%的数据（库存数字、MOQ、价格），发现错误立即修正整批。**

---

## 核心流程

**核心原则：先采集完所有型号，再统一提交回复**

```
第一步：获取询价列表
    ↓
第二步：遍历所有网站采集（一个网站所有型号采完，再换下一个）
    ↓
第三步：汇总并提交回复
    ↓
第四步：记录已处理ID
```

---

## ⚠️ 浏览器使用规范（必须遵守！）

**所有浏览器操作直接在对话中调用 browser 工具，不要写 Playwright 脚本！**

**❌ 错误：** 写 `node /tmp/xxx.js` → `chromium.launch()` → 新建独立 Chrome 窗口 → 与 browser 工具冲突
**✅ 正确：** 直接用 `browser.navigate` / `browser.act` / `browser.snapshot` / `browser.act({ kind: "evaluate" })` 在对话中操作

**采集流程（每个网站）：**
1. `browser.navigate` → 打开网站
2. `browser.act({ kind: "evaluate", fn: ... })` → 执行 JS 提取数据
3. `browser.act` → 翻页/下一步
4. 每站完成后 `browser.stop` → `browser.start` → 换下个网站

**验证：** 桌面上永远只有 1 个 Chrome 窗口。

---

## 第一步：调用 ask_reply_get 接口

```bash
curl -s -X POST "https://api.chipsresale.com/apiopenclaw/ask_reply_get" \
  -H "Authorization: Bearer afexryfgjngcdfzewbkriebvssvfzvgq" \
  -H "Content-Type: application/json" \
  -d '{
    "nowPage": 1,
    "numberOfPage": 200,
    "filialeId": 1,
    "searchAllReturn": true
  }'
```

**提取字段：** askPriceQueryId、modelName、manufacturerName、number（客户询价数量）

---

## 第二步：采集（一个网站所有型号采完，再换下一个）

> **✅ 执行准则：主会话直接采集，禁止使用子任务。**

> **⚠️ 执行前必读（每站采集前必做，每个规范从头到尾完整阅读，禁止只读部分内容）：**

### 网站1：Findchips（findchips.com）
**搜索：** URL `https://www.findchips.com/search/{型号}`
**JS提取（必须执行）：**
```javascript
(function() { var rows = document.querySelectorAll('table tr'); var results = []; rows.forEach(function(row) { var cells = row.querySelectorAll('td'); if (cells.length >= 5) { var partLink = cells[0].querySelector('a'); var mfr = cells[1].textContent.trim(); var stock = cells[3].textContent.trim(); var price = cells[4].textContent.trim(); var disti = row.querySelector('h2, h3'); var distiName = disti ? disti.textContent.trim().replace(' logo', '').replace(' Authorized Distributor', '').replace(' ECIA (NEDA) Member', '').replace(' Member', '').replace('Independent Distributor', '').trim() : ''; if (partLink && partLink.textContent.trim()) { results.push({ part: partLink.textContent.trim(), disti: distiName, mfr: mfr, stock: stock, price: price }); } } }); return JSON.stringify(results, null, 2); })();
```
**价格单位：** USD（无需换算）| **moneyTypeId：** 3（USD）| **价格选取：** 最接近需求数量的档位，不是第一个档位 | **库存：** 取"区域 - 数量"中逗号或" - "后面的实际数字

### 网站2：云汉芯城（ickey.cn）
**搜索：** URL `https://search.ickey.cn/search?keyword={型号}`
**JS提取（innerText逐行解析）：**
```javascript
(function() { var results = []; var items = document.querySelectorAll('.product-item, .result-item, [class*=list]'); items.forEach(function(item) { var text = item.innerText || ''; var partLink = item.querySelector('a[href*=detail], a[class*=name]'); var partNum = partLink ? partLink.innerText.trim().split('\n')[0] : ''; var stockMatch = text.match(/库存[：:]\s*(\d+)/); var priceMatch = text.match(/含税价[：:]\s*[￥¥]?([\d.]+)/); var leadMatch = text.match(/(\d+)[-–](\d+)\s*个工作日/); if (partNum && stockMatch && priceMatch) { results.push({ part: partNum, stock: stockMatch[1], price: priceMatch[1], leadDays: leadMatch ? leadMatch[2] : '' }); } }); return JSON.stringify(results); })();
```
**价格单位：** RMB含税价，必须当场÷1.13换算 | **moneyTypeId：** 5（RMB）| **货期：** 取最大值（如7-9取9）

### 网站3：圣禾堂在线（bomman.com）
**搜索：** URL `https://www.bomman.com/global-search?searchWord={型号}&eventType=search`
**JS提取（按型号分段）：**
```javascript
(function() { var t = document.body.innerText; var lines = t.split("\n"); var out = []; for (var i = 0; i < lines.length; i++) { var l = lines[i].trim(); if (l && l.indexOf("库存：") !== -1) { var stockNum = 0; var priceNum = 0; var nxt = lines[i+1]; if (nxt) { var m = nxt.match(/\d+/); if (m) stockNum = parseInt(m[0]) } for (var k = i + 1; k < i + 20; k++) { var px = lines[k]; if (px && px.indexOf("￥") !== -1) { var pm = px.match(/[\d.]+/); if (pm) { priceNum = parseFloat(pm[0]); break } } } var pn = ""; for (var m2 = i - 1; m2 >= 0 && m2 > i - 30; m2--) { var prev = lines[m2].trim(); if (prev && /^[A-Z][A-Z0-9\-\+]{3,30}$/.test(prev) && prev !== "TSSOP-8" && prev !== "PDIP-8" && prev !== "QFN") { pn = prev; break } } if (pn && stockNum > 0) out.push({part: pn, stock: stockNum, price: priceNum}) } } return JSON.stringify(out.slice(0, 20)) })();
```
**价格单位：** RMB含税价，必须当场÷1.13换算 | **moneyTypeId：** 5（RMB）| **供应商名：** 固定"圣禾堂在线" | **货期：** 默认填45

### 网站4：嘉立创（szlcsc.com）
**搜索：** URL `https://so.szlcsc.com/global.html?k={型号}`（需要登录态cookie）
**⚠️ fill→click搜索框方式不可用**（React input value未被fill更新），统一用URL导航
**JS提取（innerText版块式）：**
```javascript
(function() { var results = []; var text = document.body.innerText; var lines = text.split('\n'); var currentSection = ''; var i = 0; while (i < lines.length) { var line = lines[i].trim(); if (line === '立创现货') currentSection = '立创现货'; else if (line === '合作库存') currentSection = '合作库存'; else if (line.match(/^Digikey$/) || line.match(/^Mouser$/)) currentSection = '海外代购'; else if (line && /^[A-Z][A-Z0-9\-\+]{2,30}$/.test(line)) { var part = line; var brand = ''; var stock = ''; var prices = []; var leadDays = ''; for (var j = i + 1; j < lines.length && !lines[j].trim().match(/^[A-Z][A-Z0-9\-\+]{2,30}$/); j++) { var l = lines[j].trim(); if (l === '立创现货' || l === '合作库存' || l.match(/^Digikey$/)) break; if (l.startsWith('品牌')) brand = l.replace('品牌', '').replace(':', '').replace(' ', '').trim(); if (l.startsWith('现货')) stock = l.replace('现货', '').replace(':', '').replace('K+', '000+').replace(' ', '').trim(); if (l.match(/^\d+\+\s*[￥¥]/)) prices.push(l); if (l.match(/\d+[-]\d+\s*个工作日/)) { var m = l.match(/(\d+)[-](\d+)\s*个工作日/); if (m) leadDays = m[2]; } } if (part && (currentSection === '立创现货' || currentSection === '合作库存' || currentSection === '海外代购')) { results.push({part: part, brand: brand, stock: stock || '0', prices: prices, leadDays: leadDays}); } i = i + 1; } else { i = i + 1; } } return JSON.stringify(results); })();
```
**价格单位：** RMB含税价，必须当场÷1.13换算 | **moneyTypeId：** 5（RMB）| **版块：** 只采"立创现货"+"合作库存"+"海外代购"，跳过其他 | **供应商名：** 按实际分销商名称

采集顺序：
1. **Findchips（findchips.com）** → 采集完**所有型号** → 记录
2. **云汉芯城（ickey.cn）** → 采集完**所有型号** → 记录
3. **圣禾堂在线（bomman.com）** → 采集完**所有型号** → 记录
4. **嘉立创（szlcsc.com）** → 采集完**所有型号** → 记录

> ⚠️ **采集每个网站前，必须先读取该网站的专用规范文件，严格按照规范执行。不得跳过阅读规范直接凭感觉采集。**

**采集原则（每条都要严格遵守）：**

**规则1：型号精准匹配**
- 必须100%一致，后缀不同即为不同型号
- 示例：客户询价 `NRF52832-QFAA`，搜索结果只有 `NRF52832-QFAA-R` → 不匹配，记录为"型号不符，跳过"
- 严禁看到相似型号就凑合提交

**规则2：品牌模糊匹配**
- 简称/全称/中英文均可，不需要严格一致
- 示例：客户询价 `NXP`，页面显示 `NXP Semiconductors` 或 `恩智浦` → 都算匹配

**规则3：价格选最接近档位**
- 按客户询价数量（接口 number 字段）选取对应价格档位，不是选第一个档位
- 示例：客户询价 1000件，档位为 100+/500+/1000+/5000+，1000件最接近 1000+ 档位，不是选 100+ 档位
- 如果没有精确匹配的档位，选高于需求数量的最小档位

**何时提交 noReturn：**
- 只有当**所有网站/渠道都查完，且全部无货**时，才提交 noReturn
- 如果部分网站有货、部分无货 → 只提交有货的数据，**不提交 noReturn**（因为你还有别的渠道在回复，采购方会收到数据）
- 页面任何位置显示库存数量为0或无数字的供应商，都记为"无货"
- 严禁跳过库存=0的供应商继续往后找有货的 → 因为客户需要知道哪些供应商无货

**规则5：RMB含税价当场÷1.13**
- 在页面上看到含税价（含￥或¥符号），**立即在脑子里或草稿里÷1.13**，记录不含税价格
- 严禁先记含税价，事后统一换算
- 示例：页面显示￥13.50（含税），立即换算为11.95（不含税），提交时填11.95

**规则6：每站批量搜完再换站**
- 进入某个网站后，把所有待采集型号全部搜完记录完毕，再换下一个网站
- 不要搜完1个型号就切走到另一个网站，然后又切回来
- 原因：反复切换浏览器/登录状态会增加错误率和时间

**规则8：采集完立即提交，不要等全部采完才提交**
- 搜索型号 → 提取数据 → **立即调用 API 提交** → 成功后再继续下一个
- 严禁「先把所有型号数据都采完，最后一起提交」
- 原因：分开提交容易遗漏，且汇总时容易把「页面上看到但未实际提交」的数据也填进去
- 每提交一条成功后，记录到汇总表，状态标记为 `✅已提交`
- 一个型号在同一个网站有3个供应商有货 → 提交3条记录，每条对应1个供应商
- 严禁只挑库存最多的那家提交1条
- 原因：接口支持同一询价ID有多条回复，采购方会看到所有供应商

**采集记录格式（汇总表）：**
```
型号 | askPriceQueryId | 网站 | 供应商 | 价格 | 库存 | MOQ | 货期 | moneyTypeId | 状态
```
**moneyTypeId：3=USD，5=RMB**

**状态说明：**
- `✅已提交` = 实际调用 API 并返回成功
- `无货` = 该网站/该供应商查询后确认无货，调用 noReturn
- `跳过` = 型号不匹配/非目标供应商/未实际查询

**⚠️ 汇总表只写实际已提交的数据，不写「页面上看到但未提交」的数据。**

**汇总原则：**
- 一个型号在多个网站有货 → **全部上传**（每个网站单独一条）
- 一个型号在**所有网站都无货** → 提交 noReturn
- ⚠️ 部分网站无货、部分有货 → **只提交有货的数据，无货的不提交**（不用提交 noReturn，因为还有其他渠道有货）

**⚠️ 重要：每个网站、每个供应商、每条有货数据都要单独提交，不是只挑最优一条，也不是每个网站只提交一条。**

**❌ 本规则易犯错误（2026-04-13 教训）：**
错误做法：搜索型号 A，找到供应商 B（1000库存）、供应商 C（5000库存）、供应商 D（200库存），只提交了供应商 C 一条。

正确做法：三个供应商全部提交，一条一条单独提交。

原因：接口允许同一个 askPriceQueryId 下有多条回复记录（分别代表不同供应商），均会被采购方看到。故意跳过就是数据不完整。

**⚠️ 防止汇总表混入未提交数据：**

汇总表的数据来源只能是：**调用 API 后收到 `{"status":"ok"}` 响应** 的记录。

严禁在汇总表中写入「页面上看到但实际未调用 API 提交」的数据。

**操作时序：**
1. 搜索型号 → 提取数据 → 调用 API → 收到成功响应 → 才写入汇总表（状态✅已提交）
2. 如果某个供应商查询后确认无货 → 标记为「无货」，**不调用 noReturn**（因为其他渠道可能有货，最后根据所有渠道结果判断）
3. 全部采完 → 生成汇总表 → 提交

**生成汇总表之前，必须核对：**
- 表里每一条都必须是 `{"status":"ok"}` 的响应
- 不能是「我记得好像有这个数据」或「页面上看到过这个价格」
- 如果不确定某条是否提交过，必须翻历史记录或重新查证
1. **浏览器崩溃/无响应**（browser 工具报错或超时）
2. **触发图形验证码**（导致自动化中断）

推送告警：
```bash
curl -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ec9a764d-ec4c-492d-8cab-20007d2c3511" \
  -H "Content-Type: application/json" \
  -d '{"msgtype": "markdown", "markdown": {"content": "## 🤖 内部询价采集异常\n\n**时间：** <当前时间>\n**卡点类型：** <浏览器崩溃/图形验证码>\n**卡点描述：** <具体问题>\n**当前进度：** <哪个网站/哪个型号>\n\n---\n\n> 请人工介入处理"}}
```
发生即推送，然后暂停任务，不再重试。

---

## 浏览器管理

每站关闭重开浏览器：Findchips/云汉/圣禾堂/嘉立创 每站完成后 `browser.stop` → `browser.start` → 新标签继续。每个网站从干净状态开始，避免累积性假死。

## 快照精简原则

- **不需要每次操作都快照**。只在以下情况才快照：
  1. 搜索结果加载完成后读取数据
  2. 需要确认页面元素时
- 两次快照之间用 `wait` 等待即可，不频繁调用快照
- 优先用 JS evaluate 获取结构化数据，减少对 snapshot 的依赖

---

## 🚨 提交前强制复核门（每次调用 API 前必须过一遍）

**以下检查逐条确认，全部通过才能提交。任意一条不通过，停止提交并修复后再继续：**

### moneyTypeId 复核（最重要）

| 网站 | 价格显示符号 | moneyTypeId 应该是 |
|------|------------|-----------------|
| Findchips | `$` USD | **3** |
| 云汉芯城 | `$` USD 或 `￥` RMB | $→**3**，￥→5 |
| 圣禾堂 | `￥` RMB | **5** |
| 嘉立创 | `￥` RMB | **5** |

**自我提问：** "这个价格前面是 $ 还是 ￥？moneyTypeId 填3还是5？" — 答不出来不提交。

### stock 复核

- stock > 0 → **提交**（哪怕不足客户需求数量）
- stock = 0 或查不到 → **跳过该供应商，不提交 noReturn**
- noReturn 只在**4站全部无货**时才提交

**自我提问：** "这个供应商 stock 是多少？是否 > 0？" — stock>0 就提交。

### 型号匹配复核

- 型号100%一致（含后缀）→ 提交
- 后缀差一个字符 → 跳过

**自我提问：** "型号完全一致吗？" — 不一致不提交。

---

**全部通过 → 调用 API 提交。**
**任意一条不通过 → 停下，修复后再提交。**

---

## 第三步：汇总并提交回复

**⚠️ 核心原则：采集完一个型号的数据，必须立即提交，不要等全部采完才提交。**

**原因：** 等全部采完再提交，容易发生「页面上看到数据但忘记提交」的情况，导致采集的数据实际上没有进入系统，汇总时只能凭记忆补数据，造成数据错乱。

**正确做法：**
1. 搜索型号 → 提取数据 → **立即提交**
2. 提交返回成功 → 才继续下一个型号/网站
3. 汇总表只记录**实际提交成功**的数据，不记录「页面上看到但未提交」的数据

**禁止行为：**
- 先采集完所有型号，最后一起提交
- 汇总时凭记忆/记录补数据，把「页面上看到但未提交」的数据也填进去

**汇总记录格式：**
```
型号 | askPriceQueryId | 网站 | 供应商 | 价格 | 库存 | MOQ | 货期 | moneyTypeId | 状态
```
**状态说明：**
- `✅已提交` = 实际调用 API 并返回成功
- `无货` = 库存=0，调用 noReturn
- `跳过` = 型号不匹配/非目标供应商

**⚠️ 汇总时只写实际已提交的数据，不写页面上看到但未提交的数据。**
- 一个型号在多个网站有货 → 有数据的**全部上传**（每个网站单独一条）
- 一个型号在所有网站都无货 → 提交 noReturn: true
- ⚠️ 部分网站无货、部分有货 → 只提交有货的数据，无货的不提交

**⚠️ 不是选取最优，是全部有货的数据都要提交。**

---

## 第三步之二：提交结果反馈

所有网站采集完成并提交后，向企业微信 webhook 推送汇总结果：

```bash
curl -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ec9a764d-ec4c-492d-8cab-20007d2c3511" \
  -H "Content-Type: application/json" \
  -d '{
    "msgtype": "markdown",
    "markdown": {
      "content": "## 🤖 内部询价回复采集汇总\n\n**时间：** <YYYY-MM-DD HH:MM>\n**采集网站：** Findchips / 云汉芯城 / 圣禾堂在线 / 嘉立创\n\n---\n\n### 有货数据\n\n| ID | 型号 | 品牌 | 数量 | 供应商 | 库存 | 单价(不含税) | 交期 | 备注 |\n|----|------|------|------|--------|------|-------------|------|------|\n| <ID> | <型号> | <品牌> | <数量> | <供应商> | <库存> | <单价> | <交期> | <备注> |\n\n---\n\n### 无货（noReturn）\n\n| ID | 型号 | 品牌 | 原因 |\n|----|------|------|------|\n| <ID> | <型号> | <品牌> | <原因> |\n\n---\n\n> 由 AI 自动完成"
    }
  }'
```

**⚠️ 推送失败时不要重试，视为正常完成即可。**

---

## 第四步：提交接口

接口：`POST https://api.chipsresale.com/apiopenclaw/ask_reply_return`

有货（**⚠️ price 必须为 float，不是 string；crmCompanyName 必填；moneyTypeId 必填**）：
```json
{
  "askPriceQueryId": 123456,
  "source": "来源网站",
  "productName": "型号",
  "brand": "品牌",
  "model": "型号（含后缀）",
  "inventory": 库存数字,
  "price": 14.8673,
  "moneyTypeId": 5,
  "deliveryCycle": "7-9",
  "crmCompanyName": "供应商公司全称"
}
```

无货：
```json
{
  "askPriceQueryId": 123456,
  "noReturn": true
}
```

---

## 通用字段规则

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| askPriceQueryId | int | ✅ | 询价记录ID（从 ask_reply_get 接口获取） |
| crmCompanyName | string | ✅ | 供应商公司全称 |
| source | string | ✅ | 来源网站（嘉立创 / 圣禾堂 / 云汉芯城 / Findchips） |
| productName | string | ✅ | 询价型号（精确匹配） |
| brand | string | ✅ | 品牌（模糊匹配） |
| model | string | ✅ | 型号（含后缀变体） |
| inventory | int | ✅ | 页面实际库存数字 |
| price | **float** | ✅ | **不含税价格**，RMB网站采集时当场含税÷1.13，USD网站直接取；**必须为数字类型，不是字符串** |
| moneyTypeId | **int** | ✅ | **5=RMB，3=USD；只填数字，不填文字** |
| deliveryCycle | string | ✅ | 货期（如 "7-9"、"1"、"2-5"），取最大值 |

---

## 自动采集定时任务

**CRON任务：** 工作日周一至周五，9AM～5PM，每2小时整点自动执行（09:00 / 11:00 / 13:00 / 15:00 / 17:00）。周六、周日不执行。

**定时任务采集范围：**
1. Findchips
2. 云汉芯城
3. 圣禾堂在线
4. 嘉立创

**触发条件：** 获取到未采集过的新询价时自动启动；无新询价则跳过。

**卡点告警：** 采集过程中遇到卡点 → 企业微信webhook推送告警 → 暂停任务

**配置：**
- 记录文件：`~/.openclaw/workspace/skills/ask-reply-collect/.processed_ids.txt`
- 处理过的询价ID写入该文件，避免重复处理

---

## ⚠️ processed_ids.txt 文件格式规范（2026-04-29 固化）

**格式要求：每行一个纯数字 ID，不允许逗号、空格、粘连。**

```
# ✅ 正确格式
1613012
1613018
1613020
1644545
1644556

# ❌ 错误格式（已禁止）
1613012,1613018,1613020          ← 多ID逗号分隔在一行
16223231627343                   ← 两个ID粘连（10位以上数字）
```

**为什么需要规范：**
- 历史原因：早期脚本用简单 append，多个 ID 被手动合并成一行、或因并发写入粘连
- `collect.py` 的 `add_processed` 函数已修复为原子写入：读取→合并→原子重写，不直接 append
- `get_processed_ids` 函数自带自愈：遇到粘连ID自动拆开、遇到逗号分隔自动还原

**执行层必须遵守的写入规则（collect.py 已实现，勿手动绕过）：**
1. **原子写入**：不用 `open(file, "a")` 直接 append，必须用 tempfile + `os.replace()` 原子替换
2. **写入前校验**：只接受纯数字 ID，非数字拒绝写入
3. **读取时自愈**：`get_processed_ids()` 自动检测并修复粘连/逗号分隔格式，无需人工干预
4. **文件锁**：`fcntl.LOCK_EX` 加锁，防止多进程并发写入损坏文件

**⚠️ 禁止行为：**
- 手动用文本编辑器合并多行ID到一行
- 手动用逗号分隔多个ID
- 绕过 `add_processed()` 直接 echo/printf 写入文件
- 修改 `collect.py` 的写入逻辑改回简单 append

**如需手动修正文件：** 调用 `collect.py` 的 `get_processed_ids()` 会自动检测并修复，无需手动操作。

---

**⚠️ 注意：定时任务自动执行，专注采集和提交，无需人工确认。完成后推送汇总结果到企业微信 webhook（成功/失败均推送）。**

---

## 🎯 执行前自检清单（2026-04-30 固化，每次开始采集前逐条确认）

```
□ 每站开始前完整读完规范文件（从头到尾，不跳读）
□ 3个必答问题答对才能开工：搜索URL格式？number填什么？数据用什么提取？
□ 提交前确认型号字符串100%精准匹配（字符级对比）
□ noReturn统一在4站全部采完后才提交
□ 提交noReturn前逐一核对ID是否已有有货数据
□ 嘉立创必须用snapshot读取，不信任简单JS判断
□ 每个evaluate前先focus目标tab
□ 提取后验证返回URL匹配目标型号
□ 禁止web_fetch，全部浏览器+JS提取
□ 每站每个型号都必须过，不跳过任何一个
□ 每批不超过5个型号
□ 采集后抽检≥10%数据
```

---

## 🚨 过程透明约束（2026-04-30 固化，防止"走捷径"）

**核心问题：** 对话长了之后容易着急收尾，跳过站点、简化流程。

**约束规则（硬性，不可绕过）：**

| # | 约束 | 说明 |
|---|------|------|
| 1 | **按站报告进度** | 每完成一个网站的采集，必须向用户报告"X站完成,N个有货,M个无货"。不报告=没完成。 |
| 2 | **开始前声明** | 每站开始前先打字"开始[网站名]采集，共N个型号"，让用户知道正在进行哪一步。 |
| 3 | **禁止因对话长而加速** | 无论对话多长，每个型号×每个网站都必须完成。不因怕用户等而跳步。 |
| 4 | **4站缺一不可** | 顺序：Findchips → 云汉 → 圣禾堂 → 嘉立创。每站必须全部型号过完才进入下一站。 |
| 5 | **最后一站完成才结账** | 全部4站完成前，不提交noReturn、不推送webhook、不记录processed_ids。 |

**违反任何一条 → 视为任务未完成，必须回补。**
```
