import { describe, expect, it } from 'vitest';
import { projectGoalContributions, projectGoalWithReturn } from './projection';

const b = (value: number | string) => BigInt(value);

describe('T1 acceptance: goal projection with monthly return', () => {
    it('returns zero months and the saved balance when the goal is already reached', () => {
        expect(projectGoalWithReturn(b(10000), b(12000), b(0), 100)).toEqual({
            months: 0,
            reached: true,
            finalBalanceInCents: b(12000),
        });
    });

    it('applies return on the opening balance, then adds the contribution, every month', () => {
        expect(projectGoalWithReturn(b(100000), b(0), b(10000), 100)).toEqual({
            months: 10,
            reached: true,
            finalBalanceInCents: b(104622),
        });
    });

    it('reaches the goal sooner with a positive rate than with zero return', () => {
        expect(projectGoalWithReturn(b(1000000), b(0), b(10000), 0)).toEqual({
            months: 100,
            reached: true,
            finalBalanceInCents: b(1000000),
        });
        expect(projectGoalWithReturn(b(1000000), b(0), b(10000), 100)).toEqual({
            months: 70,
            reached: true,
            finalBalanceInCents: b(1006764),
        });
    });

    it('matches projectGoalContributions in months when the rate is zero', () => {
        for (const [target, saved, contribution] of [
            [10000, 1000, 3000],
            [10000, 1000, 4000],
            [100000, 0, 2500],
        ]) {
            const flat = projectGoalContributions(b(target), b(saved), b(contribution));
            expect(projectGoalWithReturn(b(target), b(saved), b(contribution), 0).months).toBe(flat.months);
        }
    });

    it('grows by return alone when the contribution is zero', () => {
        expect(projectGoalWithReturn(b(200000), b(100000), b(0), 100)).toEqual({
            months: 70,
            reached: true,
            finalBalanceInCents: b(200677),
        });
    });

    it('rounds each month of return half up to whole cents', () => {
        expect(projectGoalWithReturn(b(51), b(50), b(0), 100)).toEqual({
            months: 1,
            reached: true,
            finalBalanceInCents: b(51),
        });
    });

    it('stops at 600 months and reports the goal as not reached', () => {
        expect(projectGoalWithReturn(b(10000000), b(0), b(1000), 50)).toEqual({
            months: null,
            reached: false,
            finalBalanceInCents: null,
        });
        expect(projectGoalWithReturn(b(15000), b(10000), b(0), 1)).toEqual({
            months: null,
            reached: false,
            finalBalanceInCents: null,
        });
    });

    it('never reaches the goal with no balance, no contribution and any rate', () => {
        expect(projectGoalWithReturn(b(10000), b(0), b(0), 500)).toEqual({
            months: null,
            reached: false,
            finalBalanceInCents: null,
        });
    });

    it('rejects invalid amounts with the existing message', () => {
        expect(() => projectGoalWithReturn(b(0), b(0), b(100), 100)).toThrow('Invalid goal projection amounts');
        expect(() => projectGoalWithReturn(b(100), b(-1), b(10), 100)).toThrow('Invalid goal projection amounts');
        expect(() => projectGoalWithReturn(b(100), b(0), b(-1), 100)).toThrow('Invalid goal projection amounts');
    });

    it('accepts integer rates from 0 to 10000 basis points and rejects anything else', () => {
        expect(projectGoalWithReturn(b(100), b(50), b(0), 10000).months).toBe(1);
        for (const rate of [-1, 10001, 1.5, Number.NaN]) {
            expect(() => projectGoalWithReturn(b(100), b(0), b(10), rate)).toThrow('Invalid goal projection rate');
        }
    });

    it('keeps exact cents above Number.MAX_SAFE_INTEGER', () => {
        const result = projectGoalWithReturn(b('90071992547409930'), b('90071992547409920'), b(0), 1);
        expect(result.months).toBe(1);
        expect(result.finalBalanceInCents).toBe(b('90080999746664661'));
    });
});
