import {directions, categories, products, options, zones} from './catalog.js'

const root = document.documentElement
const design = Number(root.dataset.design)
const bayt = design===4 ? await import('./preview-4/bayt.js') : null
const key = `finjan-preview-${design}`
const $ = selector => document.querySelector(selector)
const product = id => products.find(p => p.id === id)
let ar = new URLSearchParams(location.search).get('lang') === 'ar'
const t = (en, arabic) => ar ? arabic : en
const local = pair => pair[Number(ar)]
const money = value => `<bdi>${value.toLocaleString(ar?'ar-EG':'en-EG',{minimumFractionDigits:Number.isInteger(value)?0:2,maximumFractionDigits:2})} ${t('EGP','ج.م')}</bdi>`
const paths = {
  cup:'M3 10h15v2a7.5 7.5 0 0 1-15 0zM18 10h1a3 3 0 0 1 0 6h-2M2 22h18M7 7c-3-3 3-3 1-6m4 6c-2-2 3-3 2-5',
  bag:'M4 7h16l1 14H3zM8 9V6a4 4 0 0 1 8 0v3',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6',
  arrow:'M3 12h18m-7-7 7 7-7 7',
  plus:'M4 12h16M12 4v16', minus:'M4 12h16',
  globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c-6 4-6 16 0 20 6-4 6-16 0-20Z',
  pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  moon:'M20 15A9 9 0 0 1 9 3a10 10 0 1 0 11 12ZM17 2v7M13.5 5.5h7',
  cloud:'M7 19a5 5 0 1 1 0-10 6 6 0 0 1 12 2 4 4 0 0 1-1 8ZM7 14q2-2 4 0t4 0',
  sun:'M18 12a6 6 0 1 1-12 0 6 6 0 0 1 12 0ZM12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
  check:'M4 12l5 5L21 5'
}
const icon = name => `<svg aria-hidden="true" class="${name}" viewBox="0 0 24 24"><path d="${paths[name]}"/></svg>`
const picture = id => `<img src="${design?'../':''}images/${bayt?'bayt/':''}${id}.webp" alt="">`
const btn = (url, text) => `<a class="primary" href="#${url}">${text} ${icon('arrow')}</a>`
const brand = () => `<a class="brand" href="#home">${icon(['cup','cup','moon','sun','cup','cloud'][design])}${t('Finjan','فنجان')}${bayt?`<small lang="${t('ar','en')}">${t('بيت البن','Bayt Al-Bun')}</small>`:''}</a>`
const language = () => `<button id="language" lang="${t('ar','en')}">${icon('globe')}${t('العربية','English')}</button>`

function indexPage() {
  return `<header><div class="bar">${brand()}${language()}</div></header>
    <main class="gallery"><h1>${t('Five ways to experience Finjan','خمس تجارب لفنجان')}</h1>
    <p>${t('Explore the menu, try a delivery order or visit the admin dashboard. Each preview has its own demo cart.','تصفّح القائمة وجرّب التوصيل أو افتح لوحة الإدارة. لكل معاينة سلة تجريبية مستقلة.')}</p>
    <div class="gallery-grid">${directions.slice(1).map((d,i)=>`
      <a href="preview-${i+1}/${ar?'?lang=ar':''}">
      ${picture('hero'+(i+1))}<div><small>0${i+1}</small><h2>${local(d)}</h2>
      ${icon('arrow')}<p>${t(d[2],d[3])}</p></div></a>`).join('')}</div></main>`
}

let storageError = false
let cart = []
try {
  const saved = JSON.parse(localStorage.getItem(key) || '[]')
  cart = saved.filter(line => line && product(line.id) && line.id !== 64 &&
    Number.isInteger(line.qty) && line.qty >= 1 && line.qty <= 99 &&
    Array.isArray(line.choices) && options(product(line.id)).length === line.choices.length &&
    options(product(line.id)).every((group,i)=>Number.isInteger(line.choices[i]) && line.choices[i]>0 && line.choices[i]<group.length))
} catch { storageError = true }

