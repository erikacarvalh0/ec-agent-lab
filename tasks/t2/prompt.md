In EC Finance, typing "1.234,56" or "R$ 1.234,56" into an amount field shows "Valor inválido", because `parseReaisToCents` in `src/lib/money.ts` accepts neither thousands separators nor the R$ prefix. Fix the parser to accept these formats without breaking the ones that already work.

Rules:
- Still valid: "150", "150,5", "150.50", " 0,01 " (surrounding whitespace is ignored).
- Dots for thousands and a comma for decimals: "1.000,00", "1.234,56", "12.345.678,9".
- A dot followed by exactly 3 digits is a thousands separator: "1.234" is R$ 1,234.00; "1.000.000" is R$ 1,000,000.00.
- When thousands separators are used, the first group has 1 to 3 digits and every other group exactly 3. Do not mix a thousands dot with a decimal dot ("1.000.00" is invalid).
- A comma followed by 3 digits stays invalid ("1,234") because it is ambiguous. US format ("1,000.00") is invalid.
- Optional uppercase "R$" prefix at the start, optionally followed by one regular or non-breaking space (U+00A0). "R$" alone, a minus sign or the symbol at the end are invalid.
- Return `null` for invalid input, as today. Amounts are integer cents as `bigint`; never convert to `Number`.

The components that call `parseReaisToCents` and `reaisInputToCents` accept the new formats with no changes. Follow the repository's TDD workflow (docs/testing.md), update `src/lib/money.test.ts` (one case that is rejected today becomes valid) and do not change any other file.
