# RFQ 供应商邮箱保存与域名归属规则

## 历史邮箱保存位置

每次工厂销售组 RFQ 任务都应在日期工作目录保存两类 CSV：

```text
~/Desktop/xx_cli_test_YYYY-MM-DD/factory_sales_today_aggregated.csv
~/Desktop/xx_cli_test_YYYY-MM-DD/rfq_supplier_groups_cleaned.csv
```

`factory_sales_today_aggregated.csv` 按型号保存原始采集结果：

```text
netCOMPONENTS邮箱
netCOMPONENTS供应商
netCOMPONENTS状态
ic.net.cn邮箱
ic.net.cn供应商
ic.net.cn状态
```

`rfq_supplier_groups_cleaned.csv` 保存实际发信用的去重/聚合结果：

```text
来源
供应商
收件邮箱
型号数
型号列表
邮件主题
邮件正文
```

当用户问“历史邮箱有没有保存”“查某个供应商/邮箱/型号历史”时，优先查：

```text
~/Desktop/xx_cli_test_*/factory_sales_today_aggregated.csv
~/Desktop/xx_cli_test_*/rfq_supplier_groups_cleaned.csv
~/Desktop/xx_cli_test_*/rfq_send_log.csv
```

当前不是统一供应商邮箱库，而是按任务日期目录分散保存；如果用户要求长期复用，可再生成总表，例如：

```text
~/Desktop/rfq_supplier_email_history.csv
```

建议字段：日期、来源、型号、品牌、供应商、邮箱、客户、是否发送、是否退信、是否有报价、最后报价价格、备注。

## netCOMPONENTS 域名归属映射

Supplier 信息页可能一个供应商返回多个邮箱，同一页面的邮箱数量也可能大于供应商数量。清洗时不要按数组下标硬配供应商名，优先按域名或当前 supplierinfo 对应供应商归属。

常用映射：

```text
quotes@digikey.com                         -> DigiKey
@futureelectronics.com                     -> Future Electronics
Chaitra.G@FutureElectronics.com            -> Future Electronics - Asia
E_ServicesAsia@FutureElectronics.com       -> Future Electronics - Asia
@rutronik.com                              -> Rutronik
@pcxco.com                                 -> PCX, Inc.
@livewireinfo.com                          -> LWI Electronics Inc.
@arrowasia.com / @arrow.com                -> Arrow Electronics / Arrow regional office
netcomponentsrfq@arrow.com                 -> Arrow Electronics
@win-source.net                            -> Win Source Electronics, Inc.
@element14.com / @farnell.com              -> element14 / Farnell
@reboundeu.com                             -> Rebound Electronics
@velocityelec.com                          -> Velocity Electronics Corp.
@ttiinc.com / @tti.com                     -> TTI, Inc.
```

仍需过滤：

```text
quotes@newark.com
```

因为这是用户明确要求不发送的邮箱。其他 `quotes@...` 只有用户另行指定时才过滤。
