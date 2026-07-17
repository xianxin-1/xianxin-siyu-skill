# 2026-07-14/15 AutoSale 9222 CDP 与聊天判断补充

## 9222 Chrome 环境指定时的连接方式

当用户明确要求使用已打开的 Chrome：

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222
```

不要重新打开 Chrome，也不要继续默认 `--auto-connect`。应直接连接用户的 9222 DevTools：

```bash
export NO_PROXY=127.0.0.1,localhost
export no_proxy=127.0.0.1,localhost
~/.local/bin/agent-browser --cdp 9222 tab list
~/.local/bin/agent-browser --cdp 9222 open https://autosale.3amao.com/home/WeChatView
~/.local/bin/agent-browser --cdp 9222 eval '...'
```

### 关键坑：本机代理会劫持 9222

如果环境里有 `http_proxy=http://127.0.0.1:7897`，`curl http://127.0.0.1:9222/json/version` 可能被代理到 7897 并超时，导致误判为 9222 不可用。正确探针：

```bash
curl --noproxy '*' -s --max-time 5 http://127.0.0.1:9222/json/version
curl --noproxy '*' -s --max-time 5 http://127.0.0.1:9222/json/list
```

并在所有 agent-browser --cdp 命令前设置：

```bash
export NO_PROXY=127.0.0.1,localhost
export no_proxy=127.0.0.1,localhost
```

### 连接成功的验证

- `/json/version` 返回 `Chrome/...` 和 `webSocketDebuggerUrl: ws://127.0.0.1:9222/...`
- `/json/list` 里存在 `AutoSale三销冠3.0 https://autosale.3amao.com/home/WeChatView`
- `agent-browser --cdp 9222 tab list` 显示 AutoSale tab
- 页面 eval 返回 `.WeChatListItems > div` 数量通常为 20

如果刚打开 WeChatView 返回 0 个账号，不要立即判定账号 not found；等数秒重新检查页面正文/账号数，可能是列表加载延迟。

## 2026-07-15 判断案例

### Jane / 郑州宇通@张总：延续询盘仍可上传

客户 7/15 在 7/14 ISSI 询盘基础上继续发：

- `ISSI Flash_IS29GL256-70SLET_3.3V_256M_TSOP-56 960个`
- `FLASH_S29GL256P90TFIR10_TSOP-56`，并说“这个型号也可以”

处理：

- 第一条上传：`Flash_IS29GL256-70SLET_3.3V_256M_TSOP-56:960:ISSI`
- 第二条无数量，按 1 补录：`FLASH_S29GL256P90TFIR10_TSOP-56:1:CYPRESS`
- Jane 标签库已有 `ISSI + 询盘`；无 CYPRESS 时，在 Jane 账号上下文慢速新建 `CYPRESS/赛普拉斯`，刷新后验证客户行出现 `ISSI + CYPRESS/赛普拉斯 + 询盘`。

### 企业微信有效需求：报告但不上传/打标

Chloe / 中山-大洋电机@健聪 是企业微信客户（头像 URL 含 `wework.qpic.cn`），当天明确找货：

- 村田 `BLM21PG121SN1D` 600K
- 村田 `BLM31PG601SN1` 400K
- 村田 `BLM31PG121SN1L` 800K--900K

按规则：不上传、不打标签；最终企微必须列明“企业微信客户有效需求，需人工跟进”。

### 引用/图片缺文本型号：不猜型号

Chloe / 深圳-日月元@lily姐：客户说“发个邮件给我”，引用的是图片/不可读内容，页面没有文本型号。按规则不猜、不上传，最终说明需人工补型号。

### 非型号需求：不上传

Lydia / 常州-敏杰@陈经理：客户要“产品手册/电子档”，不是具体型号询盘，不上传。

### 人工介入通知：回到客户本体聊天处理

Jane / 深圳-闲心@Andy 是人工介入通知，内容指向 `[Jane] 的客户 [Ck-zhang]`。这种不作为客户需求本身；应去对应客户本体聊天（如郑州宇通@张总）核实型号并处理。