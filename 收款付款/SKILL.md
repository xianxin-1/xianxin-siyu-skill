---
name: "收款付款"
description: 闲芯ERP系统收付款 — 从邮箱提取付款/收款申请，通过xx_cli finance执行收付款
trigger: 用户提到"系统付款"、"操作付款"、"finance pay"、"付款单"、"系统收款"、"操作收款"、"到账查询"等
version: "1.0.0"
---
# 系统操作付款

从 claire@chipslinking.com 邮箱 Sandy 文件夹提取付款申请邮件，匹配 CLI 待付款记录，执行付款。

## 执行步骤

### 1. 连接邮箱，在 Sandy 文件夹找付款邮件

```python
import imaplib
imap = imaplib.IMAP4_SSL('imap.exmail.qq.com', 993)
imap.login('claire@chipslinking.com', 'BpqmXSADCPfpDEaQ')
imap.select('Sandy')
```

两种邮件标题格式，提取单号和金额：
- **有采购单号**：`申请付款（芯链芯）：B-3175  蜂巢电子科技有限公司  物料货款：186,557.35` → 单号=`B-3175`，金额=186557.35
- **无采购单号**：`付款审批：未税  ACPO26063177，USB2512B-AEZG-TR，2940  total：19110` → 单号=`ACPO26063177`，金额=19110

### 2. 用单号查询 CLI 待付款记录

```bash
xx_cli finance list --buy-code B-3175
# 或
xx_cli finance list --buy-code ACPO26063177
```

从返回结果获取：`payment-voucher-id`（付款编号）、`filiale-id`（分部）、确认金额一致。

### 3. 执行付款

```bash
xx_cli finance save --filiale-id 2 --payment-voucher-id 3804 --now-money 186557.35 --bank-id 9
```

银行选择规则：
| 分部 | 货币 | bank-id | 银行 |
|------|------|---------|------|
| 1（闲芯） | RMB | 8 | 中国银行深圳国贸支行 |
| 1（闲芯） | USD | 7 | 华侨永亨银行 |
| 2（芯划算） | RMB | 9 | 中国银行深圳国贸支行 |
| 2（芯划算） | USD | 10 | 华侨永亨银行 |

### 4. 验证付款完成

```bash
xx_cli finance list --buy-code B-3175
# 返回0条记录 = 付款成功
```

---

## 收款流程

### 1. 在 Sandy 文件夹找"到账查询"邮件

标题格式：`到账查询S-3147 全款1920rmb` 或 `到账查询S-3155 尾款177660rmb`

从标题提取销售单号 `S-XXXX`，金额参考标题中的数字。

### 2. 读邮件正文提取关键信息

正文（引用部分）格式如下：
```
到账查询
收款公司深圳市芯链芯数据技术有限公司
系统销售单号：S-3155
客户名称：深圳市驰芯世纪电子有限公司
到账金额：RMB177660
```

提取：`收款公司`、`销售单号`（S-XXXX）、`客户名称`、`到账金额`

### 3. 用销售单号查询 CLI 待收款记录

```bash
xx_cli finance gathering_list --sell-code S-XXXX
```

从返回结果获取：`gathering-voucher-id`（收款编号）、`filiale-id`（分部）、确认金额一致。

### 4. 执行收款

```bash
xx_cli finance gathering_save --filiale-id 1 --gathering-voucher-id 2894 --now-money 780 --bank-id 8
```

银行选择规则同付款。

### 5. 验证收款完成

```bash
xx_cli finance gathering_list --sell-code S-XXXX
# 返回0条记录 = 收款成功

---

## 注意事项
- 所有收付款邮件只在 **Sandy 文件夹** 找，不看收件箱
- 付款：邮件标题里的订单号（B-XXXX 或 ACPO...）= CLI 的"单据编号"，用 `--buy-code` 查询
- 收款：邮件标题/正文里的销售单号（S-XXXX），用 `--sell-code` 查询
- 执行前核对邮件金额与 CLI 查询金额是否一致
- 支持闲芯（分部1）和芯划算（分部2）
- 邮件中的金额单位以邮件正文中 `到账金额：` 后的实际值为准（RMB/USD）
