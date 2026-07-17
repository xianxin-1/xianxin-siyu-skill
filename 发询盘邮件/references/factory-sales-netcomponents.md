# Factory-Sales Group Extraction + netCOMPONENTS Search Notes

## xx_cli factory-sales group extraction

Use this when the user asks to pull today's `内部被动回复-工厂销售组` data and needs `型号 / 品牌 / 数量`.

1. Confirm today's date with the system clock before querying.
2. Install/update CLI if needed:

```bash
mkdir -p ~/bin
curl -L -o ~/bin/xx_cli https://api.chipsresale.com/api_cli/download/xx_cli
chmod +x ~/bin/xx_cli
```

3. Query the factory-sales group (`--group 1`):

```bash
~/bin/xx_cli price internal-active-list \
  --group 1 \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --size 100 \
  --page 1 \
  --format json
```

4. For each row, take `askPriceQueryGroupId` and download the Excel details:

```bash
~/bin/xx_cli price internal-active-download --bom <askPriceQueryGroupId> --output <workspace>/Group-<id>.xlsx
```

5. Parse Excel columns:

- `型号` -> model
- `厂商` -> brand
- `数量` -> quantity
- optional traceability fields: `封装`, `批号`, `添加人`, `创建时间`

6. Produce two files when useful:

- raw CSV: one row per downloaded Excel line
- aggregated CSV/Markdown: group by `型号 + 厂商`, sum numeric quantities, keep source `Group-<id>` values

Pitfall: `xx_cli price internal-passive-response` is the reply/upload command by model, not the command to list today's factory-sales group data.

## netCOMPONENTS homepage search

The central part-number search form on `https://www.netcomponents.com/` uses:

```html
<form id="SearchBox" action="/demo/result">
<input id="PartsSearched_0__PartNumber" name="PartsSearched[0].PartNumber" class="form-control searched-part typeahead">
<button id="btnSearch" class="submit-search-button">
```

To search a model exactly as if typing it into the center box and pressing search, the working URL shape is:

```text
https://www.netcomponents.com/demo/result?SearchLogic=begins&filters=false&PSA=true&PartsSearched%5B0%5D.PartNumber=<MODEL>
```

Example:

```text
https://www.netcomponents.com/demo/result?SearchLogic=begins&filters=false&PSA=true&PartsSearched%5B0%5D.PartNumber=20SEP150M
```

This is useful when precise element-level browser automation is unavailable or when direct form submission is more deterministic than clicking the UI.