function save() {
  try { localStorage.setItem(key, JSON.stringify(cart)) }
  catch { storageError = true }
}
const selected = line => options(product(line.id)).map((group,i)=>group[line.choices[i]])
const cost = line => line.qty * (product(line.id).price + selected(line).reduce((sum,x)=>sum+x[2],0))
const subtotal = () => cart.reduce((sum,line)=>sum+cost(line),0)
let category = 0, search = '', draft, confirmation
let delivery = {zone:0, promo:'', payment:'approve'}
const nav = () => `<header><div class="bar">${brand()}
  <nav><a href="#menu">${t('Menu','القائمة')}</a><a href="#beans">${t('Coffee beans','حبوب القهوة')}</a>
  ${bayt?bayt.links(t):''}
  <a href="#admin">${t('Admin','الإدارة')}</a></nav>
  <div class="actions">${language()}<a class="bag-link" href="#cart">${icon('bag')}<span>${t('Cart','السلة')}</span> ${cart.reduce((n,l)=>n+l.qty,0)}</a></div>
  </div></header>`

function hero() {
  if (bayt) return bayt.balcony(t,btn)
  const [headline,copy,feature] = [null,
    [t('Coffee, made<br><em>to linger over.</em>','قهوة تستاهل<br><em>تاخد وقتك معاها.</em>'),
      t('A cappuccino for now, a bag of house blend for tomorrow. Delivered across Alexandria.','كابتشينو دلوقتي، وكيس من خلطة الدار لبكرة. بنوصّل في إسكندرية.'),2],
    [t('Midnight<br><em>Cold Brew</em>','كولد برو<br><em>نص الليل</em>'),
      t('Slow-steeped coffee, poured over ice.','قهوة منقوعة على مهل، نقدّمها على الثلج.'),12],
    [t('A little extra<br><em>in your step!</em>','يلا نفوق<br><em>مع فنجان!</em>'),
      t('Pick your milk, add a shot and get your iced latte on its way.','اختار الحليب وزوّد جرعة إسبريسو، واللاتيه المثلج في الطريق.'),9],
    null,
    [t('A quiet coffee break','وقت هادي للقهوة'),
      t('Choose your cup, milk and sweetness.','اختار حجم فنجانك والحليب وكمية السكر.'),2]
  ][design]
  const order = btn(`product/${feature}`,`${local(product(feature).name)} · ${money(product(feature).price)}`)
  const explore = btn('menu', t('Explore menu','تصفّح القائمة'))
  return `<section class="hero"><div class="art">${picture('hero'+design)}</div>
    <div class="copy">
    <h1>${headline}</h1><p>${copy}</p>${[2,5].includes(design)?order:explore}
    ${design===1?`<a class="beans" href="#beans">${t('Shop beans','تسوّق البن')}</a>`:''}
    </div></section>`
}

function menu() {
  const title = [null,t('Our menu','قائمتنا'),t('The collection','تشكيلة فنجان'),t('Take your pick!','اختار على مزاجك!'),null,t('Shop coffee','تسوّق القهوة')][design]
  return `${bayt?bayt.picks(t,icon,card):''}<section id="menu" aria-label="${t('Menu','القائمة')}" tabindex="-1"><div class="menu-top">
    ${title?`<h2>${title}</h2>`:''}
    <label class="searchbox">${icon('search')}<input type="search" aria-label="${t('Search','بحث')}" placeholder="${t('Search the menu','ابحث في القائمة')}"></label>
    </div><div class="shelf"><div class="filters">${categories.map((c,i)=>`<button data-filter="${i}" aria-pressed="${i===category}">${local(c)}</button>`).join('')}</div>
    <div id="results" aria-live="polite"></div></div></section>`
}

function card(id, style='item') {
  const p = product(id)
  return `<a href="#product/${p.id}" class="${style}">
      <div class="photo">${picture(p.id)}</div>
      <div class="caption"><h3>${local(p.name)}</h3><span>${p.id===64?t('Unavailable','غير متاح'):money(p.price)}</span></div>
      ${p.id===64?'':icon('plus')}</a>`
}

