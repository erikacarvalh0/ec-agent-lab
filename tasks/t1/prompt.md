In EC Finance, the financial goal projection (`src/modules/goals/projection.ts`) only accounts for monthly contributions with no return. Add a projection that also applies a monthly return.

Create and export this function in `src/modules/goals/projection.ts`:

```ts
projectGoalWithReturn(
  targetInCents: bigint,
  savedInCents: bigint,
  monthlyContributionInCents: bigint,
  monthlyRateInBasisPoints: number,
): { months: number | null; reached: boolean; finalBalanceInCents: bigint | null }
```

Rules:
- Amounts are integer cents as `bigint`; never convert money to `Number`.
- The rate is monthly, in basis points (100 = 1% per month), an integer from 0 to 10000. Any other value throws `Error('Invalid goal projection rate')`.
- Invalid amounts (target <= 0, saved < 0, contribution < 0) throw `Error('Invalid goal projection amounts')`, like the existing function.
- If the saved amount already reaches the target: `{ months: 0, reached: true, finalBalanceInCents: saved }`.
- Each month: first add the return on the balance at the start of the month, rounded half up to whole cents; then add the contribution. The first month in which the balance is >= the target is the result, together with that month's ending balance.
- Maximum horizon of 600 months. If the target is not reached, return `{ months: null, reached: false, finalBalanceInCents: null }`.
- With a rate of 0, the number of months must equal the result of `projectGoalContributions`.

Keep `projectGoalContributions` unchanged. Follow the repository's TDD workflow (docs/testing.md) and write tests in `src/modules/goals/projection.test.ts`. Do not change any other file.
