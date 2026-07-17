---
name: "发询价邮件"
version: "1.0.0"
description: 闲芯ERP内部工厂销售组 RFQ 自动化流程：用 xx_cli 拉取当天工厂销售组型号/品牌/数量，逐个在 netCOMPONENTS 采集 Sponsored Supplier 邮箱，生成 RFQ 邮件主题和正文，用腾讯企业邮箱按轮次发送询价，检查收件箱报价回复，将有效报价通过 xx_cli 内部被动回复-工厂销售回传，并推送企业微信机器人结果。
---
# 闲芯工厂销售组 RFQ 工作流

## 适用场景

当用户要把 **闲芯 ERP / xx_cli 的内部工厂销售组当天型号** 拿去外部询价时使用。完整流程包括：

1. 拉取当天工厂销售组数据。
2. 在 netCOMPONENTS 逐个型号搜索 Sponsored Results。
3. 点击 Supplier，采集 E-Mail RFQ 邮箱。
4. 生成 RFQ 邮件主题和正文。
5. 用腾讯企业邮箱发送询价邮件。
6. 检查收件箱回复是否有明确价格。
7. 将有效报价用 `xx_cli price internal-passive-response` 回复到内部被动回复-工厂销售。
8. 推送结果到企业微信机器人。

## 核心规则

- 使用 `~/bin/xx_cli`，必要时先更新：
  `curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli && chmod +x ~/bin/xx_cli`
- 只取用户指定日期；默认今天。不要自动扩日期；用户指定“7月6号任务”这类日期时，工作目录也按该日期命名（如 `xx_cli_test_2026-07-06`），不要误用当前日期。
- 工厂销售组是 `internal-active-list --group 1`；`--size` 最大只能 100，不要传 200。
- 任务中断或用户问“卡了吗/什么情况”时，先检查工作目录已有文件、CSV 状态列和后台进程日志，汇报当前阶段后从缺失部分继续；不要从头重跑已完成的 BOM 下载、netCOMPONENTS 或 IC交易网采集。
- 长流程每个阶段都要即时写回状态（BOM 文件、`factory_sales_today_aggregated.csv` 的 net/IC 状态、发送日志），便于中断后精准续跑。
- 浏览器 CDP 辅助脚本若放在 `/tmp`，可能在会话间消失；采集脚本应在运行前幂等创建/检查所需 helper，不要把缺少 `/tmp/cdp_utils_simple.py` 当作任务阻塞。
- netCOMPONENTS 必须用用户指定的 Chrome：
  `/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`
- 允许使用 `--remote-debugging-port=9222` / CDP 做单步元素定位、点击、读取页面；但不要写一口气高速批量采集脚本。用户偏好是“模拟人工一个个搜索采集”。
- 如果遇到 CAPTCHA，停止，让用户手动过验证码后再继续。
- 只采集 Sponsored Results 里的 Supplier；Additional Results 不采集邮箱。
- Supplier 弹窗里只采集 E-Mail RFQ 对应邮箱；电话等不需要。
- 后续 RFQ 发信过滤 `quotes@newark.com`，不发送。
- DigiKey 这类正文没有直接列价格、只给链接/登录查看的回复，忽略，不算有效报价。
- 只有正文明确出现价格才算有效报价。
- Skill 只保存可复用流程、规则、坑点和引用文件指针；不要在 SKILL.md 里保存某次任务的跑通明细、具体型号、报价结果或发送结果。

## 步骤 1：拉取当天内部工厂销售组数据

确认日期：

```bash
date '+%Y-%m-%d'
```

查询当天工厂销售组列表：

```bash
~/bin/xx_cli price internal-active-list \
  --group 1 \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --size 100 \
  --page 1 \
  --format json
```

字段里 `askPriceQueryGroupId` 是下载明细时的 BOM 组号。逐个下载：

```bash
~/bin/xx_cli price internal-active-download \
  --bom <askPriceQueryGroupId> \
  --output <workspace>/Group-<askPriceQueryGroupId>.xlsx
```

如遇 TLS timeout，重试即可。若下载/解析阶段被中断，先检查工作目录已有的 `Group-*.xlsx`，只补下载缺失的 BOM 文件，再解析；不要覆盖或重下已成功下载的文件。

解析 Excel，汇总至少保留这些列：

