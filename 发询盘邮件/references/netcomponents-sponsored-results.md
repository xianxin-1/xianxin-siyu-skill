# netCOMPONENTS Sponsored Results Lookup

Use this note when testing or extending the 闲芯 workflow that takes today's 工厂销售组型号 from `xx_cli` and checks whether netCOMPONENTS has Sponsored Results.

## Source data from xx_cli

1. Pull today's 工厂销售组 records:

```bash
~/bin/xx_cli price internal-active-list \
  --group 1 \
  --start YYYY-MM-DD \
  --end YYYY-MM-DD \
  --size 100 \
  --page 1 \
  --format json
```

`--group 1` means 工厂销售. The returned `askPriceQueryGroupId` values can be downloaded for row-level details:

```bash
~/bin/xx_cli price internal-active-download --bom <askPriceQueryGroupId> --output <path>/Group-<id>.xlsx
```

The Excel columns include `型号`, `数量`, `封装`, `批号`, `厂商`, `添加人`, `创建时间`. For the user's requested data, extract at minimum 型号 / 品牌(厂商) / 数量.

## netCOMPONENTS search form

The homepage middle part-number search box is:

```css
#PartsSearched_0__PartNumber
```

Equivalent direct result URL for a model:

```text
https://www.netcomponents.com/demo/result?SearchLogic=begins&filters=false&PSA=true&PartsSearched%5B0%5D.PartNumber=<URL_ENCODED_MODEL>
```

This is equivalent to typing the model in the center search box and clicking the search button.

## Sponsored Results Supplier field

On a result page with Sponsored Results, the Sponsored Results header table is `#trv_0`.

Supplier header:

```js
document.querySelector('#trv_0 thead th:nth-of-type(14)')
```

Sponsored Results Supplier cells:

```js
document.querySelectorAll(
  '.result-full-width table.searchresultstable:nth-of-type(2) tbody tr td:nth-of-type(14)'
)
```

Important: visually Supplier is the last visible column, but the DOM contains hidden/internal columns before it, so Supplier is `td:nth-of-type(14)`, not the 8th visible cell.

For `FDMS7620S`, confirmed Sponsored Results existed and the first Supplier cell was `Flip Electronics, LLC`; other visible suppliers included `Rochester Electronics, Inc.`, `DigiKey`, and `Win Source Electronics, Inc.`.

## Pitfalls

- Some models have no Sponsored Results. In the test session, `20SEP150M` and `0845-2R1T-DY` had no results, while `FDMS7620S` did.
- If GUI JavaScript injection via AppleScript is disabled in Chrome, use CDP or the direct result URL instead of trying to type manually.
- If a download from `internal-active-download` times out, retry the same BOM download; the retry can succeed.
