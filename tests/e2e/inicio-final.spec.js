const { test, expect } = require('./fixtures');
test('T1-precompiled-real-imports-and-office', async ({ page, qa }) => {
  test.setTimeout(240000);
  await qa.boot();
  expect(await page.evaluate(()=>window.__coPrecompiledUsed)).toBe(true);
  // Rediseño H: la oficina es una imagen con zonas de clic; no hay renderer 3D que pausar
  await expect(page.locator('[data-testid="oficina"] [data-agente="director"]')).toBeVisible();
  expect(await page.locator('[data-testid="oficina"] canvas').count()).toBe(0);
  await qa.go('metricas'); await expect(page.locator('[data-sc-name="Metricas"]')).toBeVisible();
  await qa.go('bandeja'); await qa.send('dame 3 ideas');
  await expect.poll(()=>page.evaluate(()=>window.__coMotor.piezas.length)).toBe(3);
  await expect(page.locator('article').filter({hasText:'Formación práctica'})).toBeVisible();
  expect(qa.pageErrors).toEqual([]);
});
test('T1-demo-keeps-original-template-and-navigation', async ({ page, qa }) => {
  await qa.boot({real:false});
  expect(await page.evaluate(()=>!!window.__coPrecompiledUsed)).toBe(false);
  await qa.go('cerebro');await expect(page.locator('[data-sc-name="Mi cerebro"]')).toBeVisible();
  expect(qa.pageErrors).toEqual([]);
});
test('T1-template-edit-falls-back-instead-of-stale-build',async({page,qa})=>{
  await qa.boot();
  await page.evaluate(()=>{
    const name=window.__dcRootName();window.__dcUpdate(name,'html',window.__dcTemplateSource(name) + '<p>Mi edificio actualizado</p>',false);
  });
  await expect(page.locator('body')).toContainText('Mi edificio actualizado');
  expect(qa.pageErrors).toEqual([]);
});