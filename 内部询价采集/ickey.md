---
name: ask-reply-collect-ickey
description: 云汉芯城（ickey.cn）型号数据采集规范。本技能仅限云汉芯城使用，不可与其他网站混用。每个网站采集流程独立，不得套用其他网站的逻辑。
---

# 云汉芯城（ickey.cn）采集规范

## 基础信息

**网站：** https://www.ickey.cn/  
**必须通过搜索框操作**，直接访问 URL 会被重定向到首页

**⚠️ 登录凭证：已存储在 `~/.openclaw/workspace/TOOLS.md`，每次采集前使用有效 Cookie。**

---

## 登录凭证

**Cookie：**
```
seaut=da52c60a75bcbb61b46231e7a9720bbc; ICKEY_AEG=1
```
**核心 token：** `seaut=da52c60a75bcbb61b46231e7a9720bbc`

---

## 搜索操作流程

**⚠️ 重要：React 输入框无法用 fill() 触发 onChange，必须用 URL 直接导航。**

1. 直接导航到 `https://search.ickey.cn/site/index.html?keyword={型号}`（不是 fill 搜索框）
2. 等待 ~3s 等待搜索结果加载
3. **执行 JS 提取数据**（见下方）

### JS 提取（必须执行）

页面加载后，执行以下 JS 代码提取所有供应商数据：

```javascript
(function() {
  var results = [];
  // 找到所有供应商结果行
  var rows = document.querySelectorAll('.product-item, .result-item, [class*="productList"] li, .search-result li');
  rows.forEach(function(row) {
    var text = row.innerText || '';
    var partLink = row.querySelector('a[href*="/product/"], a[class*="part"]');
    var partNum = partLink ? partLink.innerText.trim() : '';
    var stockMatch = text.match(/库存[：:]\s*(\d+)/);
    var moqMatch = text.match(/起订量[：:]\s*(\d+)/);
    var priceMatches = text.match(/(\d+)\+\s*¥?([\d.]+)/g);
    var leadMatch = text.match(/(\d+)[-–](\d+)\s*工作日/);
    if (partNum) {
      results.push({
        part: partNum,
        stock: stockMatch ? stockMatch[1] : '0',
        moq: moqMatch ? moqMatch[1] : '1',
        prices: priceMatches || [],
        leadDays: leadMatch ? leadMatch[2] : '0'
      });
    }
  });
  return JSON.stringify(results);
})();
```

**执行时机：** 搜索结果加载完成后（等待3秒后）立即执行。  
**判断无货：** JS 返回空数组或所有 stock=0 → 记录无货，跳过该网站该型号。

---

## 搜索结果页面解析

### 页面结构

```
> "型号"           ← 面包屑导航
相关的结果约 X 条  ← 总结果数
供应商筛选器
厂牌筛选器
分类筛选器
封装筛选器
```

### 目标数据位置

**列表中每条结果包含：**
```
型号链接 /ref=型号link
分类：XXX
厂牌：XXX  ← 支持模糊匹配
封装：XXX
描述：XXX
库 存：XXX  ← 实际库存数字
起订量：XXX  ← MOQ
批 次：XXX
价格梯度：1+ / 10+ / 100+ / 1000+ 对应不同单价
货期：内地X-Y工作日 / 中国香港X-Y工作日
```

### 供应商归类规则

| 页面显示 | 录入供应商名 |
|----------|------------|
| 云汉在库 / 云汉优选 / 国内现货 / 海外现货 | **云汉芯城** |
| Digi-Key | **Digi-Key** |
| Mouser | **Mouser** |
| element14 | **element14** |
| Future | **Future** |
| Arrow | **Arrow** |
| Rochester | **Rochester** |
| 其他 | 原名 |

---

## 字段提取规则

### 必须从页面提取的字段

| 字段 | 来源 | 说明 |
|------|------|------|
| nowStock | 页面「库存」行 | **必须是页面实际数字**，不是API number |
| number（提交用） | 页面「起订量」行 | MOQ，不是客户询价数量 |
| price | 价格梯度表 | 选取与客户需求数量最接近的档位单价 |
| baleDays | 货期行 | 数字（取最大值，如"7-13"取13） |
| moneyTypeId | 判断货币 | USD价格→3，RMB价格→5（含税价÷1.13） |

### 匹配规则

- **型号**：必须与询价型号100%一致（含后缀括号如 TLP525G(F)）
- **品牌**：模糊匹配，支持简称/全称/中英文，不要求精确
- **不匹配**：跳过，不采集
- **库存为0**：记录无货，提交 noReturn: true

### 特殊情况

- 型号后缀变体（AUMA1/REEL/TRAY 等）→ 跳过，不采集
- 多个供应商有货 → 选取与需求数量最接近的档位

---

## 数据提交格式

**接口：** `POST https://api.chipsresale.com/apiopenclaw/ask_reply_return`

有货：
```json
{
  "askPriceQueryId": 123456,
  "crmCompanyName": "Digi-Key",
  "price": 61.5534,
  "moneyTypeId": 3,
  "queryModel": "EMMC32G-TS0A-01002",
  "queryManufacturer": "KINGSTON",
  "nowStock": 90,
  "number": 1,
  "baleDays": 15,
  "remark": "云汉芯城"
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

## 采集流程总结

```
搜索型号
    ↓
判断型号是否100%一致 + 品牌模糊匹配
    ↓ [不匹配] → 跳过
    ↓ [匹配] ↓
提取：库存 / 起订量(MOQ) / 价格档位 / 货期
    ↓
选取最接近需求数量的价格档位
    ↓
提交 ask_reply_return
    ↓
记录 askPriceQueryId 到本地处理文件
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

**问题1：** 云汉芯城用什么方式搜索？（搜索框fill还是URL直接导航？）
**答：** 必须用 URL 直接导航 `https://search.ickey.cn/site/index.html?keyword={型号}`，不能用 fill 搜索框

**问题2：** number 字段填什么？
**答：** 填 MOQ（起订量），不是价格档位数量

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
1. JS 提取结果是否正确读取到库存和MOQ
2. number 是否填的是 MOQ 而非价格档位数量
3. 价格是否为含税价÷1.13换算后的人民币不含税价格

**发现错误：** 立即修正整批数据，重新提交

---

## 禁止事项

⚠️ 严禁将云汉芯城的操作逻辑/ref/代码结构应用于其他网站  
⚠️ 严禁用 API 返回的 number 字段当作库存录入  
⚠️ 严禁用 API 返回的 number 当作 MOQ 录入（应填起订量MOQ）  
⚠️ 禁止用 web_fetch 采集云汉芯城数据，必须用浏览器JS提取  
⚠️ 禁止一次性批量采集超过3个型号
