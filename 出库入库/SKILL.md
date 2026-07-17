---
name: "出库入库"
version: "1.0.0"
description: "闲芯ERP出入库操作流程"
---
# 闲芯ERP 出入库 — 操作手册

## 📁 文件说明

| 文件 | 用途 |
|------|------|
| `install_xx_cli.sh` | 一键安装闲芯ERP CLI 工具（免sudo） |
| `scan.py` | 扫描邮箱出入库通知，提取型号/数量/品牌 |
| `01-出入库流程.md` | 入库+出库完整流程 skill（命令参考） |
| `02-入库判断逻辑.md` | 入库判断逻辑 + 复盘教训 |
| `03-邮箱解析技术细节.md` | 邮箱连接/文件夹/附件解析技术细节 |
| `04-IMAP批量扫描技巧.md` | IMAP 性能优化和坑点 |

## 🚀 快速开始

### 1. 安装 CLI
```bash
bash install_xx_cli.sh
```

### 2. 登录 ERP
```bash
~/bin/xx_cli sendcode --mobile 你的手机号
# 企业微信收验证码
~/bin/xx_cli login --mobile 你的手机号 --code 验证码
```

### 3. 扫描邮件
```bash
python3 scan.py               # 今天入库+出库
python3 scan.py --days 7      # 最近7天
python3 scan.py --inbound     # 只看入库
python3 scan.py --outbound    # 只看出库
```

---

## 📦 入库流程

```
deliver030@roadsimple.net 到货通知邮件
    ↓
Lucky文件夹 → 解析 .xlsx（AA=型号, L=数量, Z=品牌）
路迪森宝文件夹 → 正则提取正文
    ↓
xx_cli storeroom bill_in_list --model <型号>
    ↓
有记录 → bill_in_save
无记录 → price internal-active-upload --company "深圳市芯链芯数据技术有限公司" --filiale 3
```

### 入库命令
```bash
# 查记录
xx_cli storeroom bill_in_list --model <型号> --format json

# 入库（注意 --op-filiale-id 取返回的 opFilialeId）
xx_cli storeroom bill_in_save \
  --op-filiale-id <opFilialeId> \
  --in-bill-id <inBillId> \
  --inventory-id <inventoryId> \
  --this-number <数量>

# 无采购单时直接上传库存
xx_cli price internal-active-upload \
  --company "深圳市芯链芯数据技术有限公司" \
  --filiale 3 \
  --item "<型号>:<数量>:<品牌>"
```

---

## 📤 出库流程

```
wms01@roadsimple.net WMS出货通知
    ↓
INBOX → 解析 .xls 出库报表（主题含 SR No #GCB...）
    ↓
xx_cli storeroom bill_out_list --sell-code <销售单号>
    ↓
xx_cli storeroom bill_out_info --out-bill-id <编号> --filiale-id <分部>
    ↓
xx_cli storeroom bill_out_express_list
    ↓
xx_cli storeroom bill_out_express_save 确认发货
```

### 出库命令
```bash
# 查出库单
xx_cli storeroom bill_out_list [--sell-code <销售单号>]

# 查未出库明细
xx_cli storeroom bill_out_info --out-bill-id <编号> --filiale-id <分部>

# 查快递公司
xx_cli storeroom bill_out_express_list

# 确认发货
xx_cli storeroom bill_out_express_save \
  --out-bill-id <编号> \
  --filiale-id <分部> \
  --express-id <快递编号> \
  --express-number <快递单号> \
  --list '[{"inventoryId":1,"storeroomId":2,"number":10}]'
```

---

## ⚠️ 关键注意事项

1. **`--op-filiale-id`** 从 `bill_in_list` 返回的 `opFilialeId` 取值，不同入库单分部不同
2. **每个型号必须单独查 `bill_in_list`**，不能凭印象跳过
3. **判断顺序**：先 bill_in_list → 有记录 bill_in_save → 无记录 internal-active-upload
4. **入库邮件**：只看 `deliver030@roadsimple.net`
5. **出库邮件**：只看 `wms01@roadsimple.net`
6. **CLI 更新**：`curl -fsSL https://api.chipsresale.com/api_cli/download/xx_cli_mac_install.sh | bash`

## 📧 邮箱信息

| 项目 | 值 |
|------|-----|
| 邮箱 | claire@chipslinking.com |
| 密码 | BpqmXSADCPfpDEaQ |
| IMAP | imap.exmail.qq.com:993 (SSL) |
