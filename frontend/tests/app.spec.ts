import { test, expect } from '@playwright/test'
test('opens calculated executive overview',async({page})=>{await page.goto('/');await expect(page.getByRole('heading',{name:'Executive Overview'})).toBeVisible();await expect(page.getByText('Calculation model current.')).toBeVisible()})
test('shows a reproducible public-evidence replay',async({page})=>{await page.goto('/');await page.getByRole('button',{name:'Evidence Case Study'}).click();await expect(page.getByRole('heading',{name:'Nagar Ghat bridge replay'})).toBeVisible();await expect(page.getByText('163.2%')).toBeVisible();await expect(page.getByText('Consistency verified.')).toBeVisible();await expect(page.getByText('Yes — byte-stable calculation payload')).toBeVisible()})