function results() {
  const fold = s => s.normalize('NFD').replace(/\p{Mark}/gu,'').toLowerCase()
  const matches = products.filter(p=>(!category || p.category===category) && fold(p.name.join(' ')).includes(fold(search.trim())))
  $('#results').innerHTML = matches.map(p=>card(p.id)).join('') ||
    `<div class="empty"><h3>${t('No matching products','لا توجد منتجات مطابقة')}</h3><button class="line" data-filter="0">${t('Clear filters','مسح الفلاتر')}</button></div>`
}

const back = () => `<a class="back" href="#menu">${icon('arrow')}${t('Back to menu','رجوع للقائمة')}</a>`
function detail() {
  const p = product(draft.id)
  return `${back()}<div class="detail"><div class="detail-photo">${picture(p.id)}</div>
    <form id="configure"><h1>${local(p.name)}</h1><p>${local(p.description)}</p>
    ${p.id===64?`<strong>${money(p.price)} · ${t('Unavailable','غير متاح')}</strong>`:`
    ${options(p).map(([label,...choices],i)=>`<fieldset><legend>${local(label)}</legend>
      <div class="choices">${choices.map((x,j)=>`<label>
        <input type="radio" name="group${i}" value="${j+1}" ${draft.choices[i]===j+1?'checked':''}>
        <span>${local(x)} ${x[2]?`<bdi dir="ltr">+${x[2]}</bdi>`:''}</span></label>`).join('')}</div></fieldset>`).join('')}
    <button class="primary">${t('Add to cart','أضف للسلة')} <output>${money(cost(draft))}</output> ${icon('plus')}</button>`}
    </form></div>${bayt?bayt.pairings(t,p.id,card):''}`
}

function cartPage() {
  return `${back()}<h1>${t('Your cart','سلتك')}</h1>${cart.length?`<div class="basket">
    <div>${cart.map((l,i)=>`<article class="row">${picture(l.id)}<div>
      <h3>${local(product(l.id).name)}</h3><p>${selected(l).map(local).join(' · ')}</p>
      <div class="stepper"><button data-dec="${i}" aria-label="${t('Decrease quantity','تقليل الكمية')}" ${l.qty===1?'disabled':''}>${icon('minus')}</button>
      <b>${l.qty}</b><button data-inc="${i}" aria-label="${t('Increase quantity','زيادة الكمية')}" ${l.qty===99?'disabled':''}>${icon('plus')}</button>
      <button class="line" data-remove="${i}">${t('Remove','حذف')}</button></div>
      </div><strong>${money(cost(l))}</strong></article>`).join('')}</div>
    <aside><h2>${t('Subtotal','المجموع الفرعي')}</h2><h3>${money(subtotal())}</h3>
    <p>${t('Choose a delivery zone and enter a promo code at checkout.','اختر منطقة التوصيل وأدخل كود الخصم عند إتمام الطلب.')}</p>
    ${btn('checkout',t('Checkout','إتمام الطلب'))}</aside></div>`:
    `<div class="empty">${icon('bag')}<h2>${t('Your cart is empty','سلتك فارغة')}</h2>${btn('menu',t('Explore menu','تصفّح القائمة'))}</div>`}`
}

function quote() {
  const code = delivery.promo.trim().toUpperCase()
  const sum = subtotal(), fee = zones[delivery.zone][2]
  let discount = 0, issue = ''
  if (code === 'BREW15') {
    if (sum >= 100) discount = sum*15/100
    else issue = t('BREW15 needs a subtotal of at least 100 EGP.','يتطلب BREW15 طلبًا بقيمة ١٠٠ ج.م على الأقل.')
  } else if (code === 'COFFEE5') discount = sum*5/100
  else if (code) issue = t('Code unavailable. Try COFFEE5 or clear the field.','الكود غير متاح. جرّب COFFEE5 أو امسح الكود.')
  return {sum,fee,discount,issue,total:sum-discount+fee}
}

