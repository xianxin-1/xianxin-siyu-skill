# netCOMPONENTS Supplier Email Enrichment Notes

Use this when the user wants to enrich 闲芯 internal factory-sales model rows with supplier RFQ emails from netCOMPONENTS.

## User workflow preference

- Do **not** batch scrape all models with a fast loop unless the user explicitly asks.
- Preferred mode is human-simulated browser operation, one model at a time:
  1. Search a single model in netCOMPONENTS.
  2. Inspect whether **Sponsored Results** exists.
  3. Click each visible Sponsored Results **Supplier** row, up to the visible/top set requested by the user.
  4. In Supplier Information, collect only the email address near **E-Mail RFQ**.
  5. Write the email(s) back to the matching model row in the output table.
  6. Close/back out of the supplier popup and continue to the next model.
- If CAPTCHA appears, stop and ask/allow the user to solve it; do not keep retrying.

## Durable page observations from 2026-06-26

- User launched the intended browser with:
  `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222`
- Prefer attaching to that `9222` browser when the user says to use it.
- Search URL shape that matches the page form:
  `https://www.netcomponents.com/demo/result?SearchLogic=begins&filters=false&PSA=true&PartsSearched%5B0%5D.PartNumber=<MODEL>`
- Search box element on homepage:
  `input#PartsSearched_0__PartNumber[name="PartsSearched[0].PartNumber"]`
- The Sponsored Results Supplier column may appear as `Supplier` visually, but DOM structure varies by model. For `FDMS7620S`, Supplier was effectively the 14th `td` in the sponsored table because hidden columns were present. Do not assume that selector works for every model.

## Pitfall from the session

A fast script initially misclassified models as “no Sponsored Results” because it relied on a fixed selector/table ID and because dynamic page/captcha behavior changed. The correct lesson is not “netCOMPONENTS has no data”; it is:

- wait for the visible result state,
- verify against page text such as `Sponsored Results:` and `<n> line items found`,
- if Sponsored Results is visible but Supplier extraction fails, stop for manual DOM/page inspection rather than recording no results.

## Example harvested emails

These were collected during the test run and are useful as sanity checks for future parsing:

- `FDMS7620S` Sponsored supplier emails found included:
  - `sales@rocelec.com`
  - `quotes@digikey.com`
  - `distisales@flipelectronics.com`
  - `OEMSales@flipelectronics.com`
  - `sales037@win-source.net`
  - `sales16@win-source.net`
- `GSD090144HR` Sponsored supplier emails found included:
  - `quotes@newark.com`
  - `quotes@digikey.com`
  - `Sales@pcxco.com`

Do not treat these as permanent supplier lists; they are examples and must be rechecked live for each run.