- 型号
- 品牌/厂商
- 数量
- 来源组号
- netCOMPONENTS邮箱
- netCOMPONENTS供应商
- 邮件主题
- 邮件正文
- RFQ发送状态
- 询价回复检查
- 询价回复价格
- 询价回复摘要

推荐工作目录：

```text
~/Desktop/xx_cli_test_YYYY-MM-DD/
```

输出：

```text
factory_sales_today_raw.csv
factory_sales_today_aggregated.csv
factory_sales_today.md
```

邮箱保存原则：每次任务必须把采集邮箱和清洗后发信邮箱本地持久保存；历史任务按日期目录分散保存，不要只依赖终端输出或临时日志。采集表 `factory_sales_today_aggregated.csv` 保存每个型号的 `netCOMPONENTS邮箱` / `ic.net.cn邮箱` 与供应商；清洗表 `rfq_supplier_groups_cleaned.csv` 保存最终发信用的 `来源` / `供应商` / `收件邮箱` / `型号列表`。当用户问历史邮箱是否有保存或要查历史供应商邮箱时，优先在 `~/Desktop/xx_cli_test_*/factory_sales_today_aggregated.csv` 与 `~/Desktop/xx_cli_test_*/rfq_supplier_groups_cleaned.csv` 中查找。

## 步骤 2：netCOMPONENTS 采集邮箱

打开用户指定 Chrome 后，使用 9222 连接当前浏览器标签页。

搜索 URL 模板：

```text
https://www.netcomponents.com/demo/result?SearchLogic=begins&filters=false&PSA=true&PartsSearched%5B0%5D.PartNumber=<URLENCODED_MODEL>
```

也可以在首页中间搜索框人工输入。搜索框元素：

```html
<input id="PartsSearched_0__PartNumber" name="PartsSearched[0].PartNumber" class="form-control searched-part typeahead">
```

Sponsored Results 表里 Supplier 列常见定位：

```js
// 表头
#trv_0 thead th:nth-of-type(14)

// 数据单元格，注意前面有隐藏列，所以不是视觉第 8 列
table.searchresultstable tbody tr td:nth-of-type(14)
```

不同型号页面可能表格数量/结构略不同；以页面文字 `Sponsored Results:` 下方的 Supplier 为准。若 `Sponsored Results: 0 line items found`，只出现 Additional Results，则该型号不采集邮箱。

对每个 Sponsored Supplier：

1. 点击 Supplier，或使用该行的 `data-id`/行参数进入 `#/demo/supplierinfo?...`。
2. 进入 `Supplier Information` 弹窗/层。
3. 找到 `E-Mail RFQ` 行对应邮箱。
4. 只记录邮箱。
5. 返回列表继续下一个 Supplier。

注意：同一个 Supplier 信息页可能返回多个邮箱，且邮箱数量不一定等于供应商数量；清洗时不要按邮箱数组位置硬配供应商名。应优先用邮箱域名或正在打开的 supplierinfo 页面对应供应商归属，例如 `quotes@digikey.com -> DigiKey`、`@futureelectronics.com -> Future Electronics`、`@rutronik.com -> Rutronik`、`@pcxco.com -> PCX`、`@livewireinfo.com -> LWI`。常见域名归属与历史邮箱保存/查询规则见 `references/supplier-email-storage-and-domain-mapping.md`。

写回表格：

- `netCOMPONENTS邮箱`：多个邮箱用 `; ` 分隔。
- `netCOMPONENTS供应商`：多个供应商用 `; ` 分隔。
- `netCOMPONENTS状态`：`已采集` / `无Sponsored Results` / `Sponsored无邮箱` 等。

## 步骤 3：采集源：IC交易网 ic.net.cn

详细元素定位、页面结构、验证码节奏见：`references/icnet-collection.md`。当前任务执行默认规则（默认两站都跑、IC交易网同标签、可见坐标定位、不保存跑通明细）见：`references/current-rfq-operating-rules.md`。型号含中文/描述后缀导致 IC交易网自动改写搜索词时，按 `references/icnet-model-normalization.md` 做核心型号校验，避免误报型号不匹配。本次实测修正后的同标签人工采集流程见：`references/icnet-human-same-tab-workflow.md`。本次进一步纠正的人工采集、搜索框防拼接、验证码和供应商/邮箱聚合发信规则见：`references/icnet-human-collection-pitfalls.md`。本次最新人工模拟点击修正、搜索框型号拼接坑、供应商过滤坑见：`references/icnet-human-click-collection.md`。如果 DOM 顺序混入隐藏供应商、顶部导航或平台入口，必须按 `references/icnet-visual-row-filtering.md` 的“可见元素 + 搜索结果表格区域 + 供应商列坐标”方式先定位候选，验证候选正确后再点击。IC交易网搜索结果页供应商必须用“可见坐标/结果区/供应商列”定位并先输出候选确认，避免误点隐藏链接、平台入口或顶部导航，见：`references/icnet-visible-coordinate-filtering.md`。

