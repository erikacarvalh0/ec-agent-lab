import { describe, expect, it } from 'vitest';
import { parseReaisToCents, reaisInputToCents } from './money';

describe('T2 acceptance: reais input with thousands separators and currency prefix', () => {
    it.each([
        // Existing formats keep working
        ['150', '15000'],
        ['150,5', '15050'],
        ['150.50', '15050'],
        [' 0,01 ', '1'],
        // Thousands separated by dots, decimals by comma
        ['1.000,00', '100000'],
        ['1.234,56', '123456'],
        ['12.345.678,9', '1234567890'],
        ['999.999', '99999900'],
        // A dot followed by exactly three digits is a thousands separator
        ['1.234', '123400'],
        ['1.000.000', '100000000'],
        // Optional R$ prefix, with or without a regular or non-breaking space
        ['R$ 1.234,56', '123456'],
        ['R$1.234,56', '123456'],
        ['R$ 1.234,56', '123456'],
        ['  R$ 0,50  ', '50'],
        ['R$ 150.50', '15050'],
    ])('parses %j as %s cents', (input, expected) => {
        expect(parseReaisToCents(input)).toBe(BigInt(expected));
    });

    it.each([
        '1,234', // comma followed by three digits stays ambiguous
        '1.23.456', // thousands groups must have three digits
        '1234.567', // the first group has at most three digits when separators are used
        '1.2345',
        '.500',
        '1.000.00', // dots for thousands and decimals at once
        '1,000.00', // US format
        '1.000,',
        '1.000,123',
        'R$',
        'R$ ',
        'R$ -5',
        '-R$ 5',
        'RS 5',
        '5 R$',
        'r$ 5',
    ])('rejects %j', (input) => {
        expect(parseReaisToCents(input)).toBeNull();
    });

    it('feeds the new formats through reaisInputToCents', () => {
        expect(reaisInputToCents('R$ 2.500,00', { invalid: 'Invalid amount.' })).toBe('250000');
        expect(() => reaisInputToCents('1,234', { invalid: 'Invalid amount.' })).toThrow('Invalid amount.');
    });

    it('keeps exact cents for very large amounts', () => {
        expect(parseReaisToCents('90.071.992.547.409.931,07')).toBe(BigInt('9007199254740993107'));
    });
});
