---
name: "添加采购单"
version: "1.0.0"
description: 闲芯ERP xx_cli 登录与型号上传流程
---
# 闲芯ERP xx_cli 上传流程

## 安装（Mac，推荐）
```bash
curl -fsSL https://api.chipsresale.com/api_cli/download/xx_cli_mac_install.sh | bash
```
安装后位于 `~/bin/xx_cli`，会自动配置 PATH。

**⚠️ 安装验证**：脚本内含 sudo 操作（下载到 `/usr/local/bin/`），非 TTY 环境（如 Hermes terminal）下 sudo 会静默失败，但脚本仍输出"安装完成"——实际只下载了 SKILL.md（44KB），二进制未更新。安装后务必检查：
```bash
ls -la ~/bin/xx_cli   # 确认日期是否刷新
xx_cli --version      # 确认版本号变化
```
**若未更新，使用下方"手动安装"方式直接下载到 ~/bin/（无需 sudo）。**

## 手动安装（Hermes terminal 推荐，无需 sudo）
```bash
mkdir -p ~/bin
curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli
chmod +x ~/bin/xx_cli
export PATH="$HOME/bin:$PATH"
```
下载URL：`https://api.chipsresale.com/api_cli/download/xx_cli`（约8.5MB ARM64 Mach-O）

## 登录
1. 发验证码：`xx_cli login sendcode --mobile <手机号>`
2. 用户去企业微信看验证码
3. 完成登录：`xx_cli login login --mobile <手机号> --code XXXX`

**注意**：2026.06.25+ 登录子命令是 `login login`，不是旧版 `xx_cli login --mobile ...`。

## 上传型号（internal-active-upload）
```bash
xx_cli price internal-active-upload \
  --company <客户昵称> \
  --filiale <BOM组: 1=工厂销售 / 2=市场流通 / 3=工厂库存> \
  --item "<型号>:<数量>:<厂商>"
```

**示例：**
```bash
xx_cli price internal-active-upload \
  --company "鸿柏源杨先生" \
  --filiale 2 \
  --item "FT232HL-REEL:392:FTDI"
```

## 查询库存（stock list）
```bash
xx_cli stock list \
  --model <型号名称，模糊匹配> \
  --page <页码，默认1> \
  --size <每页数量，默认10，最多50> \
  --start <开始时间 2006-01-02 或 2006-01-02 15:04:05> \
  --end <结束时间>
```

**示例：**
```bash
xx_cli stock list --model STM32 --page 1 --size 20
xx_cli stock list --start 2025-01-01 --end 2025-12-31
```

## 创建BOM报价单（bom）
支持两种模式：文件模式（上传Excel）和文本模式（直接传型号文本）

```bash
# 文件模式
xx_cli price bom \
  --company <对方公司名，必填> \
  --email <对方邮件，未填时交互提示> \
  --filiale <BOM组: 1=工厂销售 / 2=市场流通 / 3=工厂库存> \
  --file <Excel文件路径>

# 文本模式（可多次 --text）
xx_cli price bom \
  --company <对方公司名，必填> \
  --email <对方邮件，未填时交互提示> \
  --filiale <BOM组> \
  --text "<型号描述>" \
  --text "<型号描述>"
```

**示例：**
```bash
xx_cli price bom --company 测试公司 --email test@example.com --filiale 2 --text "STM32F103C8T6 100pcs" --text "ESP32 50pcs"
```

**bom 字段说明：**
| 字段 | 必填 | 说明 |
|------|------|------|
| `--company` | ✅ | 对方公司名 |
| `--email` | | 对方邮件地址，未填则交互提示 |
| `--filiale` | ✅ | BOM组：1=工厂销售 / 2=市场流通 / 3=工厂库存 |
| `--money` | | 货币类型，默认5=人民币（1=澳元 2=港币 3=美元 4=欧元 5=人民币）|
| `--name` | | 对方联系人姓名 |
| `--mobile` | | 对方手机号 |
| `--file` | | Excel文件路径（与--text二选一）|
| `--text` | | 型号描述文本（文本模式，可多次传入）|

## 三个命令区分
| 命令 | 用途 | 场景 |
|------|------|------|
| `price bom` | BOM报价单 | 对外发报价 |
| `price internal-active-upload` | 主动上传 | 录入型号等供应商回复（客户问我有没有） |
| `price internal-passive-response` | 被动回复 | 别人来问我回复有没有货 |
| `stock list` | 库存查询 | 按型号/时间查库存记录 |

