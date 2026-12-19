const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const axe = require('../instance/node_modules/axe-core')
const origin = 'http://127.0.0.1:5001'
const output = path.resolve(process.env.FINJAN_SCREENSHOTS || path.join(__dirname, '../docs/phase4b'))
fs.mkdirSync(output, { recursive: true })

async function scenario(browser, lang, width) {
  const ar = lang === 'ar'
  const label = `${lang}-${width}`
  const prefix = `${origin}/${lang}`
  const page = await browser.newPage({ viewport: { width, height: width === 390 ? 844 : 900 } })
  page.setDefaultTimeout(15000)
  const scriptErrors = []
  const consoleErrors = []
  const accessibility = []
  let checks = 0
  page.on('pageerror', error => scriptErrors.push(error.message))
  page.on('console', message => {
    if (message.type() === 'error' && !/Failed to load resource.*409/.test(message.text()))
      consoleErrors.push(message.text())
  })
  const finishEntrance = () => page.evaluate(async () => {
    await Promise.all(document.getAnimations().filter(animation =>
      Number.isFinite(animation.effect.getComputedTiming().endTime))
      .map(animation => animation.finished.catch(() => {})))
  })
  const screenshot = async (name, fullPage = false) => {
    await finishEntrance()
    await page.evaluate(() => { window.scrollTo(0, 0); document.activeElement.blur() })
    await page.screenshot({ path: path.join(output, `${name}-${label}.jpg`), quality: 85, fullPage })
  }
  const check = async (audit = false) => {
    const layout = await page.evaluate(async () => {
      await document.fonts.ready
      const images = [...document.images]
      images.forEach(image => image.loading = 'eager')
      await Promise.all(images.map(image => image.decode()))
      return [document.documentElement.lang, document.documentElement.dir,
        Math.max(0, document.documentElement.scrollWidth - innerWidth),
        images.every(image => image.naturalWidth > 0)]
    })
    assert.deepEqual(layout, [lang, ar ? 'rtl' : 'ltr', 0, true], page.url())
    assert.deepEqual(scriptErrors, [], page.url())
    assert.deepEqual(consoleErrors, [], page.url())
    if (audit) {
      await finishEntrance()
      await page.evaluate(axe.source)
      const results = await page.evaluate(async () => window.axe.run({
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }
      }))
      for (const violation of results.violations) accessibility.push({
        page: page.url(), id: violation.id, nodes: violation.nodes.map(node => node.target)
      })
    }
    checks++
  }
  const go = async (route, audit = false) => {
    const response = await page.goto(prefix + route, { waitUntil: 'domcontentloaded' })
    assert.equal(response.headers()['x-finjan-test-schema'], 'finjan_test', 'Refusing to act outside the test server')
    assert.equal(response.status(), 200, route)
    await check(audit)
  }
  const submit = async (button, status = 200) => {
    const [response] = await Promise.all([
      page.waitForNavigation({ waitUntil: 'domcontentloaded' }),
      button.click()
    ])
    assert.equal(response.headers()['x-finjan-test-schema'], 'finjan_test')
    assert.equal(response.status(), status, page.url())
    if (status === 200) await check()
  }
  const main = () => page.locator('main')
  const form = () => main().locator('form').first()
  const input = (name) => form().locator(`[name="${name}"]`)
  const fill = (name, value) => input(name).fill(String(value))
  const select = (name, value) => input(name).selectOption(String(value))
  const radio = (name, value) => page.locator(`input[name="${name}"][value="${value}"] + span`).click()
  const button = (name, value, area = form()) => area.locator(`button[name="${name}"][value="${value}"]`)

  try {
    await go('/', true)
    await page.keyboard.press('Tab')
    assert.equal(await page.evaluate(() => document.activeElement.className), 'skip')
    assert.equal(await page.locator('.photographic img').count(), 1)
    const font = await page.locator('.invitation h1').evaluate(el => getComputedStyle(el).fontFamily)
    assert.match(font, ar ? /Lalezar/ : /Fraunces/)
    assert.match(await page.locator('body').evaluate(el => getComputedStyle(el).fontFamily), ar ? /Alexandria/ : /DM/)
    assert.ok(await page.locator('.pick').count() > 2)
    await page.waitForTimeout(250)
    const first = await page.locator('.flight').first().evaluate(el => getComputedStyle(el).transform)
    const steam = await page.locator('.steam').evaluate(el => getComputedStyle(el).transform)
    const waves = () => page.locator('.seascape canvas').evaluate(canvas =>
      canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data
        .reduce((sum, value, index) => (sum + value * (index % 31 + 1)) % 1000000007, 0))
    const firstWaves = await waves()
    await page.waitForTimeout(300)
    assert.notEqual(await page.locator('.flight').first().evaluate(el => getComputedStyle(el).transform), first)
    assert.notEqual(await page.locator('.steam').evaluate(el => getComputedStyle(el).transform), steam)
    assert.notEqual(await waves(), firstWaves)
    await page.locator('#motion').click()
    assert.equal(await page.locator('.balcony.paused').count(), 1)
    const pausedWaves = await waves()
    await page.waitForTimeout(250)
    assert.equal(await waves(), pausedWaves)
    await page.locator('.controls .next').click()
    await page.waitForTimeout(450)
    assert.ok(await page.locator('.slides').evaluate(el => Math.abs(el.scrollLeft)) > 0)
    await page.locator('#rotate').click()
    if (width === 1440) {
      const position = await page.locator('.slides').evaluate(el => el.scrollLeft)
      await page.waitForTimeout(6000)
      assert.notEqual(await page.locator('.slides').evaluate(el => el.scrollLeft), position)
    }
    await page.emulateMedia({ reducedMotion: 'reduce' })
    await page.reload()
    await check()
    assert.equal(await page.locator('.balcony.paused').count(), 1)
    await screenshot('home')
    await page.locator('#menu').scrollIntoViewIfNeeded()
    await page.locator('#menu').evaluate(el => el.scrollIntoView({block: 'start'}))
    if (width === 1440) await page.screenshot({path:path.join(output,`menu-${label}.jpg`),quality:85})
    await page.emulateMedia({ reducedMotion: 'no-preference' })
    await go('/?q=' + encodeURIComponent(ar ? 'Iced Latte' : 'لاتيه مثلج'))
    assert.ok(await page.locator('#results a[href$="/product/9"]').count() > 0)
    await go('/?q=no-such-drink')
    assert.equal(await page.locator('#results .item').count(), 0)
    await go('/?category=5&sort=price')
    assert.ok(await page.locator('#results .item').count() > 0)
    await go('/?page=2&min=1&max=999&sort=price_desc')
    assert.ok(await page.locator('#results .item').count() > 0)
    await go('/product/64')
    assert.match(await main().innerText(), ar ? /غير متوفر|غير متاح/ : /Unavailable/)
    for (const info of ['brew', 'story', 'faq', 'contact']) {
      await go('/info/' + info, info === 'brew')
      if (info === 'brew') {
        await page.locator('#cups').focus()
        await page.keyboard.press('End')
        assert.equal(await page.locator('#cups').inputValue(), '4')
        await page.locator('#cups').fill('3')
        assert.equal(await page.locator('#grounds').innerText(), '45')
        assert.equal(await page.locator('#bloom').innerText(), '135')
        assert.equal(await page.locator('#water').innerText(), '750')
        const langButton = page.locator('button[name=language]')
        await Promise.all([page.waitForNavigation(), langButton.click()])
        assert.equal(new URL(page.url()).pathname, `/${ar ? 'en' : 'ar'}/info/brew`)
        assert.equal(await page.locator('#cups').inputValue(), '3')
        await Promise.all([page.waitForNavigation(), langButton.click()])
        await check()
        if (width === 768) await screenshot('brew', true)
      }
      if (info === 'contact') {
        await page.locator('#note').fill('<test message>')
        await main().locator('button').click()
        assert.match(await page.locator('#draft-message').innerText(), /<test message>/)
        assert.equal(await page.locator('#draft-message test').count(), 0)
      }
    }

    // Customer, actual signed quote and simulated checkout.
    const email = `phase4b-${label}-${Date.now()}@example.test`
    const password = 'BrowserDemoTest!2026'
    await go('/signup', true)
    if (width === 1440) await screenshot('signup')
    for (const [key, value] of Object.entries({ email, password, first_name:'Browser', last_name:'Test', phone:'01000000000' }))
      await fill(key, value)
    await submit(form().locator('button'))
    assert.ok(page.url().endsWith('/login'))
    await check(true)
    await fill('email', email)
    await fill('password', password)
    await submit(form().locator('button'))
    await go('/profile', true)
    await fill('first_name', 'Updated Browser')
    await submit(form().locator('button'))
    assert.equal(await input('first_name').inputValue(), 'Updated Browser')
    if (width === 1440) await screenshot('profile')
    await go('/addresses', true)
    await select('zone_id', 1)
    await fill('street', 'Test Street')
    await fill('building', '8')
    await submit(button('action','add'))
    await fill('street', 'Updated Test Street')
    await submit(button('action','edit'))
    assert.equal(await input('street').inputValue(), 'Updated Test Street')
    if (width === 1440) await screenshot('addresses')
    await go('/product/9', true)
    await radio('variant_id', 93)
    await radio('option_91', 912)
    await radio('option_92', 921)
    await page.locator('input[name=option_93][value="932"]').focus()
    await page.keyboard.press('Space')
    await fill('notes', 'Browser test')
    assert.equal(await page.locator('#configured-price').innerText(), '145.00')
    if (width !== 768) await screenshot('product', true)
    await submit(form().locator('button'))
    assert.match(await page.locator('.cart-line').first().innerText(), /145.00/)
    await form().locator('input[name=quantity]').fill('2')
    await submit(button('action','update'))
    assert.match(await page.locator('.total').innerText(), /290.00/)
    await form().locator('input[name=quantity]').fill('1')
    await submit(button('action','update'))
    const edit = page.locator('.cart-line a').first()
    await Promise.all([page.waitForNavigation(), edit.click()])
    assert.equal(await page.locator('input[name=variant_id]:checked').inputValue(), '93')
    assert.equal(await page.locator('input[name=option_91]:checked').inputValue(), '912')
    await go('/product/33')
    await radio('variant_id', 331)
    await radio('option_334', 3341)
    await submit(form().locator('button'))
    assert.equal(await page.locator('.cart-line').count(), 2)
    assert.match(await page.locator('.total').innerText(), /335.00/)
    await check(true)
    if (width === 390) await screenshot('cart', true)
    await go('/checkout', true)
    await fill('promo', 'BREW15')
    await submit(button('action','quote'))
    assert.match(await page.locator('.summary dl').innerText(), /309.75/)
    await check(true)
    if (width !== 768) await screenshot('checkout', width === 390)
    await radio('payment', 'decline')
    await submit(page.locator('.summary form button'), 409)
    assert.match(await page.locator('[role=alert]').innerText(), ar ? /رفض|مرفوض/ : /declined/i)
    await go('/checkout')
    await fill('promo', 'BREW15')
    await submit(button('action','quote'))
    await radio('payment', 'approve')
    await submit(page.locator('.summary form button'))
    assert.match(page.url(), /\/orders\/\d+$/)
    const order = new URL(page.url()).pathname.split('/').pop()
    assert.match(await page.locator('.summary').innerText(), /309.75/)
    assert.equal(await page.locator('.track li[aria-current=step]').count(), 1)
    if (width === 1440) await screenshot('order')
    await go('/orders', true)
    assert.equal(await page.locator(`.record[href$="/orders/${order}"]`).count(), 1)
    if (width === 390) {
      await go('/orders/' + order)
      await submit(page.locator('main form button'))
      assert.equal(await page.locator('.track').count(), 0)
    }
    await go('/cart')
    assert.equal(await page.locator('.cart-line').count(), 0)
    await go('/addresses')
    await submit(button('action','delete'))
    assert.equal(await main().locator('input[name=address_id]').count(), 0)
    await go('/password', true)
    await fill('current_password', password)
    await fill('password', 'ChangedBrowserDemo!2026')
    await submit(form().locator('button'))
    assert.ok(page.url().endsWith('/login'))
    await fill('email', email)
    await fill('password', 'ChangedBrowserDemo!2026')
    await submit(form().locator('button'))
    await submit(page.locator('form[action$="/logout"] button'))
    await go('/login')

    // Administrator uses seeded account and actual reports, no mock dashboard.
    await fill('email', 'admin@finjan.example')
    await fill('password', 'FinjanAdminDemo!2026')
    // Admin preference can redirect to English; navigate to this scenario locale afterwards.
    await Promise.all([page.waitForNavigation(), form().locator('button').click()])
    await go('/admin/', true)
    assert.equal(await page.locator('.metrics a').count(), 4)
    if (width === 390) {
      const menu = page.locator('.admin-menu')
      assert.equal(await menu.evaluate(el => el.open), false)
      await menu.locator('summary').click()
      assert.equal(await menu.evaluate(el => el.open), true)
      await menu.locator('summary').click()
    }
    await screenshot('admin')
    for (const table of ['products','categories','product_variants','option_groups','product_options','suppliers',
      'inventory_items','promo_codes','delivery_zones']) await go('/admin/manage/' + table, true)
    if (width === 1440) {
      await go('/admin/manage/products?id=9', true)
      await screenshot('manage')
    }
    await go('/admin/recipes/93', true)
    await go('/admin/inventory', true)
    if (width === 768) await screenshot('inventory')
    await go('/admin/inventory/1/movements', true)
    await go('/admin/procurement', true)
    for (const kind of ['daily','monthly','customers','products','pending','promos'])
      await go('/admin/reports?kind=' + kind + '&start=2026-07-01&end=2026-12-31', true)
    if (width === 1440) await screenshot('report')
    await go('/admin/orders/' + order)
    if (width !== 390) {
      for (const status of ['Preparing','Ready','Out for Delivery','Delivered'])
        await submit(button('status', status))
    } else assert.equal(await page.locator('.track').count(), 0)

    // Full catalog-to-procurement browser writes are repeated in both locales at desktop size.
    if (width === 1440) {
      const suffix = Date.now().toString().slice(-8)
      const enName = 'Browser ' + suffix
      const arName = 'اختبار ' + suffix
      const save = async (table, fields, checks = [], image = false) => {
        await go('/admin/manage/' + table)
        for (const [name, value] of Object.entries(fields)) {
          const tag = await input(name).evaluate(el => el.tagName)
          if (tag === 'SELECT') await select(name, value)
          else await fill(name, value)
        }
        for (const name of checks) await input(name).check()
        if (image) await input('image').setInputFiles(path.resolve(__dirname, '../finjan/static/images/products/057.webp'))
        await submit(form().locator('button'))
        const record = page.locator('.management-record').first().locator('a').first()
        return new URL(await record.getAttribute('href'), origin).searchParams.get('id')
      }
      const supplier = await save('suppliers', {name:enName,email:`${suffix}@example.test`,phone:'010'}, ['is_active'])
      const item = await save('inventory_items', {supplier_id:supplier,name_en:enName,name_ar:arName,unit:'piece',item_type:'Equipment'})
      const category = await save('categories', {name_en:enName,name_ar:arName})
      const product = await save('products', {category_id:category,name_en:enName,name_ar:arName,
        description_en:'Browser test equipment',description_ar:'أداة اختبار',product_type:'Equipment'}, [], true)
      const variant = await save('product_variants', {product_id:product,sku:'B'+suffix,label_en:'Standard',label_ar:'قياسي',price:100}, ['is_active'])
      await go('/admin/recipes/' + variant)
      await select('inventory_item_id', item)
      await fill('required_quantity', 1)
      await submit(button('action','save'))
      await go('/admin/manage/products?id=' + product)
      await input('is_active').check()
      await submit(form().locator('button'))
      const group = await save('option_groups', {product_id:product,name_en:'Browser group '+suffix,name_ar:'خيارات '+suffix})
      await save('product_options', {group_id:group,name_en:'Browser option',name_ar:'خيار',price_delta:5}, ['is_default','is_active'])
      await save('promo_codes', {code:'B'+suffix,discount_type:'Fixed',discount_value:5,minimum_amount:0,
        usage_limit:10,per_user_limit:1,valid_from:'2026-01-01T00:00',valid_until:'2027-01-01T00:00'}, ['is_active'])
      await save('delivery_zones', {name_en:enName,name_ar:arName,fee:10,min_minutes:15,max_minutes:30}, ['is_active'])
      await go('/admin/inventory')
      const itemForm = () => page.locator(`main form:has(input[name=inventory_item_id][value="${item}"])`)
      await itemForm().locator('[name=quantity]').fill('5')
      await submit(button('action','threshold',itemForm()))
      await itemForm().locator('[name=quantity]').fill('6')
      await submit(button('action','reorder',itemForm()))
      await go('/admin/procurement')
      const incoming = page.locator('main article').filter({hasText:ar ? arName : enName}).first()
      await submit(incoming.locator('button[value=receive]'))
      await go('/admin/inventory')
      await itemForm().locator('[name=quantity]').fill('-1')
      await itemForm().locator('[name=reason]').fill('Browser test')
      await submit(button('action','adjust',itemForm()))
      await itemForm().locator('[name=quantity]').fill('2')
      await submit(button('action','reorder',itemForm()))
      await go('/admin/procurement')
      await submit(page.locator('main article').filter({hasText:ar ? arName : enName}).first().locator('button[value=cancel]'))
      await go('/admin/inventory/' + item + '/movements')
      assert.ok(await page.locator('tbody tr').count() >= 2)
    }
    await go('/admin/reports?kind=products&start=2026-07-01&end=2026-12-31')
    assert.deepEqual(accessibility, [], JSON.stringify(accessibility))
    console.log('PASS', label, checks, 'screen/interaction checks; axe spot checks clean')
  } finally {
    await page.close()
  }
}

async function run() {
  const browser = await chromium.launch({channel:'chrome'})
  try {
    for (const width of [1440, 768, 390]) {
      for (const language of ['en','ar']) await scenario(browser, language, width)
    }
  } finally { await browser.close() }
}
run().catch(error => { console.error(error); process.exitCode = 1 })