网站：

```text
https://www.ic.net.cn/
```

登录态缓存：

```text
/tmp/chrome-debug-9222
```

首次使用时让用户在这个 9222 Chrome 里登录一次。登录完成后不要保存 cookie/token 明文，只记录并复用同一个 `--user-data-dir=/tmp/chrome-debug-9222`。确认缓存文件存在即可：

```text
/tmp/chrome-debug-9222/Default/Cookies
```

打开方式：

```bash
open -a 'Google Chrome' 'https://www.ic.net.cn/'
```

若 `open` 没有打开到 9222 浏览器，可通过 Chrome DevTools Protocol 新建标签：

```bash
python3 - <<'PY'
import http.client
c=http.client.HTTPConnection('127.0.0.1',9222,timeout=5)
c.request('PUT','/json/new?https%3A%2F%2Fwww.ic.net.cn%2F',headers={'Host':'127.0.0.1:9222'})
print(c.getresponse().read().decode())
c.close()
PY
```

ic.net.cn 作为第二采集源时，沿用 netCOMPONENTS 的“代码+元素精准定位”原则，但速度必须更慢：

- 每个型号只采集前 **3 家真实供应商**（用户已从 5 家改为 3 家）。
- 点击供应商前必须先做只读定位验证：候选列表不得包含顶部导航、`ICGOO商城`、`库存无忧`、`创新优选`、当前型号链接、隐藏/DOM-only 备用供应商。日常任务中不要每个型号都向用户确认；只有候选异常、验证码、型号不匹配或用户特别要求时才停下来询问。若 `a.result_goCompany` 的 DOM 顺序与页面可见顺序不一致，按 `references/icnet-visual-row-filtering.md` 的可见坐标/行分组规则取前 3 家。
- 供应商列表中公司名和型号链接都可能是 `a.result_goCompany`，必须过滤掉等于/包含当前型号、或无中文的型号链接。
- 稳定采集方式：在已登录的 9222 Chrome 同一个浏览器标签中，模拟人工操作：点击搜索框 → 粘贴/输入型号 → 点击搜索 → 从结果页进入供应商 → 点击/进入联系方式 → 等待 `Email：` 出现后采集。不要反复新开/关闭浏览器标签或直接批量打开联系页，容易触发验证码。curl 未登录会跳转登录页，必须用登录态浏览器。
- 供应商之间至少等待 **35 秒**，型号之间至少等待 **90 秒**；该网站速度太快会出现验证码。
- 发现 `验证码` / `安全验证` / `请完成验证` 立即停止，等用户手动处理后再继续。
- 使用 9222 CDP 精准定位搜索框、结果列表、联系方式页；不要高速批量撞站。
- IC交易网不要用后台任务跑；必须前台、同一个浏览器标签、搜索框粘贴型号后点击搜索，模拟人工节奏。用户明确纠正：不要反复打开/关闭浏览器标签，容易触发验证码。
- 只采集邮箱，不写电话/传真。
- 供应商联系方式页必须等待加载完成再读取：至少等到正文出现 `Email：`/`邮箱` 或等满 45 秒；不能打开后几秒就读正文。用户已明确：IC交易网供应商一般都有邮箱，读不到邮箱优先怀疑页面未加载完整/未进正确联系方式页，而不是直接判定无邮箱。
- 采集结果新增列：
  - `ic.net.cn邮箱`
  - `ic.net.cn供应商`
  - `ic.net.cn状态`