## BOM组说明
- `1` = 工厂销售
- `2` = 市场流通（默认）
- `3` = 工厂库存

## 采购单/销售单模块（buy / sell）

需要 xx_cli 2026.06.25+。`buy add` 和 `sell add` 都是通过文本描述由 AI 自动解析型号、数量、单价等信息，属于真实创建单据入口，执行前必须确认参数，避免误建单。

### 添加采购单

**账号注意**：采购单和销售单可能使用不同 ERP 登录账号。用户已说明采购单账号使用手机号 `19536080312`；如当前登录态不是采购单账号，先执行：
```bash
xx_cli login sendcode --mobile 19536080312
# 用户提供验证码后：
xx_cli login login --mobile 19536080312 --code <验证码>
```

```bash
xx_cli buy add \
  --company <供应商名称> \
  --linkman <联系人姓名> \
  --trade-type <1=先款后货 3=先货后款 4=同时款货> \
  --cess <0=不含税 13=13%税率> \
  --text "<型号描述文本，可多次传入>" \
  [--order-main <下单主体>] \
  [--money <货币类型>] \
  [--email <邮箱>] [--mobile <手机>] [--tel <公司电话>] \
  [--money-freightage <运费>] [--money-other <其他费用>] \
  [--client-bill-code <供应商合同号>] [--bill-remark <单据描述>]
```

**采购单字段映射经验**：
- `货币：人民币` → `--money 5`；美元通常 → `--money 3`。
- 供应商银行信息（开户行、账号、联行号）当前 `buy add` 没有专门参数；不要丢弃，放入 `--bill-remark`，例如：`--bill-remark "开户行：招商银行深圳上步支行；账号：755...；联行号：308..."`。
- 创建后必须用返回的 `buyBillId` 回查：`xx_cli buy show --buy-bill-id <id> --format json`，确认采购单号、操作账号、贸易类型、税率、货币、总金额和型号明细。

### 用户文本/文件资料创建采购单工作流

当用户说“根据文件和文本信息添加采购单/重新添加采购单”，按这个流程执行：

1. **先确认登录账号**：采购单账号和销售单账号不同。采购单默认使用手机号 `19536080312` 登录（Lucky）。如果当前不是 Lucky，先发验证码登录：
   ```bash
   xx_cli login sendcode --mobile 19536080312
   xx_cli login login --mobile 19536080312 --code <用户给的验证码>
   ```
2. **字段映射**：
   - 名称/供应商名称 → `--company`
   - 联系人姓名 → `--linkman`
   - 贸易类型：`1=先款后货` → `--trade-type 1`；`3=先货后款` → `--trade-type 3`；`4=同时款货` → `--trade-type 4`
   - 税率：`13` → `--cess 13`；不含税 → `--cess 0`
   - 型号明细 → 原样放入 `--text`，让 CLI 的 AI 解析型号、数量、单价、品牌、批号
   - 货币：人民币 → `--money 5`；美元 → `--money 3`
   - 开户行/账号/联行号 → 拼到 `--bill-remark`，因为 `buy add` 无专门银行参数
3. **创建采购单**：
   ```bash
   xx_cli buy add \
     --company "<供应商名称>" \
     --linkman "<联系人姓名>" \
     --trade-type <1|3|4> \
     --cess <0|13> \
     --money <5=RMB,3=USD> \
     --text "<型号明细>" \
     --bill-remark "开户行：<开户行>；账号：<账号>；联行号：<联行号>" \
     --format json
   ```
4. **回查验证**：拿返回的 `buyBillId` 执行：
   ```bash
   xx_cli buy show --buy-bill-id <buyBillId> --format json
   ```
5. **最终汇报**：采购单号（如 `B-3186`）、ID、操作账号（如 Lucky）、供应商、联系人、贸易类型、税率、货币、总金额、型号明细、银行备注。若前一次用错账号已创建旧单，只说明新单号；是否删除旧单需用户明确要求后再执行 `buy list_del`。

