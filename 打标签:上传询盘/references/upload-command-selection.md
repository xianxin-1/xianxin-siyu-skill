# 询盘上传命令选择指南

## 核心规则

两个命令本质都是「客户买，我们卖」，区别仅在**谁先发起**：

| 场景 | 命令 | filiale |
|------|------|---------|
| 客户主动发需求（客户先问） | `internal-active-upload` | 2（市场流通） |
| 我们推销 + 客户回复具体价格（我们先推） | `internal-passive-response` | — |

## 判断流程

```
1. 聊天中是否提到具体型号？
   NO → 不上传
   YES ↓

2. 谁先发起？
   客户先问（"有货吗"/"多少钱"/"求购XXX"）→ internal-active-upload --filiale 2
   我们先推型号 ↓

3. 客户是否回复了具体价格数字？
   YES（如 "9含税"/"0.35"/"8块"）→ internal-passive-response
   NO（只回"好"/"收到"/"无货"/"没兴趣"）→ 不上传
```

## 真实案例（2026-06-15~18）

### ✅ 用 internal-active-upload（客户先问）

| 客户 | 对话 | 上传 |
|------|------|------|
| 铧中科技 | 客户："有现货没有" MCP2542FD-E/SN | ✅ active-upload --filiale 2 |
| 汐嘉圣科技 | 客户："XC7Z045 什么价格" | ✅ active-upload --filiale 2 |
| join | 客户："求购 STM32F405RGT6 10k 16.3含税" | ✅ active-upload --filiale 2 |
| wendy | 客户："5CEFA2F23I7N 这个货还在吗" | ✅ active-upload --filiale 2 |

### ✅ 用 internal-passive-response（我们先推+客户回具体价格）

| 客户 | 对话 | 上传 |
|------|------|------|
| S驰芯世纪 | Mige推TI型号 → 客户回"PCA9306DCUR 0.35" | ✅ passive-response |
| 缔豪科技@严总 | Mige推ICM-42670-P → 客户回"9含税" | ✅ passive-response |
| join | Mige推ICM-42670-P → 客户回"8含税" | ✅ passive-response |

### ❌ 不上传（我们推+客户无具体价格）

| 客户 | 对话 | 结果 |
|------|------|------|
| 驰芯世纪@陈小姐 | Cleo推ICM-42670-P → 客户："开价的没兴趣" | ❌ 不上传 |
| 欣达蔡总 | Emily推打包Excel → 客户未回复 | ❌ 不上传 |
| S驰芯世纪 | 延续谈价 → 客户回"好的" | ❌ 不上传（"好的"不算） |

## ⚠️ 易混淆场景

**客户问交期但没给价格：**
- 驰芯世纪@陈小姐 问"货期几天" → 有购买意向但没给价格
- 按最新规则：我们先推+客户没回具体价格 = **不用 passive-response**
- 但客户确实表现了兴趣 → 可用 `internal-active-upload --filiale 2` 记录

**客户说"贵了"但没还价：**
- 只说"贵了"没给目标价 → 不触发 passive-response
- 说"贵了，最多8块" → 给了价格 → 触发 passive-response

## 注意事项

- **`internal-active-upload` 用 `--name` 和 `--item`**：`--name` 是联系人名，`--item` 重复传可上传多个型号
- **`internal-passive-response` 不接受 `--name`**：只用 `--model <型号> --company <公司名> --price <价格> --money 5`。联系人和数量自动从询价记录中匹配。例：`xx_cli price internal-passive-response --model K4B2G1646F-BYMA --company "深圳市厚兴科技有限公司" --price 48 --money 5 --weixin xianxin50 --format json`
- **filiale 统一 2**：不再区分 buy/sell 不同 filiale
