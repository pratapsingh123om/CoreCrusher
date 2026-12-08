export const inr = (value: number) => new Intl.NumberFormat('en-IN', { style:'currency', currency:'INR', maximumFractionDigits: value > 1_000_000 ? 0 : 2 }).format(value)
export const compactInr = (value: number) => `₹${(value / 1_000_000).toFixed(1)}M`
export const num = (value: number, digits = 0) => new Intl.NumberFormat('en-IN', { maximumFractionDigits: digits }).format(value)

