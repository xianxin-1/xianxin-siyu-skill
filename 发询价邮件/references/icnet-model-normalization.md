# IC交易网型号规范化与强校验

Use this when IC交易网 search appears to reject or rewrite a model string.

## Why it matters

Internal BOM 型号有时带品牌/中文描述后缀，例如：

```text
C-CHIP CER MT 10UF 25V K X7R 1206 三环
```

IC交易网搜索页可能自动把中文后缀去掉，URL/title/body 只显示：

```text
C-CHIP CER MT 10UF 25V K X7R 1206
```

If the script only checks for exact raw-model containment, it will falsely fail with `model mismatch` even when the page is the correct search result and shows zero matches.

## Rule

Keep the original BOM model in CSV/email, but allow validation against a normalized core query:

1. Raw model: exact internal model string.
2. Core query: remove Chinese characters and trailing brand/description noise; normalize whitespace.
3. Search result is acceptable when URL/title/body contains either raw model or core query.
4. If the accepted page clearly says 0 results / no matching data, write `ic.net.cn状态=已复核无供应商结果` for the original raw model.
5. Do not continue if neither raw model nor core query appears in URL/title/body.

## Implementation hint

```python
def core_query(model):
    s = re.sub(r'[\u4e00-\u9fff]+', ' ', model)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

ok = raw_model in page_blob or core_query(raw_model) in page_blob
```

This is a normalization exception only; it does not relax supplier filtering. Still use visible-coordinate supplier filtering and CAPTCHA stop rules.
