# 微信询盘上传命令参考

## 命令选择

| 意向 | 命令 | filiale | 含义 |
|------|------|---------|------|
| 客户求购（buy） | `internal-active-upload` | **2**（市场流通） | 客户主动问我们要料 |
| 我们推销（sell） | `internal-active-upload` | **3**（工厂库存） | 我们推料+客户有意向购买 |

## ⚠️ 为什么不用 `internal-passive-response`

`internal-passive-response` 的设计场景是：**响应系统中已存在的内部询价记录**（按型号精确匹配1周内的询价，回复有货/无货）。它不是"创建新记录"的命令。

我们的工作流是**从微信聊天创建新的询盘记录**，所以 buy 和 sell 都用 `internal-active-upload`，只是 filiale 不同。

## 上传判断规则

```
✅ 客户主动求购（有具体型号）→ 上传 filiale=2，不管有没有货
✅ 我们主动发料号 + 客户有意向购买 → 上传 filiale=3
❌ 纯闲聊/无具体型号/贷款推销 → 不上传
❌ 我们推了 + 客户只回"好"/"收到"/"无货" → 不上传（不代表想买）
```

## sell 意向判断标准（2026-06-16 收紧）

客户看了我们推的料号后，必须有**明确购买意向**才算 sell：

**✅ 算有意向：**
- 多少钱、什么价、怎么卖、报个价、发我报价
- 贵了、便宜点、能不能便宜（在议价=想买）
- 要、拿货、订货、下单
- 有货吗、能不能供
- 几天交、什么时候到、交期多久
- 考虑一下、评估中

**❌ 不算有意向：**
- 好、行、可以、收到（只是确认收到消息）
- 无货、没货、没有（说自己没货，不是想买我们的）
- 不是、不对

## 2026-06-16 教训

错误：join 客户求购 STM32F405RGT6，使用了 filiale=3（工厂库存）
正确：客户求购应该是 filiale=2（市场流通）
根因：memory 中有"到货入库 filiale=3"的条目，手动执行时条件反射用了 3

## 命令示例

```bash
# buy: 客户求购
xx_cli price internal-active-upload \
  --company "芯泰城科技" --name "彭先生" \
  --item "BUK98150-55A/CUF:1:NXP" \
  --filiale 2 --weixin szxianxin12

# sell: 我们推销+客户有意向
xx_cli price internal-active-upload \
  --company "驰芯世纪" --name "陈小姐" \
  --item "SMI130:20000:BOSCH" \
  --filiale 3 --weixin szxianxin12
```