- 后续 RFQ 发信时可合并两个来源邮箱并去重，同时继续过滤 `quotes@newark.com`。
- IC交易网供应商重复很多，发信前必须按 `供应商/邮箱` 清洗聚合；同一家供应商/同一个邮箱对应多个型号时，把多个型号汇总到同一封 RFQ 邮件里，不要一个型号一封反复骚扰。
- 不要把 ic.net.cn 的 cookie、token、密码写进 skill 或日志。
// 供应商公司名候选；注意型号链接也会混在里面，必须过滤
document.querySelectorAll('a.result_goCompany')
```

结果 URL 规律：

```text
https://www.ic.net.cn/search/<型号>.html
```

供应商公司名过滤示例：

```js
const companies = [...document.querySelectorAll('a.result_goCompany')]
  .filter(a => a.offsetWidth > 0 && a.offsetHeight > 0)
  .filter(a => a.innerText.trim())
  .filter(a => !/^BSS138/i.test(a.innerText.trim()))
```

后续把 ic.net.cn 作为第二采集源时，沿用 netCOMPONENTS 的原则，并遵守本次实测出的站点限制：

- 一个型号一个型号搜索，不高速批量撞站。
- IC交易网速度太快会出现验证码；必须使用慢速人工节奏：每个供应商间隔至少 **35 秒**，每个型号间隔至少 **90 秒**。
- 每个型号只采集前 **3 家真实供应商**（用户已从 5 家改为 3 家）。
- 点击供应商前必须先做只读定位验证：候选列表不得包含顶部导航、`ICGOO商城`、`库存无忧`、`创新优选`、当前型号链接、隐藏/DOM-only 备用供应商。日常任务中不要每个型号都向用户确认；只有候选异常、验证码、型号不匹配或用户特别要求时才停下来询问。若 `a.result_goCompany` 的 DOM 顺序与页面可见顺序不一致，按 `references/icnet-visual-row-filtering.md` 的可见坐标/行分组规则取前 3 家。
- 供应商列表中公司名和型号链接都可能是 `a.result_goCompany`，必须过滤掉等于/包含当前型号、或无中文的型号链接。
- 不要反复新开/关闭标签；优先在同一个 9222 Chrome 标签中完成搜索、进入供应商、点联系方式、返回结果页，再继续下一家。
- IC交易网批量采集应按型号即时写回 `ic.net.cn状态` / 邮箱 / 供应商；如果命令中断或用户问“卡了吗”，先读取 `factory_sales_today_aggregated.csv`，只从 `ic.net.cn状态` 为空的型号继续，不要重跑已完成型号或重新点页面浪费时间。
- 发现 `验证码` / `安全验证` / `请完成验证` 立即停止，并推送企业微信机器人提醒用户手动处理。
- 使用 9222 CDP 精准定位搜索框、结果列表、供应商联系方式。
- 搜索结果页点击公司名可能原地展开，也可能进入供应商主页；供应商主页导航栏里点击 `联系方式`，读取 `Email：` 后面的邮箱。
- 型号含中文品牌/描述后缀时（例如末尾带“三环”），IC交易网可能在 URL/title/text 中自动去掉中文，只保留 ASCII 核心型号；强校验应允许“原始型号去掉中文/多余描述后的核心查询词”命中页面。如果核心查询词页面明确显示 0 条结果，可把原始型号写为 `已复核无供应商结果`，不要因原始字符串不完全匹配而卡死。
- 只采集邮箱，不写电话/传真。
- 供应商联系方式页必须等待加载完成再读取：至少等到正文出现 `Email：`/`邮箱` 或等满 45 秒；不能打开后几秒就读正文。用户已明确：IC交易网供应商一般都有邮箱，读不到邮箱优先怀疑页面未加载完整/未进正确联系方式页，而不是直接判定无邮箱。
- 遇到“验证码/安全验证/请完成验证”立刻停止，等用户人工处理后再继续。
- 采集结果建议新增列：
  - `ic.net.cn邮箱`
  - `ic.net.cn供应商`
  - `ic.net.cn状态`
- 后续 RFQ 发信时可合并两个来源邮箱并去重，同时继续过滤 `quotes@newark.com`。
- IC交易网供应商重复很多，发信前必须按 `供应商/邮箱` 清洗聚合；同一家供应商/同一个邮箱对应多个型号时，把多个型号汇总到同一封 RFQ 邮件里，不要一个型号一封反复骚扰。
- 不要把 ic.net.cn 的 cookie、token、密码写进 skill 或日志。

更详细的 IC交易网 selectors、点击路径和已踩坑记录见 `references/ic-net-cn-collection.md`。

本次关于 IC交易网 RFQ 采集、验证码节奏、同标签人工搜索、邮箱加载等待、供应商/邮箱聚合清洗、以及“只发 IC交易网供应商”的发信规则，见 `references/icnet-rfq-collection-and-cleaning.md`。

## 步骤 4：生成邮件主题和正文

模板：

```text
主题：RFQ：MC9S08FL16CLC NXP 10K
正文内容：Dear Sales:
Please check and quote:
MC9S08FL16CLC    NXP    10K
```

写入两列，不要放一起：

- `邮件主题`
- `邮件正文`

生成规则：

```text
邮件主题 = RFQ：<型号> <品牌> <数量>
邮件正文 = Dear Sales:\nPlease check and quote:\n<型号>    <品牌>    <数量>
```

数量格式：

- 整千数量可转为 K，例如 `6000 -> 6K`，`12000 -> 12K`。
- 非整千保留原数，例如 `2300`、`6040`。

## 步骤 4：发送 RFQ 邮件

腾讯企业邮箱配置示例：

```text
邮箱：lucky@chipslinking.com
IMAP：imap.exmail.qq.com:993 SSL
SMTP：smtp.exmail.qq.com:465 SSL
```

先验证 IMAP/SMTP 登录。SMTP 发送使用 SSL 465。

发信规则：

- 来源默认规则：默认两个网站都跑并合并清洗（`netCOMPONENTS` + `ic.net.cn`）。只有用户明确指定“只跑 netCOMPONENTS”或“只跑 IC交易网/只发 IC交易网供应商”时，才单独使用指定来源；未指定时不要主动少跑某个网站。
- 发送前明确本轮发送来源：默认两者合并；用户指定“只发 IC交易网供应商”时，只能使用 `ic.net.cn邮箱`/`ic.net.cn供应商`，不要混入 netCOMPONENTS。
- 发信前必须清洗去重并按供应商/邮箱聚合：同一供应商/同一邮箱对应多个型号时，合并成一封 RFQ 邮件，避免重复骚扰。
- 发件内容使用清洗后的合并主题和正文；正文每行一个型号/品牌/数量。
- 每封间隔至少 60 秒。
- 过滤 `quotes@newark.com`，不发送。
- 记录发送日志；SMTP 中断可重发，`Mailbox not found`/`User unknown`/`access denied` 等无效邮箱不建议重发。
- 长时间发送（几十封、60 秒/封）期间用户问“进度/卡了吗”时，不要重启发送脚本；先查看后台进程状态和 `rfq_send_log.csv`，汇报总组数、已记录、成功、失败、剩余。等待初发全部结束后，只重发 `SMTPServerDisconnected` 这类可重试失败；不要重发已成功的邮箱。
- 回写/保留发送结果列或独立发送日志：成功邮箱、失败邮箱、失败原因、发送状态。

发送失败常见原因：

```text
SMTPServerDisconnected('Connection unexpectedly closed')
```

可只针对失败邮件重发。若服务器断开，重连 SMTP 后继续。

## 步骤 5：检查收件箱报价回复

连接 IMAP 收件箱，检查当天/本次 RFQ 相关回复。

默认范围规则：

- 用户说“去收件箱看看有没有回复报价的”时，只查本次任务日期/当天的收件箱，不要宽扫历史邮件。
- 只有用户明确要求“查历史/最近几天/全部”时才扩大日期范围。
- 手动复查也要使用本次任务型号做二次匹配，避免历史 RFQ、退信或其他任务邮件混入。
- 定时 0 点任务如果没有新增明确报价会保持安静；检查是否运行时先看 cron `last_run_at/last_status` 和去重状态文件更新时间，不要误判为未启动。

过滤范围：

- 主题或正文包含 `RFQ`、`quote request`、`Price and availability`、`报价`、`询价`。
- 关联表里的型号。

逐封查看正文，只保留正文直接列出价格的回复。

有效价格例子：

```text
$0.0046 each
$0.08 each
$0.57 each
USD 0.57
```

忽略/不算有效报价：

- 正文无直接价格，只给链接或让登录查看。
- `No stock`。
- `cannot support`。
- `no bid`。
- 自动回复/离职自动回复。
- 要求提供 best quote/target price 但未报价。

建议输出：

```text
rfq_reply_price_check.csv
rfq_reply_price_report.md
```

并回写汇总表：

- `询价回复检查`：`有价格` / `有回复但无价格` / `未发现回复`
- `询价回复价格`
- `询价回复摘要`

## 步骤 6：用 xx_cli 内部被动回复-工厂销售回传报价

只回传正文明确有价格的报价。

命令模板：

```bash
~/bin/xx_cli price internal-passive-response \
  --model '<原询价型号>' \
  --company '<供应商公司>' \
  --price <价格数字> \
  --money 3 \
  --number <报价数量或询价数量> \
  --now-stock <供应商可供数量> \
  --batch '<批号/日期码>' \
  --query-model '<如对方报价替代型号则填>' \
  --query-mfr '<品牌>' \
  --linkman '<联系人>' \
  --email '<报价邮箱>' \
  --remark '<邮件报价摘要>' \
  --format json