常用辅助命令：`xx_cli buy list_order` 查询采购单订单列表，`xx_cli buy show --buy-bill-id <id>` 查看详情，`xx_cli buy list_model` 查询明细，`xx_cli buy list_download` 下载明细 Excel，`xx_cli buy list_del` 删除指定采购单。

### 添加销售单
```bash
xx_cli sell add \
  --company <客户公司名称> \
  --linkman <联系人姓名> \
  --trade-type <1=先款后货 2=分次结款 3=先货后款 4=同时款货> \
  --cess <税率整数> \
  --text "<型号描述文本，可多次传入>" \
  [--order-main <订单主体>] \
  [--money <货币类型>] \
  [--email <邮箱>] [--mobile <手机>] [--tel <公司电话>] \
  [--check-out-day <结账天数>] [--money-back <返款金额>] \
  [--money-freightage <运费>] [--money-other <其他费用>] \
  [--client-bill-code <客户单据编号>] [--freightage-type <发货方式>] \
  [--deliver-address <收货地址>] [--deliver-person <收货人>] [--remark <备注>]
```

常用辅助命令：`xx_cli sell list_order` 查询销售单订单列表，`xx_cli sell show --sell-bill-id <id>` 查看详情，`xx_cli sell list_model` 查询明细，`xx_cli sell list_download` 下载明细 Excel，`xx_cli sell list_del` 删除或重做指定销售单。

### 用户模板 + 开票资料创建销售单工作流

当用户说“根据客户信息/开票资料添加销售单”，通常会同时提供附件（PDF/图片/文档）和如下文字模板：

```text
贸易类型：1=先款后货 / 2=分次结款 / 3=先货后款 / 4=同时款货
税率：0 或 13
型号明细：STM32F103C8T6，1000个，单价5.2，ST，批号24+
货币：人民币/美元
```

**执行步骤：**
1. 先从附件提取客户资料：公司名称、联系人、手机号/电话、公司地址。PDF 优先用 PyMuPDF；如果文件损坏或不是 PDF，要明确说明并请用户重发，不要猜。
2. 把模板转成 CLI 参数：
   - `贸易类型` → `--trade-type`（1/2/3/4）
   - `税率` → `--cess`（0/13）
   - `型号明细` → 原样放入 `--text`，让 CLI 的 AI 解析型号/数量/单价/品牌/批号
   - `货币`：人民币 → `--money 5`；美元 → 通常 `--money 3`
3. 从附件映射客户字段：
   - 公司名称 → `--company`
   - 联系人 → `--linkman`、`--deliver-person`
   - 手机/电话 → `--mobile`、`--tel`、`--deliver-tel`
   - 公司地址 → `--deliver-address`
4. 除非用户明确要求且已知合法值，否则不要强行传 `--order-main`。实测非法主体会报错：`orderMain ... 不在合法订单主体列表中`；去掉 `--order-main` 可正常创建。
5. 执行 `xx_cli sell add ... --format json` 创建销售单。创建后必须用返回的 `sellBillId` 执行 `xx_cli sell show --sell-bill-id <id> --format json` 回查验证。
6. 最终回复用户：销售单编号（如 `S-3170`）、ID、客户、联系人、贸易类型、税率、货币、收货信息、型号明细、金额；如果 `orderMain` 为空或税号/银行资料无法通过 CLI 写入，要单独说明。

**命令模板：**
```bash
xx_cli sell add \
  --company "<附件中的公司名称>" \
  --linkman "<附件中的联系人>" \
  --trade-type <1|2|3|4> \
  --cess <0|13> \
  --money <5=RMB,3=USD> \
  --mobile "<手机号>" \
  --tel "<电话>" \
  --deliver-address "<地址>" \
  --deliver-person "<联系人>" \
  --deliver-tel "<电话>" \
  --text "<型号明细>" \
  --format json

xx_cli sell show --sell-bill-id <sellBillId> --format json
```

**注意：**开票资料里的税号、开户行、账号目前 `xx_cli sell add` 没有对应参数；创建后 `sell show` 里的 `crmTaxNumber/crmBank/crmBankNumber` 可能仍为空，这是 CLI 能力限制，不代表附件没读取到。

## 财务付款模块（finance）

需要 xx_cli ≥ 2026.06.17 版本。支持闲芯（分部1）和芯划算（分部2）。2026.06.25+ 命令名是 `payment_list/payment_save`、`gathering_list/gathering_save`（旧版文档里的 `list/save` 已改名）。

