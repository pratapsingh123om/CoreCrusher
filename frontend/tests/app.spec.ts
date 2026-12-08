import { test, expect } from '@playwright/test'
test('opens calculated executive overview',async({page})=>{await page.goto('/');await expect(page.getByRole('heading',{name:'Executive Overview'})).toBeVisible();await expect(page.getByText('Calculation model current.')).toBeVisible()})