```

货币：

- 美元报价用 `--money 3`。
- 人民币报价用 `--money 5`。

成功返回示例：

```json
{"count":1,"status":"ok"}
```

若对方报替代型号，例如 BSS138-7-F 的 Drop-In Replacement BSS138-F085：

- `--model` 仍填内部询价原型号 `BSS138-7-F`
- `--query-model` 填对方回复型号 `BSS138-F085`
- remark 里写清楚替代关系。

## 定时流程：每天 0 点复查收件箱最新报价

已配置 Hermes cron：

```text
job_id: c0d4269aa423
name: daily-rfq-reply-check
schedule: 0 0 * * *
script: ~/.hermes/scripts/daily_rfq_reply_check.py
```

用途：每天 0 点自动检查 `lucky@chipslinking.com` 收件箱是否有最近 RFQ 邮件的新回复。

执行逻辑：

1. 读取最近 RFQ 任务目录：`~/Desktop/xx_cli_test_YYYY-MM-DD/`。
2. 汇总最近任务里的型号/品牌/数量。
3. IMAP 登录 `imap.exmail.qq.com:993 SSL`。
4. 检查最近 2 天收件箱邮件。
5. 匹配包含 RFQ/quote/报价/询价/price/offer/退信等关键词且命中任务型号的邮件。
6. 只识别正文里明确出现价格的邮件。
7. 使用状态文件去重，避免同一封邮件/同一型号/同一价格重复回传：

```text
~/.hermes/state/daily_rfq_reply_check_seen.json
```

8. 对新增明确报价调用：

```bash
~/bin/xx_cli price internal-passive-response ...
```

9. 有新增报价或异常时，推送企业微信机器人；无新增报价时保持安静。

注意：

- 定时流程只处理“明确价格”，不处理无货、退信、要求名片/联系方式但未报价、只给链接的邮件。
- 邮箱授权码保存在 macOS Keychain，不写入 skill。
- 企微机器人使用当前新地址：`ec9a764d-ec4c-492d-8cab-20007d2c3511`。

## 步骤 7：推送企业微信机器人

Webhook：

```text
https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ec9a764d-ec4c-492d-8cab-20007d2c3511
```

发送 JSON：

```json
{
  "msgtype": "text",
  "text": {
    "content": "任务完成汇总..."
  }
}
```

确认返回：

```json
{"errcode":0,"errmsg":"ok"}
```

推送内容建议包括：

- 今日内部工厂销售组型号数/明细行数。
- netCOMPONENTS 邮箱采集数量。
- RFQ 邮件发送成功/失败数量。
- 有明确报价的型号和价格。
- 已回传内部被动回复的型号。
- 结果文件位置。


## 注意事项

- IC交易网 CDP 采集细节、慢速策略和验证码企微提醒见 `references/icnet-cdp-collection.md`。
- netCOMPONENTS 页面会触发 CAPTCHA；遇到 CAPTCHA 停止，等用户人工通过。
- Sponsored Results 为 0 时，不采 Additional Results。
- 页面里有时 `line items found` 包含 Additional Results 数量，不代表 Sponsored 有可采 Supplier；必须看 Sponsored Results 下是否有 Supplier。
- 发送 RFQ 前确认过滤 `quotes@newark.com`。
- 正文无直接价格的报价链接邮件不回传内部被动回复。
- 上传内部被动回复前，确认价格、型号、供应商和货币，不要把 `$500 PO minimum` 当成单价。
