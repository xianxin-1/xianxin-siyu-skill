# IC交易网可见坐标定位供应商（2026-06-30 修正）

## 背景

IC交易网搜索结果页里，供应商链接、型号链接、平台入口、隐藏/备用供应商链接会混在一起。单纯按 DOM 顺序读取：

```js
document.querySelectorAll('a.result_goCompany')
```

会误点到：

- `库存无忧`
- `创新优选`
- 顶部导航如 `我的ICNET` / `服务导航` / `帮助中心`
- 型号链接
- 同一结果行里隐藏/备用的供应商链接

用户明确纠正：执行前必须先定位好，不要因为误点反复浪费时间。

## 正确策略

不要盲信 DOM 顺序。先做“只定位、不点击”的验证，然后再执行点击。

定位供应商时必须同时满足：

1. 链接文本是中文公司名。
2. `href` 是真实供应商子域名：包含 `.ic.net.cn/`。
3. 排除平台/导航入口：
   - `ICGOO商城`
   - `库存无忧`
   - `创新优选`
   - `我的ICNET`
   - `服务导航`
   - `帮助中心`
   - `手机IC交易网`
   - `返回首页`
   - `全部报价`
4. 排除型号链接：文本等于/包含当前型号的归一化形式。
5. 元素必须真实可见：
   - `getBoundingClientRect().width > 0`
   - `height > 0`
   - `display !== 'none'`
   - `visibility !== 'hidden'`
6. 限定搜索结果表格区域，不全页面扫链接：
   - `top` 必须在“型号/参数查询结果”标题/表头下方。
   - `left` 必须在供应商列附近；实测宽屏下供应商列约 `x=420~650`。
7. 按页面坐标排序：先 `y` 从上到下，再 `x` 从左到右。

## 定位验证代码片段

先运行这个只输出候选，不点击：

```js
(() => {
  const model = MODEL;
  const bad = new Set([
    'ICGOO商城', '库存无忧', '创新优选', 'Register Now',
    '我的ICNET', '服务导航', '帮助中心', '手机IC交易网', '返回首页', '全部报价'
  ]);
  const norm = s => (s || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  const nm = norm(model);
  const titleY = [...document.querySelectorAll('body *')]
    .filter(e => (e.innerText || '').includes(model + ' 型号/参数查询结果'))
    .map(e => e.getBoundingClientRect().top)
    .filter(y => y > 0)
    .sort((a, b) => a - b)[0] || 360;

  const arr = [];
  const seen = new Set();
  for (const a of document.querySelectorAll('a.result_goCompany')) {
    const txt = (a.innerText || a.textContent || '').trim();
    const href = a.href || '';
    const r = a.getBoundingClientRect();
    const st = getComputedStyle(a);
    const nt = norm(txt);

    if (!txt || bad.has(txt)) continue;
    if (!href.includes('.ic.net.cn/')) continue;
    if (nt && (nt === nm || nt.includes(nm) || nm.includes(nt))) continue;
    if (!/[\u4e00-\u9fa5]/.test(txt)) continue;
    if (!(r.width > 0 && r.height > 0 && st.display !== 'none' && st.visibility !== 'hidden')) continue;

    // 关键：限定结果区 + 供应商列，排除顶部导航和型号列。
    if (r.top < titleY + 40) continue;
    if (r.left < 420 || r.left > 650) continue;

    const key = txt + '|' + href;
    if (seen.has(key)) continue;
    seen.add(key);
    arr.push({
      company: txt,
      href,
      x: Math.round(r.left + r.width / 2),
      y: Math.round(r.top + r.height / 2),
      left: Math.round(r.left),
      top: Math.round(r.top),
      w: Math.round(r.width),
      h: Math.round(r.height)
    });
  }
  arr.sort((a, b) => a.y - b.y || a.x - b.x);
  return arr.slice(0, 10);
})()
```

## 执行规则

- 任何 IC交易网点击前，先输出候选供应商列表给用户确认，尤其是发现页面结构变化时。
- 确认候选列表前 3 家看起来合理后，再点击采集邮箱。
- 如果候选列表出现顶部导航、平台入口、型号链接，立刻停止并修正过滤，不要继续点。

## 实测例子

`RC0402FR-07430RL` 页面正确定位出的前 3 家：

```text
1. 深圳市芯燎原科技有限公司 https://xlykj1.ic.net.cn/
2. 深圳市库存易信息技术有限责任公司 https://kucunyidz.ic.net.cn/
3. 深圳市青湾科技有限公司 https://qw1234.ic.net.cn/
```

此前错误方法会误取到隐藏/混杂链接里的 `深圳市管块拓电子有限公司`，或误点 `库存无忧` / `创新优选` / 顶部导航。