---
name: ask-reply-collect-findchips
description: Findchips.com 型号数据采集规范。本技能仅限 Findchips 使用，不可与其他网站混用。每个网站采集流程独立，不得套用其他网站的逻辑。
---

# Findchips.com 采集规范

## 基础信息

**网站：** https://www.findchips.com/
**无需登录**，公开聚合平台，直接搜索

**搜索方式：** 直接访问 URL `https://www.findchips.com/search/{型号}` 即可，无需操作搜索框

---

## 搜索操作流程

1. 直接导航到 `https://www.findchips.com/search/{型号}`
2. 等待页面加载完成（约 2-3s）
3. **必须先执行 JavaScript 提取（见下方），严禁直接用 snapshot 人肉读数**
4. 滚动查看所有分销商的搜索结果（作为 JS 提取的辅助验证）

### ⚠️ 必须用 JavaScript 提取数据

页面加载完成后，**必须**执行以下 JS 代码提取所有分销商的库存和价格数据：

```javascript
(function() {
  var rows = document.querySelectorAll('table tr');
  var results = [];
  rows.forEach(function(row) {
    var cells = row.querySelectorAll('td');
    if (cells.length >= 5) {
      var partLink = cells[0].querySelector('a');
      var mfr = cells[1].textContent.trim();
      var stock = cells[3].textContent.trim();
      var price = cells[4].textContent.trim();
      var disti = row.querySelector('h2, h3');
      var distiName = disti ? disti.textContent.trim().replace(' logo', '').replace(' Authorized Distributor', '').replace(' ECIA (NEDA) Member', '').replace(' Member', '').replace('Independent Distributor', '').replace('Authorized Distributor', '').trim() : '';
      if (partLink && partLink.textContent.trim()) {
        results.push({
          part: partLink.textContent.trim(),
          disti: distiName,
          mfr: mfr,
          stock: stock,
          price: price
        });
      }
    }
  });
  return JSON.stringify(results, null, 2);
})();
```

**执行流程：**
1. 在页面加载完成后，先执行 JS 提取
2. 检查返回结果是否包含所有分销商数据
3. 如 JS 提取成功（返回多条记录），使用 JS 数据作为主要依据
4. 如 JS 提取失败或数据异常，才降级到 snapshot 人肉读取
5. **严禁跳过 JS 提取步骤直接人肉读数**

---

## 搜索结果页面解析

### 页面结构

Findchips 是聚合平台，同一型号显示来自多个分销商的结果：

**分销商示例：**
- Arrow Electronics（授权分销商）
- element14（授权分销商）
- Mouser Electronics（授权分销商）
- Verical（授权分销商）
- Quest Components（独立分销商）
- Rochester Electronics（独立分销商）

### 每条结果包含字段

| 字段 | DOM 位置 | 说明 |
|------|----------|------|
| 型号 | cell 第一个链接 | 必须与询价型号100%一致 |
| 分销商编号 | DISTI # xxx | 分销商自己的料号 |
| 品牌/制造商 | Manufacturer cell | 模糊匹配，支持简称/全称/中英文 |
| 描述 | Description cell | 包含封装、批次等信息 |
| 库存 | Stock cell | **实际库存数字**（非所有库存之和） |
| 价格梯度 | Price cell | 列表形式：数量 + 单价 |
| 起订量(MOQ) | Min Qty | **不是客户询价数量** |
| 货期 | Lead time | 如 "14 Weeks" |

### 库存提取规则

库存显示格式：**"区域 - 数量"**，如：
- `Europe - 261000`
- `Americas - 813000`
- `21780`（无区域前缀）

取逗号或" - "后面的数字作为 `nowStock`。

**⚠️ 注意**：Findchips 会显示多个分销商的库存，每个分销商的库存是独立的，需分别提取。

### 价格提取规则

价格以价格梯度表呈现，格式：`数量 单价`，如：
- `15000 $0.0061` → 15000+ 件，单价 $0.0061
- `1000 $0.0100 500 $0.0200 100 $0.0200` → 三档价格

**⚠️ 价格档位数量 ≠ MOQ：**
- `266 $28.8645` 表示"266件起才能享受$28.8645的单价"，266 是**价格档位门槛**，不是 MOQ
- MOQ（最小起订量）必须从页面 **"Min Qty:"** 字段提取，**独立于价格档位**
- 两者必须严格区分：price 字段填价格档位对应的单价；number 字段填 Min Qty（最小起订量）

**选取规则：**
1. 找到与客户需求数量**最接近**的数量档位
2. 该档位的单价即为提交 price
3. **number 字段必须填 Min Qty（页面标注的最小起订量），不是价格档位数量**
4. **不跳过不满足客户需求数量的分销商，全部采集**
5. 例：客户询价 500 件，MOQ=1，价格档位为 266+ $28.8645 / 128+ $30.2390
   - 选 266+ 档（最接近500）→ price = 28.8645
   - number = **Min Qty 值（1）**，不是 266

### 供应商名称（crmCompanyName）

| 分销商 | 提交供应商名 |
|--------|-------------|
| Arrow Electronics / Arrow | Arrow |
| element14 | element14 |
| Mouser Electronics / Mouser | Mouser |
| Verical | Verical |
| Quest Components | Quest |
| Rochester Electronics | Rochester |
| 授权分销商（Authorized Distributor） | 取分销商名称 |
| 独立分销商（Independent Distributor） | 取分销商名称 |

### 货期（baleDays）

从 `Lead time: X Weeks` 提取数字 X。