function checkout() {
  return `<a class="back" href="#cart">${icon('arrow')}${t('Back to cart','رجوع للسلة')}</a>
    <h1>${t('Checkout','إتمام الطلب')}</h1><form id="checkout" class="basket">
    <div><h2>${t('Alexandria delivery','التوصيل في الإسكندرية')}</h2>
    <label>${t('Delivery zone','منطقة التوصيل')}<select name="zone">
      ${zones.map((z,i)=>`<option value="${i}" ${i===delivery.zone?'selected':''}>${local(z)} · ${z[3]}–${z[4]} ${t('min','دقيقة')}</option>`).join('')}</select></label>
    <label>${t('Promotion code (optional)','كود الخصم (اختياري)')}<input name="promo" dir="ltr" autocomplete="off" maxlength="24" aria-describedby="offer issue"></label>
    <p id="offer">${t('Use BREW15 for 15% off orders of 100 EGP or more.','استخدم BREW15 لخصم ١٥٪ على الطلبات من ١٠٠ ج.م.')}</p>
    <p id="issue" role="alert"></p>
    <fieldset><legend>${t('Simulated payment','دفع تجريبي')}</legend><div class="choices">
      ${['approve','decline'].map((v,i)=>`<label><input type="radio" name="payment" value="${v}" ${delivery.payment===v?'checked':''}>
      <span>${i?t('Decline','رفض'):t('Approve','موافقة')}</span></label>`).join('')}</div></fieldset>
    <p>${t('Demo only. No charge or delivery.','للتجربة فقط. لن يتم خصم أي مبلغ أو إرسال طلب.')}</p></div>
    <aside><h2>${t('Order summary','ملخّص الطلب')}</h2>
    ${cart.map(l=>`<div class="pair"><span>${l.qty} × ${local(product(l.id).name)}</span>${money(cost(l))}</div>`).join('')}
    <div id="totals" aria-live="polite"></div><button class="primary">${t('Place order','تأكيد الطلب')}${icon('arrow')}</button>
    <p role="alert" id="payment-error"></p></aside></form>`
}

function updateTotal() {
  const {sum,discount,fee,total,issue} = quote()
  $('#totals').innerHTML = `<dl>${[[t('Subtotal','المجموع الفرعي'),sum],[t('Discount','الخصم'),-discount],
    [t('Delivery fee','رسوم التوصيل'),fee],[t('Total','الإجمالي'),total]]
    .map(([label,amount])=>`<div class="pair"><dt>${label}</dt><dd>${money(amount||0)}</dd></div>`).join('')}</dl>`
  $('#issue').textContent = issue
  $('[name=promo]').setAttribute('aria-invalid',String(Boolean(issue)))
  $('#checkout button').disabled = Boolean(issue)
  $('#payment-error').textContent = ''
}

function receipt() {
  return `<div class="empty">${icon('check')}<h1>${t('Demo order placed','تم تأكيد الطلب التجريبي')}</h1>
    <p>#${confirmation.id} · ${local(zones[confirmation.zone])} · ${money(confirmation.total)}</p>
    <p>${t('No payment was taken or delivery scheduled.','لم يُخصم أي مبلغ ولم يُحدّد توصيل فعلي.')}</p>
    ${btn('menu',t('Back to menu','رجوع للقائمة'))}</div>`
}