### 查询待付款记录
```bash
xx_cli finance payment_list [--payment-type 0] [--company 公司名] [--buy-code 采购单号]
```
| 参数 | 说明 |
|------|------|
| `--payment-type` | -1=全部（默认），0=未付，2=已付部分 |
| `--company` | 公司名（模糊匹配） |
| `--buy-code` | 采购单号（精准匹配） |
| `--voucher-code` | 付款单号（精准匹配） |
| `--pay-start / --pay-end` | 约定付款日期范围（2006-01-02格式） |
| `--page / --size` | 分页（默认50条/页，最多100） |

返回字段：分部、付款编号(payment-voucher-id)、付款单号、公司名、单据编号、总金额、已付款、待付款、货币、单据类型、状态、约定付款日期、开票、创建时间。

### 查询银行账户
```bash
xx_cli finance bank_list --filiale-id <分部编号>
```
- `--filiale-id` 必填（1=闲芯，2=芯划算）
- 返回：银行编号(bank-id)、银行名称、账号、货币类型
- 银行编号 -1 = 未通过银行账户

**已知银行账户：**
| 分部 | 编号 | 银行 | 货币 |
|------|------|------|------|
| 1 | 7 | 华侨永亨银行 | USD |
| 1 | 8 | 中国银行深圳国贸支行 | RMB |
| 1 | 14 | 渣打银行 | USD |
| 2 | 6 | 人民币现金 | RMB |
| 2 | 9 | 中国银行深圳国贸支行 | RMB |
| 2 | 10 | 华侨永亨银行 | USD |
| 2 | 13 | 渣打银行 | USD |

### 执行付款
```bash
xx_cli finance payment_save \
  --filiale-id <分部编号> \
  --payment-voucher-id <付款凭证编号> \
  --now-money <本次付款金额> \
  [--bank-id <银行编号>] \
  [--bill-type-id <单据类型>] \
  [--remark <备注>]
```
| 参数 | 必填 | 说明 |
|------|------|------|
| `--filiale-id` | ✅ | 从 finance payment_list 获取的分部编号 |
| `--payment-voucher-id` | ✅ | 从 finance payment_list 获取的付款编号 |
| `--now-money` | ✅ | 本次付款金额（>0） |
| `--bank-id` | | 银行编号（-1=不指定，默认） |
| `--bill-type-id` | | 10=采购入库（默认）11=销售退货 12=分公司调货 16=生产流程 |
| `--remark` | | 备注 |

### 付款操作完整流程
```
1. finance payment_list --payment-type 0  → 获取待付款记录（payment-voucher-id + filiale-id）
2. finance bank_list --filiale-id X  → 确认该分部可用银行
3. finance payment_save --filiale-id X --payment-voucher-id Y --now-money Z --bank-id B  → 执行付款
```

### 付款单邮件提取（配合邮箱使用）
- 邮箱：`claire@chipslinking.com` / `BpqmXSADCPfpDEaQ`
- IMAP：`imap.exmail.qq.com`（993，SSL）
- 发件人：`sandy@chipslinking.com`（财务）
- 提取逻辑：从 sandy 的邮件中解析付款指令（公司名、金额），匹配 finance payment_list 记录后执行 payment_save

## CRM 客户管理模块（crm）

需要 xx_cli ≥ 2026.06.17 版本。

### 查询我的联系人邮件列表
```bash
xx_cli crm my_linkman_mail [--page N] [--size N(max50)] [--company 模糊匹配] [--name 模糊匹配] [--email 模糊匹配]
```

**⚠️ 重要限制：**
- `allCount` 返回的是 **整个公司** 的联系人总数（约 16912），**不是**当前登录账号名下的数量。
- 实际返回的只有当前登录账号 **名下分配** 的联系人，通常远少于 allCount。
- 分页会频繁出现空页和超时，批量导出全部 16912 条不现实。
- 清洗 QQ 邮箱后，一个账号名下可用联系人数可能极少（如个位数）。
- 如需更多联系人，需切换账号或通过 EC CRM API 获取。

## 注意事项
- 登录态有效期约1年
- 验证码在企业微信里查看
- 上传的型号会在系统里等供应商回复
- `--format json` 可切换为 JSON 输出格式
