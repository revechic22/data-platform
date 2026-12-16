## What does Korea Business Registration Status Checker do?

It checks South Korean **business registration numbers** (사업자등록번호, BRN) against the **National Tax Service (NTS)** and tells you, in English JSON, whether each business is:

- **active** (계속사업자)
- **suspended** (휴업자)
- **closed** (폐업자), with the closure date
- **not registered** with the NTS

It also returns the business's **VAT type** (general, simplified, exempt and so on).

The data comes live from the NTS's official open API, published on Korea's public data portal (data.go.kr). You don't need a Korean account, Korean phone number or API key.

## Why use it?

- **Supplier and customer checks (KYB):** confirm a Korean company is still operating before you pay an invoice or sign a contract.
- **Clean up CRM or ERP data:** flag Korean customers or vendors that have closed.
- **Bulk checks:** paste hundreds or thousands of numbers and get one table back.
- **Automation:** call it from the Apify API, Make, Zapier, n8n or an AI agent.

## How to use it

1. Paste one or more 10-digit business registration numbers into **Business registration numbers**. Dashes and spaces are fine, so `220-81-62517` and `2208162517` are both accepted.
2. Click **Start**.
3. Download the results as JSON, CSV or Excel, or read them through the API.

Duplicate numbers are checked only once. Numbers with an invalid check digit are caught locally: they are never sent to the NTS and **never charged**.

## Input

```json
{
  "businessNumbers": ["220-81-62517", "1248100998"],
  "skipInvalid": true
}
```

| Field | Description |
|---|---|
| `businessNumbers` | List of 10-digit Korean business registration numbers. |
| `skipInvalid` | Default `true`. Set it to `false` to also get a row for each number that fails the check-digit test, marked `invalid_number`. These rows are free. |

## Output

```json
{
  "input": "220-81-62517",
  "businessNumber": "2208162517",
  "formatted": "220-81-62517",
  "checksumValid": true,
  "registered": true,
  "status": "active",
  "statusCode": "01",
  "taxType": "vat_general",
  "taxTypeCode": "01",
  "closedDate": null,
  "taxTypeChangeDate": null,
  "invoiceApplyDate": null,
  "previousTaxTypeCode": "99",
  "statusKo": "계속사업자",
  "taxTypeKo": "부가가치세 일반과세자",
  "message": null,
  "source": "National Tax Service (NTS) via data.go.kr"
}
```

| `status` | Meaning |
|---|---|
| `active` | The business is operating. |
| `suspended` | The business is temporarily suspended. |
| `closed` | The business is closed. `closedDate` gives the date. |
| `not_registered` | The number passes the check-digit test but is not registered with the NTS. |
| `invalid_number` | The check digit is wrong, so this cannot be a real number. It is not sent and not charged. |

| `taxType` | NTS meaning |
|---|---|
| `vat_general` | General VAT taxpayer (일반과세자) |
| `vat_simplified` | Simplified VAT taxpayer (간이과세자) |
| `vat_simplified_invoice_issuer` | Simplified taxpayer that issues tax invoices |
| `vat_exempt` | VAT-exempt business (면세사업자) |
| `vat_special` | Special VAT taxpayer |
| `nonprofit_no_business` | Non-profit with no business activity |
| `unique_number_organization` | Organization with a unique number, such as a government body |

`previousTaxTypeCode` is the NTS's code for the business's previous VAT type, passed through as the NTS returns it. Most businesses return `99`.

## Pricing

You pay per number that the NTS checks. Invalid numbers are free, and duplicates are counted once. See the **Pricing** tab for the current price.

If the NTS API is down, the run stops with an error and you are not charged for the numbers it could not check.

## Limits and notes

- It covers **status and VAT type only**. The NTS API does not return company names, owners or addresses.
- Data is live from the NTS at the moment of the run.
- This Actor is independent and is not affiliated with the National Tax Service or data.go.kr. The source data is published under data.go.kr's open license with no restriction on use.
- Input numbers are used only to query the NTS and are not stored anywhere other than your own run's dataset.

## FAQ

**Can I check a company by name?**
No. The NTS API only accepts business registration numbers.

**How many numbers can I check in one run?**
There is no fixed limit. Numbers are sent to the NTS in batches of 100.

**Something is wrong or missing?**
Open an issue on the **Issues** tab.
