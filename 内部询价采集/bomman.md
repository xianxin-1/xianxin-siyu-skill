---
name: ask-reply-collect-bomman
description: 圣禾堂在线（bomman.com）型号数据采集规范。本技能仅限 bomman.com 使用，不可与其他网站混用。每个网站采集流程独立，不得套用其他网站的逻辑。
---

# 圣禾堂在线（bomman.com）采集规范

## 基础信息

**网站：** https://www.bomman.com/
**无需登录**，直接首页搜索框搜索即可。

---

## 搜索操作流程

1. 打开 `https://www.bomman.com/`
2. 在主页顶部搜索框输入型号
3. 点击「搜索」按钮
4. 等待搜索结果加载
5. **执行 JS 提取数据**（见下方）

### JS 提取（必须执行）

页面加载后，执行以下 JS 代码提取所有数据：

```javascript
(function() {
  var results = [];
  var text = document.body.innerText;
  var lines = text.split('\n');

  // 常见封装类型（不是型号，应排除）
  var invalidTypes = ['SOT-23', 'SOT-23-5', 'SOT-23-6', 'SOP-8', 'SOP-16', 'SOP-18', 'SOP-20', 'SOP-24', 'MSOP-8', 'MSOP-12', 'QFN-8', 'QFN-16', 'QFN-24', 'TSSOP-8', 'TSSOP-14', 'TSSOP-16', 'DFN-8', 'DFN-10', 'SOP', 'QFN', 'TSSOP', 'DFN', 'SSOP', 'MSOP', 'ESOP'];

  var currentBlock = null;
  var blocks = [];

  for (var i = 0; i < lines.length; i++) {
    var line = lines[i].trim();
    // 型号行：行首无缩进，纯大写字母开头，长度3-30，且不是常见封装类型
    if (line && /^[A-Z][A-Z0-9\-\+]{2,30}$/.test(line)) {
      var isInvalid = invalidTypes.some(function(t) { return line === t || line.startsWith(t + '-'); });
      if (!isInvalid && !line.includes('合计') && !line.includes('￥')) {
        if (currentBlock) blocks.push(currentBlock);
        currentBlock = { part: line, index: i, prices: [], stock: '' };
      }
    }
    if (currentBlock) {
      var stockM = line.match(/^库存[：:]\s*([\d,]+)/);
      if (stockM) currentBlock.stock = stockM[1].replace(',', '');
      if ((line.includes('￥') || line.includes('¥')) && !line.includes('合计')) {
        var priceM = line.match(/[￥¥]([\d.]+)/);
        if (priceM) currentBlock.prices.push(priceM[1]);
      }
    }
  }
  if (currentBlock) blocks.push(currentBlock);

  blocks.forEach(function(b) {
    if (b.part && b.prices.length > 0 && parseInt(b.stock) > 0) {
      results.push({
        part: b.part,
        stock: b.stock,
        price: b.prices[0],
        allPrices: b.prices
      });
    }
  });

  return JSON.stringify(results);
})();
```

**⚠️ 关键验证步骤（必须执行）：**

提取完成后，对每条数据做以下验证：
1. `stock` 必须 > 0 且为合理数字（排除「库存：0」）
2. 如果 stock = 0 或为空，该条跳过（不提交 noReturn，因为其他渠道可能有货）
3. 如果搜索结果型号不匹配目标型号（如搜 BAT54C,215 出现的是 SOT-23），跳过
4. 提交前再次核对：型号是否100%匹配，数量是否合理

**⚠️ 特别注意：spinbutton 的数字是「数量输入框」，不是库存！库存必须从文本中提取，关键词「库存：」后面跟的数字。**

### 页面结构

```
分类筛选 / 品牌筛选
↓
型号列表
  ├─ 型号名称（可点击进入详情页）
  ├─ 品牌
  ├─ 封装
  ├─ 参数描述
  ├─ 库存：XXX
  ├─ 最小包：XXX
  ├─ 起订量：XXX
  ├─ 增量：XXX
  ├─ 批次
  ├─ 价格阶梯(含税)
  ├─ 货期
  └─ 操作按钮
```

### 目标数据位置

