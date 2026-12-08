import { describe, expect, it } from 'vitest'
import { compactInr, num } from './format'
describe('formatters',()=>{it('formats calculated values consistently',()=>{expect(compactInr(12_345_678)).toBe('₹12.3M');expect(num(1234.56,1)).toContain('1,234.6')})})