// Admin examples live only for the current tab's page lifetime.
const orders = [{id:151,zone:1,total:175,status:0},{id:150,zone:3,total:220,status:1},{id:149,zone:2,total:105,status:3}]
const stock = [
  {name:['House espresso beans','حبوب خلطة الإسبريسو'],amount:4200,min:1000,pending:0},
  {name:['Cocoa powder','مسحوق الكاكاو'],amount:90,min:100,pending:500},
  {name:['Chai blend','خلطة شاي ماسالا'],amount:60,min:100,pending:0}
]
let tab = 0
function dashboard() {
  const stages = [t('Placed','تم الطلب'),t('Preparing','قيد التحضير'),t('Ready','جاهز'),t('Out for delivery','خرج للتوصيل'),t('Delivered','تم التوصيل')]
  const tabs = [t('Orders','الطلبات'),t('Inventory','المخزون'),t('Procurement','طلبات التوريد'),t('Sales','المبيعات')]
  const grams = n => `${n} ${t('g','جم')}`
  const action = (kind,i,text) => `<button class="primary" data-${kind}="${i}">${text}</button>`
  const sales = [890,1020,640,1275,945,1350,1180]
  const days = t('Sat Sun Mon Tue Wed Thu Fri','السبت الأحد الاثنين الثلاثاء الأربعاء الخميس الجمعة').split(' ')
  const content = [
    orders.map((o,i)=>`<article class="record"><h3>#${o.id} · ${local(zones[o.zone])}</h3>${money(o.total)}
      <span>${stages[o.status]}</span>${o.status<4?action('advance',i,`${icon('arrow')} ${stages[o.status+1]}`):icon('check')}</article>`).join(''),
    stock.map((s,i)=>`<article class="record"><h3>${local(s.name)}</h3><span>${grams(s.amount)} / ${t('Min','الحد الأدنى')} ${grams(s.min)}</span>
      <strong>${s.amount>s.min?t('Available','متاح'):t('Low stock','مخزون منخفض')}</strong>
      ${s.pending?t('Pending','قيد الانتظار'):s.amount<=s.min?action('reorder',i,t('Reorder 500 g','اطلب ٥٠٠ جم')):''}</article>`).join(''),
    stock.map((s,i)=>s.pending?`<article class="record"><h3>${local(s.name)}</h3>${grams(s.pending)}
      <span>${t('Pending','قيد الانتظار')}</span>${action('receive',i,t('Receive','استلام'))}</article>`:'').join('') ||
      `<p>${t('No pending deliveries. Received items are in inventory.','لا توجد طلبات معلّقة. تمت إضافة الكميات المستلمة إلى المخزون.')}</p>`,
    `<h3>${t('Last week','الأسبوع الماضي')} · ${money(sales.reduce((a,b)=>a+b))}</h3>`+
      sales.map((v,i)=>`<div class="sale"><span>${days[i]}</span><meter min="0" max="1350" value="${v}" aria-label="${days[i]}"></meter>${money(v)}</div>`).join('')
  ]
  return `${back()}<h1>${t('Admin dashboard','لوحة الإدارة')}</h1>
    <p>${t('Demo data for Alexandria. Refresh to reset dashboard changes.','بيانات تجريبية لفرع الإسكندرية. أعد تحميل الصفحة لإعادة ضبط اللوحة.')}</p>
    <div class="filters">${tabs.map((name,i)=>`<button data-tab="${i}" aria-pressed="${i===tab}">${name}</button>`).join('')}</div>
    <section class="panel" aria-live="polite"><h2>${tabs[tab]}</h2>${content[tab]}</section>`
}

function render(focus) {
  bayt?.stop()
  root.lang = t('en','ar')
  root.dir = t('ltr','rtl')
  const page = location.hash.slice(1)
  let content
  if (!design) document.body.innerHTML = indexPage()
  else {
    if (page === 'cart' || page==='checkout' && !cart.length) content = cartPage()
    else if (page === 'checkout') content = checkout()
    else if (page === 'admin') content = dashboard()
    else if (page === 'placed' && confirmation) content = receipt()
    else if (page.startsWith('product/') && draft) content = detail()
    else if (bayt) content = bayt.info(page,t,btn,picture,zones,money)
    document.body.innerHTML = `${nav()}<main class="${content?'inner':'home'}">
      ${storageError?`<p role="alert">${t('Storage unavailable. Your cart may be lost on reload.','التخزين غير متاح. قد تُفقد السلة عند إعادة التحميل.')}</p>`:''}
      ${content || hero()+menu()}</main>
      <footer><span>${icon('pin')}${t('Alexandria, Egypt','الإسكندرية، مصر')}</span>
      ${bayt?bayt.links(t):''}<a href="../${ar?'?lang=ar':''}">${t('All previews','كل المعاينات')}</a></footer>`
    if ($('#menu')) {
      $('input[type=search]').value = search
      results()
      bayt?.start(t,ar)
    }
    if ($('#checkout')) {
      $('[name=promo]').value = delivery.promo
      updateTotal()
    }
    if (bayt && content) bayt.setupInfo(t)
  }
  document.title = `${$('h1').innerText.replace(/\n/g,' ')} | ${t('Finjan','فنجان')}`
  const target = $(focus || 'main') || $('main')
  if (target.matches('main')) target.tabIndex = -1
  if (focus) target.focus({preventScroll:true})
}