| 字段 | 页面关键字 | 示例 |
|------|-----------|------|
| 库存 | **「库存：」后的黑色粗体文本** | ⚠️ spinbutton 数字是数量输入框不是库存 |
| 起订量 | 「起订量 : 」 | 起订量 : 1012 |
| 单价 | 「XXX+ ￥价格」 | 1012+ ￥86.163 |
| 货期 | 「XX-XX 工作日内发货」 | 50-70 工作日内发货 |
| 品牌 | 页面显示 | ADI(亚德诺)/LINEAR |

### 供应商归类

bomman.com 为圣禾堂在线自有平台（合作库存），统一录入为：
- **圣禾堂在线**

---

## 字段提取规则

### 必须从页面提取的字段

| 字段 | 来源 | 说明 |
|------|------|------|
| nowStock | 页面「库存：」 | 必须是页面实际数字 |
| number（提交用） | 页面「最小包」或「起订量」 | **MOQ = 最小包**（如"250个/袋"→ MOQ=250）；若无最小包字段，则取起订量数值 |
| price | 价格阶梯 | 含税价需 ÷1.13 换算为不含税 |
| baleDays | 货期行 | 取最大值（如"50-70"取70） |
| moneyTypeId | 判断货币 | RMB→5（含税÷1.13） |

### 价格换算

bomman.com 显示的价格为**含税价**（RMB）：
```
不含税价格 = 含税价格 ÷ 1.13
moneyTypeId = 5
```

### 匹配规则

- **型号**：必须与询价型号100%一致
- **品牌**：模糊匹配，支持简称/全称/中英文
- **不匹配**：跳过，不采集
- **库存为0**：记录无货，提交 noReturn: true

### 特殊情况

- 页面无结果或型号不匹配 → 跳过
- 多个结果 → 选取第一个匹配的结果

---

## 数据提交格式

**接口：** `POST https://api.chipsresale.com/apiopenclaw/ask_reply_return`

有货：
```json
{
  "askPriceQueryId": 123456,
  "crmCompanyName": "圣禾堂在线",
  "price": 76.249,
  "moneyTypeId": 5,
  "queryModel": "ADM2861EBRNZ",
  "queryManufacturer": "ADI",
  "nowStock": 1012,
  "number": 1012,
  "baleDays": 70,
  "remark": "圣禾堂在线"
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

## ⚠️ 数据写入规则（核心原则）

**汇总表只写入 API 返回 `{"status":"ok"}` 的数据。**

- 调用 API → 收到成功响应 → 才写入汇总表，状态标 `✅已提交`
- 没有调用 API 提交的数据（页面上看到但未实际提交），一律**不写入汇总表**
- 汇总表数据来源 = API 成功响应，不来自记忆或页面目测

---

## ⚠️ 强制执行规则（必读）

### 采集前：复述关键规则

在开始采集前，先默述以下问题，答对才可开始：

**问题1：** 圣禾堂用什么方式搜索？
**答：** 首页搜索框输入型号，点击「搜索」按钮

**问题2：** number 字段填什么？
**答：** 填 MOQ（最小起订量），不是价格档位数量

**问题3：** 数据必须用什么方式提取？
**答：** 必须用浏览器 JS 提取，禁止用 web_fetch

---

### 采集中：每次最多3个型号

- 每次同时打开的标签页不超过 **3个**
- 超过3个会导致标签目标ID失效、数据丢失
- 3个采完提交后，再开下一批

---

### 采集后：抽检验证（强制）

每批采集完成后，立即抽检 **≥10%** 的数据：

**验证项：**
1. JS 提取结果是否正确识别了型号（过滤掉非型号文本如账户号、封装等）
2. stock 是否>0
3. number 是否填的是 MOQ 而非价格档位数量

**发现错误：** 立即修正整批数据，重新提交

---

## 禁止事项

⚠️ 严禁将 bomman.com 的操作逻辑/ref/代码结构应用于其他网站  
⚠️ 严禁用 API 返回的 number 字段当作库存录入  
⚠️ 严禁用 API 返回的 number 当作 MOQ 录入（应填起订量MOQ）  
⚠️ 禁止用 web_fetch 采集圣禾堂数据，必须用浏览器JS提取  
⚠️ 禁止一次性批量采集超过3个型号