若显示为范围（如 `3-5 Weeks`），取**最大值** 5。

---

## 字段提取规则

### 必须从页面提取的字段

| 字段 | 来源 | 说明 |
|------|------|------|
| nowStock | Stock cell | **页面实际库存数字** |
| number（提交用） | Min Qty | MOQ，**不是客户询价数量** |
| price | Price cell | 最接近需求数量的价格档位单价 |
| baleDays | Lead time | 数字（周数） |
| moneyTypeId | 货币 | USD → **3**（Findchips 所有价格均为 USD） |
| queryModel | 型号 | 必须100%一致 |
| queryManufacturer | 品牌 | 模糊匹配 |

### 货币与价格提交规则（重要！！！）

Findchips 所有价格均为 **USD**。

提交时 moneyTypeId=3 必须对应**原始美元数字**，不允许换算后再提交。

**正确做法：**
- moneyTypeId=3 → price 填原始美元数字，如 `$4.30` → `price: 4.30`
- moneyTypeId=5 → price 填人民币数字（已换算）

**⚠️ 禁止行为：**
- moneyTypeId=3 却填入换算后的人民币价格（如 27.82）
- 这会导致系统把人民币价格当作美元处理，价格完全错乱

### 匹配规则

- **型号**：必须与询价型号100%一致（含后缀括号如 TLP525G(F)）
- **品牌**：模糊匹配，支持简称/全称/中英文，不要求精确
- **型号后缀变体**（AUMA1/REEL/TRAY 等）→ 跳过，不采集
- **不匹配**：跳过，不采集

### 特殊情况

- **单个供应商 stock=0**：记录为无货（不提交 noReturn，其他渠道可能有货）
- **有货的供应商**：正常提交数据
- 多个分销商有货 → 每个分销商**分别提交**一条记录
- 有数据的全部上传，不选最优，**每个分销商有货就单独提交一条**
- **不跳过不满足客户需求数量的分销商**，全部采集最接近需求数量的档位价格
- **一个分销商 → 一条提交记录**，不要合并、不要只挑一条

---

## 数据提交格式

**接口：** `POST https://api.chipsresale.com/apiopenclaw/ask_reply_return`

有货：
```json
{
  "askPriceQueryId": 123456,
  "crmCompanyName": "Quest",
  "price": 28.8645,
  "moneyTypeId": 3,
  "queryModel": "MT25QL02GCBB8E12-0SIT",
  "queryManufacturer": "Micron",
  "nowStock": 345,
  "number": 1,
  "baleDays": 0,
  "remark": "Findchips"
}
```

**⚠️ 注意：** `number` = Min Qty（最小起订量，页面标注），不是价格档位数量（如 266+ 中的 266）。上述例子中：价格档位 266+ 对应 $28.8645，但 Min Qty=1，所以 number=1。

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
直接导航到 https://www.findchips.com/search/{型号}
    ↓
页面加载完成
    ↓
★ 【必须】执行 JavaScript 提取所有分销商数据
    ↓ [JS提取成功] ↓
基于 JS 数据解析所有分销商结果
    ↓ [JS提取失败] → 降级到 snapshot 人肉读取（不跳过JS步骤）
对每个分销商标记为候选
    ↓ [全部无匹配] → 提交无货
    ↓ [有匹配] ↓
提取：型号 / 品牌 / 库存 / MOQ / 价格梯度 / 货期
    ↓
型号100%一致 + 品牌模糊匹配
    ↓ [不匹配] → 跳过
    ↓ [匹配] ↓
选取**最接近需求数量**的价格档位
    ↓
不跳过任何分销商，全部采集
    ↓
一个分销商（供应商） → 一条提交记录（不要合并，不要只挑最优）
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

**问题1：** Findchips 搜索用 /search/ 还是 /detail/ 结尾的 URL？
**答：** 必须用 `/search/{型号}`，不能用 `/detail/{型号}`（detail页需登录才显示数据）

**问题2：** number 字段填什么？
**答：** 填 Min Qty（页面标注的最小起订量），不是价格档位数量

**问题3：** Findchips 有多个分销商有货，应该怎么提交？
**答：** 一个分销商 = 一条提交记录，不合并、不只挑最优，全部采集

---

### 采集中：每次最多3个型号

- 每次同时打开的标签页不超过 **3个**
- 超过3个会导致标签目标ID快速失效、数据丢失
- 3个采完提交后，再开下一批

---

### 采集后：抽检验证（强制）

每批采集完成后，立即抽检 **≥10%** 的数据：

**验证项：**
1. JS 提取结果是否与页面 snapshot 一致
2. number 是否填的是 Min Qty 而非价格档位数量
3. 库存是否为实际数字（无"区域 - "前缀混淆）

**发现错误：** 立即修正整批数据，重新提交

---

## 禁止事项

⚠️ 严禁将 Findchips 的操作逻辑应用于其他网站  
⚠️ 严禁用 API 返回的 number 字段当作库存录入  
⚠️ 严禁用 API 返回的 number 当作 MOQ 录入（应填 Min Qty）  
⚠️ 严禁跳过不满足需求数量的分销商，采集全部  
⚠️ 严禁用第一个价格档位代替最接近需求数量的档位  
⚠️ 严禁跳过 JavaScript 提取步骤直接用 snapshot 人肉读数  
⚠️ 严禁不执行 JS 提取就凭记忆/估算填写库存数字  
⚠️ 严禁用 /detail/ 页面（需登录，无数据），必须用 /search/ 页面  
⚠️ 禁止一次性批量采集超过3个型号
