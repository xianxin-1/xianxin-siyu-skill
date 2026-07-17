# IC交易网可见坐标/行分组定位修正（2026-06-30）

## 背景

本次执行 IC交易网采集时，单纯按 DOM 顺序读取 `a.result_goCompany` 仍会误点：

- `库存无忧` / `创新优选` / `ICGOO商城` 这类平台入口。
- 顶部导航：`我的ICNET`、`服务导航`、`帮助中心`。
- 同一条报价行里隐藏/备用供应商链接，DOM 顺序早于页面实际显示公司名。
- 型号文字链接，例如 `RC0402FR-07430RL`。

用户明确要求：**先定位好再执行，不要因为误点反复浪费时间**。后续执行必须先用只读定位输出候选，再确认规则正确后再点击；一旦本轮规则已确认，中途不要反复询问。

## 推荐定位策略

不要用全页面 `document.querySelectorAll('a')`，也不要直接取 `a.result_goCompany` 的 DOM 第一个。应使用“可见元素 + 搜索结果区域 + 供应商列坐标”组合：

1. 只取 `a.result_goCompany`。
2. 排除入口/导航/型号：
   - `ICGOO商城`
   - `库存无忧`
   - `创新优选`
   - `我的ICNET`
   - `服务导航`
   - `帮助中心`
   - `手机IC交易网`
   - `返回首页`
   - `全部报价`
   - 当前型号文字链接
3. 只保留可见元素：
   - `getBoundingClientRect().width > 0`
   - `height > 0`
   - `display !== 'none'`
   - `visibility !== 'hidden'`
4. 只保留搜索结果表格区域：
   - 找到包含 `<型号> 型号/参数查询结果` 的标题 Y 坐标。
   - 候选链接 `top >= titleY + 40`。
5. 只保留供应商列附近：
   - 实测宽屏下供应商列 `left` 约 `420~650`。
   - 型号列通常在更右侧，例如 `x≈770`，必须排除。
6. 按页面坐标排序：
   - `y` 从上到下。
   - 同一行再按 `x` 从左到右。
7. 取前 3 家真实供应商。

## 验证代码片段

先只输出候选，不点击：

```js
(() => {
  const model = 'RC0402FR-07430RL'
  const bad = new Set([
    'ICGOO商城', '库存无忧', '创新优选',
    '我的ICNET', '服务导航', '帮助中心', '手机IC交易网',
    '返回首页', '全部报价', 'Register Now'
  ])
  const norm = s => (s || '').toUpperCase().replace(/[^A-Z0-9]/g, '')
  const nm = norm(model)
  const titleY = [...document.querySelectorAll('body *')]
    .filter(e => (e.innerText || '').includes(model + ' 型号/参数查询结果'))
    .map(e => e.getBoundingClientRect().top)
    .filter(y => y > 0)
    .sort((a, b) => a - b)[0] || 360

  const arr = []
  const seen = new Set()
  for (const a of document.querySelectorAll('a.result_goCompany')) {
    const txt = (a.innerText || a.textContent || '').trim()
    const href = a.href || ''
    const r = a.getBoundingClientRect()
    const st = getComputedStyle(a)
    const nt = norm(txt)

    if (!txt || bad.has(txt)) continue
    if (!href.includes('.ic.net.cn/')) continue
    if (nt && (nt === nm || nt.includes(nm) || nm.includes(nt))) continue
    if (!/[\u4e00-\u9fa5]/.test(txt)) continue
    if (!(r.width > 0 && r.height > 0 && st.display !== 'none' && st.visibility !== 'hidden')) continue
    if (r.top < titleY + 40) continue
    if (r.left < 420 || r.left > 650) continue

    const key = txt + '|' + href
    if (seen.has(key)) continue
    seen.add(key)
    arr.push({ company: txt, href, x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2), left: Math.round(r.left), top: Math.round(r.top) })
  }
  arr.sort((a, b) => a.y - b.y || a.x - b.x)
  return arr.slice(0, 3)
})()
```

## Known-good examples

For `RC0402FR-07430RL`, the corrected first three visible suppliers were:

1. `深圳市芯燎原科技有限公司` — `https://xlykj1.ic.net.cn/`
2. `深圳市库存易信息技术有限责任公司` — `https://kucunyidz.ic.net.cn/`
3. `深圳市青湾科技有限公司` — `https://qw1234.ic.net.cn/`

For `1563144-1`, the corrected first three visible suppliers were:

1. `深圳市凌创辉电子有限公司` — `https://szcwj668.ic.net.cn/`
2. `深圳卓芯慧科技有限公司` — `https://zxhkj.ic.net.cn/`
3. `深圳市川谷小象科技有限公司` — `https://cgxx.ic.net.cn/`

## Workflow preference from user

- Before clicking suppliers, first validate selector output on the current page.
- After the selector rule is validated and the user says continue, do not ask after every step; run the remaining flow without repeated confirmation.
- Do not click anything if the candidate list includes navigation, platform entrances, or hidden/DOM-only suppliers.
