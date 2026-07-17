---
name: "添加销售单"
description: 闲芯ERP销售单创建工作流：从客户开票资料/文件提取公司、联系人、电话、地址，结合用户文字模板，用 xx_cli sell add 创建销售单并回查验证。
version: "1.0.0"
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [xianxin, erp, xx-cli, sales-order, pdf]
    related_skills: [ocr-and-documents, xianxin-erp-upload-workflow]
---
# 闲芯ERP添加销售单 Skill

## 适用场景

当用户要求“根据客户信息/开票资料添加销售单”“帮我添加销售单”时使用。

用户通常会提供：

1. 一个客户资料附件，例如开票资料 PDF、图片、文档；里面通常有公司名称、地址、税号、开户行、账号、联系人、电话。
2. 一段销售单文字模板，例如：

```text
贸易类型：1=先款后货 / 2=分次结款 / 3=先货后款 / 4=同时款货
税率：0 或 13
型号明细：STM32F103C8T6，1000个，单价5.2，ST，批号24+
货币：人民币/美元
```

目标是用 `xx_cli sell add` 创建真实销售单，并用 `xx_cli sell show` 回查验证。

## 前置检查

1. 确认 `xx_cli` 可用：

```bash
~/bin/xx_cli --version
```

2. 如未安装或版本过旧，手动更新：

```bash
mkdir -p ~/bin
curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli
chmod +x ~/bin/xx_cli
```

3. 确认已登录正确账号。发送验证码：

```bash
~/bin/xx_cli login sendcode --mobile <手机号>
```

用户提供验证码后登录：

```bash
~/bin/xx_cli login login --mobile <手机号> --code <验证码>
```

注意：新版登录命令是 `login login`，不是旧版 `xx_cli login --mobile ...`。

## 销售单必填项

`xx_cli sell add` 最少需要：

| 参数 | 含义 | 来源 |
|---|---|---|
| `--company` | 客户公司名称 | 附件开票资料 |
| `--linkman` | 联系人姓名 | 附件开票资料 |
| `--trade-type` | 贸易类型 | 用户文字模板 |
| `--cess` | 税率 | 用户文字模板 |
| `--text` | 型号明细 | 用户文字模板 |

贸易类型：

```text
1 = 先款后货
2 = 分次结款
3 = 先货后款
4 = 同时款货
```

货币常用映射：

```text
人民币 = --money 5
美元   = --money 3
```

## 从附件提取客户资料

优先从附件中提取以下字段：

| 附件字段 | CLI 参数 |
|---|---|
| 公司名称 | `--company` |
| 联系人 | `--linkman`、`--deliver-person` |
| 手机/电话 | `--mobile`、`--tel`、`--deliver-tel` |
| 公司地址 | `--deliver-address` |

PDF 可用 PyMuPDF 提取：

```bash
python3 -m venv /tmp/pdfvenv
/tmp/pdfvenv/bin/pip install -q pymupdf
/tmp/pdfvenv/bin/python - <<'PY'
import fitz
p = '/path/to/file.pdf'
doc = fitz.open(p)
for i, page in enumerate(doc):
    print('--- page', i + 1, '---')
    print(page.get_text('text'))
PY
```

如果 PDF 损坏或不是标准 PDF，要明确告诉用户文件无法解析，并请用户重发；不要猜客户资料。

## 创建销售单

命令模板：

```bash
~/bin/xx_cli sell add \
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
```

执行后会返回类似：

```json
{
  "sellBillId": 3170
}
```

## 回查验证

创建后必须回查：

```bash
~/bin/xx_cli sell show --sell-bill-id <sellBillId> --format json
```

核对：

- 销售单编号 `sellBillCode`
- 客户公司 `crmCompanyName`
- 联系人 `crmLinkmanName`
- 贸易类型 `tradeTypeName`
- 税率 `cess`
- 货币 `moneyTypeName`
- 收货地址/联系人/电话
- 型号、品牌、批号、数量、单价、金额

## 订单主体处理

不要默认强行传 `--order-main`。

实测如果传入非法订单主体会报错：

```text
orderMain '...' 不在合法订单主体列表中
```

如果用户给了订单主体但 CLI 报这个错，可以去掉 `--order-main` 再创建，并在最终回复里说明 `orderMain` 为空。

## 税号、开户行、账号限制

开票资料里常见字段：

- 税号
- 开户行
- 银行账号

当前 `xx_cli sell add` 没有这些字段的对应参数。创建后 `sell show` 中：

```text
crmTaxNumber
crmBank
crmBankNumber
```

可能仍为空。这是 CLI 能力限制，不代表附件没有读取到。

## 最终回复格式

创建并回查后，回复用户：

```text
已创建销售单。
销售单编号：S-xxxx
销售单ID：xxxx
客户公司：...
联系人：...
贸易类型：...
税率：...
货币：...
收货地址：...
明细：
- 型号：...
- 品牌：...
- 批号：...
- 数量：...
- 单价：...
- 金额：...

注意：...
```

如 `orderMain` 为空或税号/银行资料无法写入，要单独说明。

## 完整示例

用户提供附件，提取出：

```text
公司名称：深圳市通能创科电子贸易有限公司
公司地址：深圳市福田区华强北街道华航社区华强北路2001号深纺大厦A座12层A1278室
联系人/电话：苏壮杰 13417033775
```

用户提供文字模板：

```text
贸易类型：2=分次结款
税率：13
型号明细：STM32F103C8T6，1000个，单价5.2，ST，批号24+
货币：人民币
```

执行：

```bash
~/bin/xx_cli sell add \
  --company "深圳市通能创科电子贸易有限公司" \
  --linkman "苏壮杰" \
  --trade-type 2 \
  --cess 13 \
  --money 5 \
  --mobile "13417033775" \
  --tel "13417033775" \
  --deliver-address "深圳市福田区华强北街道华航社区华强北路2001号深纺大厦A座12层A1278室" \
  --deliver-person "苏壮杰" \
  --deliver-tel "13417033775" \
  --text "STM32F103C8T6，1000个，单价5.2，ST，批号24+" \
  --format json
```

回查：

```bash
~/bin/xx_cli sell show --sell-bill-id <返回ID> --format json
```

## 检查清单

- [ ] 已提取附件客户信息，未猜测缺失字段
- [ ] 已把贸易类型、税率、货币、型号明细映射到 CLI 参数
- [ ] 未强行传非法 `--order-main`
- [ ] 已执行 `xx_cli sell add --format json`
- [ ] 已执行 `xx_cli sell show --format json` 回查
- [ ] 最终回复包含销售单编号、ID、客户、联系人、明细、金额和注意事项