function navigate() {
  const hash = location.hash
  const p = hash.startsWith('#product/') && product(Number(hash.slice(9)))
  draft = p ? {id:p.id,qty:1,choices:options(p).map(()=>1)} : null
  if (hash==='#beans' || hash==='#home' || hash==='#picks' || !hash) {
    category = hash==='#beans'?5:0
    search = ''
  }
  const jump = bayt && hash==='#picks'?'#picks':design && ['#menu','#beans'].includes(hash)?'#menu':null
  render(jump || 'main')
  if (jump) $(jump).scrollIntoView()
  else scrollTo(0,0)
}
window.addEventListener('hashchange',navigate)
document.addEventListener('input',({target})=>{
  if (target.type==='search') {
    search = target.value
    results()
  } else if (target.form?.id==='configure') {
    draft.choices[Number(target.name.slice(5))] = Number(target.value)
    $('output').innerHTML = money(cost(draft))
  } else if (target.form?.id==='checkout') {
    delivery[target.name] = target.name==='zone'?Number(target.value):target.value
    updateTotal()
  }
})

document.addEventListener('submit',event=>{
  event.preventDefault()
  if (event.target.id==='configure') {
    cart.push(draft)
    save()
    location.hash = 'cart'
  } else if (event.target.id==='checkout' && cart.length && !quote().issue) {
    if (delivery.payment==='decline') {
      $('#payment-error').textContent = t('Payment declined. Select Approve to retry. Your cart is saved.','رُفض الدفع. اختر موافقة للمحاولة مجددًا. سلتك محفوظة.')
      return
    }
    confirmation = {id:orders[0].id+1,zone:delivery.zone,total:quote().total,status:0}
    orders.unshift(confirmation)
    cart = []
    save()
    delivery = {zone:0,promo:'',payment:'approve'}
    location.hash = 'placed'
  }
})

document.addEventListener('click',event=>{
  const button = event.target.closest('button')
  if (event.target.closest('nav [href="#menu"]')) {
    category = 0
    search = ''
  }
  if (event.target.closest('a[href="#menu"],a[href="#beans"],a[href="#home"]')?.hash === location.hash && location.hash) {
    event.preventDefault()
    navigate()
  }
  if (!button) return
  if (button.id==='language') {
    ar = !ar
    const url = new URL(location.href)
    url.searchParams.set('lang',ar?'ar':'en')
    history.replaceState(null,'',url)
    render('#language')
    return
  }
  const [action,index] = Object.entries(button.dataset)[0] || []
  if (!action) return
  const i = Number(index)
  if (action==='filter') {
    category = i
    search = $('input[type=search]').value = ''
    document.querySelectorAll('.filters button').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.filter===i)))
    results()
    $(`[data-filter="${i}"]`).focus({preventScroll:true})
  } else if (['inc','dec','remove'].includes(action)) {
    if (action==='remove') cart.splice(i,1)
    else cart[i].qty += action==='inc'?1:-1
    save()
    const next = action==='dec' && cart[i].qty===1?'inc':action==='inc' && cart[i].qty===99?'dec':action
    render(cart.length?`[data-${next}="${Math.min(i,cart.length-1)}"]`:'main')
  } else {
    if (action==='tab') tab = i
    if (action==='advance') orders[i].status++
    if (action==='reorder') stock[i].pending = 500
    if (action==='receive') {
      stock[i].amount += stock[i].pending
      stock[i].pending = 0
    }
    render(`[data-tab="${tab}"]`)
  }
})
navigate()
