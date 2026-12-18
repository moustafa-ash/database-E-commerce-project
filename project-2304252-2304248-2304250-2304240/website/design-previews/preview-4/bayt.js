const pages = {
  brew:['Brew guide','طريقة التحضير'],
  story:['Our story','حكايتنا'],
  faq:['FAQs','أسئلة'],
  contact:['Contact us','تواصل معنا']
}

function links(t) {
  return Object.entries(pages).map(([id,label])=>`<a href="#${id}" ${location.hash==='#'+id?'aria-current="page"':''}>${t(...label)}</a>`).join('')
}

function info(page,t,btn,picture,zones,money) {
  if (!Object.hasOwn(pages,page)) return ''
  const title = `<h1>${t(...pages[page])}</h1>`
  const spread = (art,body)=>`<article class="spread"><div class="print">${art}</div><div>${title}${body}</div></article>`
  if (page==='story') return spread('<img src="../images/hero4.webp" alt="">',`
    <h2>${t('A seat on the Corniche','كرسي على الكورنيش')}</h2>
    <p>${t('Pull up a chair. A spoon taps the rim of a cup, the shutters open, and the first sail of the morning slips past the citadel. That’s our favourite hour in Alexandria.','قرّب كرسيك. معلقة بتخبط في طرف الفنجان، والشبابيك بتتفتح، وأول مركب شراعي بيعدّي قدام القلعة. ده أكتر وقت بنحبّه في إسكندرية.')}</p>
    <p>${t('We named our café Finjan after the little cup that gives us an excuse to stay a bit longer. At Bayt Al-Bun, the espresso we pour here and the house blend you take home start with the same beans.','سمّينا المكان فنجان، على اسم الحاجة الصغيرة اللي بتخلّينا نطوّل القعدة شوية. في بيت البن، الإسبريسو اللي بتشربه هنا وخلطة الدار اللي بتاخدها معاك بيتحضّروا من نفس البن.')}</p>
    ${btn('product/33',t('Try our house blend','جرّب خلطة الدار'))}`)
  if (page==='brew') return spread(picture(25),`
    <h2>${t('A V60 at home','قهوة مقطّرة في البيت')}</h2>
    <label for="cups">${t('How many cups?','هتحضّر كام فنجان؟')}</label>
    <input id="cups" type="range" min="1" max="4" step="1" value="${cups}">
    <div class="cup-scale" aria-hidden="true">${[1,2,3,4].map(n=>`<span>${n}</span>`).join('')}</div>
    <ol>
      <li>${t('Rinse the paper filter in the dripper with hot water. Discard the rinse water.','اشطف الفلتر الورقي في القمع بمياه سخنة، وبعدها فضّي المياه.')}</li>
      <li>${t('Add','ضيف')} <strong id="grounds">15</strong> ${t('g of medium-ground coffee. Level the bed.','جرام بن مطحون وسط وسوّي سطح البن.')}</li>
      <li>${t('Pour','صبّ')} <strong id="bloom">45</strong> ${t('g of hot water over the grounds. Wait 30 seconds.','جرام مياه سخنة على البن واستنى ٣٠ ثانية.')}</li>
      <li>${t('Pour slowly in circles until the scale reads','كمّل الصبّ بالراحة في دواير لحد ما الميزان يوصل إلى')} <strong id="water">250</strong> ${t('g in total. Let it drain and serve.','جرام إجمالي. استنى لحد ما القهوة تتصفّى وقدّمها.')}</li>
    </ol>${btn('beans',t('Choose your beans','اختار البن'))}`)
  if (page==='faq') {
    const questions = [
      [t('Where do you deliver?','بتوصّلوا فين؟'),t('We deliver to six areas in Alexandria. Check the delivery time and fee for each one.','بنوصّل لست مناطق في إسكندرية. شوف وقت التوصيل وتكلفته لكل منطقة.')+
        zones.map(z=>`<span class="pair">${t(...z)} <span><bdi dir="ltr">${z[3]}–${z[4]}</bdi> ${t('min','دقيقة')}</span>${money(z[2])}</span>`).join('')],
      [t('Can I choose a milk alternative?','فيه بدائل للحليب؟'),t('For milk drinks, choose oat or almond milk for an extra 15 EGP.','في المشروبات بالحليب، ممكن تختار حليب الشوفان أو اللوز بزيادة ١٥ جنيه.')],
      [t('Which grind should I order?','أختار أنهي درجة طحن؟'),t('Choose whole beans for your own grinder, medium for a V60, or fine for espresso.','اختار حبوب كاملة لو عندك مطحنة، وطحن وسط للقهوة المقطّرة، وناعم للإسبريسو.')],
      [t('How do I use a discount?','أستخدم الخصم إزاي؟'),t('Enter BREW15 at checkout for 15% off a subtotal of 100 EGP or more. Delivery is added afterwards.','اكتب BREW15 عند إتمام الطلب لخصم ١٥٪ على الطلبات من ١٠٠ جنيه. التوصيل بيتضاف بعد الخصم.')],
      [t('Will this preview charge me?','هل هدفع في المعاينة؟'),t('No. Payments and delivery are simulated. Your cart stays in this browser.','لأ، الدفع والتوصيل للتجربة بس. سلتك بتفضل محفوظة في المتصفح ده.')]
    ]
    return spread(picture(2),questions.map(([q,a],i)=>`<details ${i===0?'open':''}><summary>${q}</summary><div>${a}</div></details>`).join('')+
      btn('contact',t('Ask a question','اسألنا')))
  }
  return spread(picture(17),`<p>${t('Need help with a drink, an order or delivery in Alexandria?','عندك سؤال عن مشروب، طلب أو توصيل في إسكندرية؟')}</p>
    <form id="message">
      <label>${t('Topic','الموضوع')}<select id="topic"><option>${t('Coffee','القهوة')}</option><option>${t('My order','طلبي')}</option><option>${t('Delivery','التوصيل')}</option></select></label>
      <label>${t('Your message','رسالتك')}<textarea id="note" dir="auto" required maxlength="600" rows="4"></textarea></label>
      <small>${t('Demo only. Nothing is sent or saved.','للتجربة فقط. الرسالة مش هتتبعت ولا هتتحفظ.')}</small>
      <button class="primary">${t('Preview message','معاينة الرسالة')}</button>
      <output id="draft-message" dir="auto"></output>
    </form>`)
}

let message = '', topic = 0, cups = 1
function setupInfo(t) {
  const slider = document.querySelector('#cups')
  if (slider) {
    slider.oninput = () => {
      cups = slider.valueAsNumber
      slider.style.setProperty('--fill', `${(cups-1)*100/3}%`)
      document.querySelectorAll('.cup-scale span').forEach((n,i)=>n.classList.toggle('active',i+1===cups))
      document.querySelector('#grounds').textContent = cups*15
      document.querySelector('#bloom').textContent = cups*45
      document.querySelector('#water').textContent = cups*250
    }
    slider.oninput()
  }
  const form = document.querySelector('#message')
  if (!form) return
  const note = form.querySelector('textarea'), subject = form.querySelector('select'), output = form.querySelector('output')
  note.value = message
  subject.selectedIndex = topic
  form.oninput = () => {
    message = note.value
    topic = subject.selectedIndex
    output.textContent = ''
    note.setCustomValidity(message.trim()?'':t('Write a message first.','اكتب رسالتك الأول.'))
  }
  form.onsubmit = e => {
    e.preventDefault()
    output.textContent = `${subject.value} · ${message.trim()}`
  }
}

function picks(t,icon,card) {
  return `<section id="picks" tabindex="-1" aria-labelledby="pick-title" aria-roledescription="${t('carousel','عرض شرائح')}">
    <div class="pick-bar"><h2 id="pick-title">${t('Popular picks','اختيارات الكل بيحبّها')}</h2>
      <div class="controls">
        <button id="rotate"></button>
        <button class="previous" aria-label="${t('Previous picks','الاختيارات السابقة')}">${icon('arrow')}</button>
        <button class="next" aria-label="${t('Next picks','الاختيارات التالية')}">${icon('arrow')}</button>
      </div>
    </div>
    <div class="slides">${[9,2,17,12,33,50,25,41].map(id=>card(id,'pick')).join('')}</div>
  </section>`
}

function pairings(t,id,card) {
  const choices = [25,33,64].includes(id)?[33,25,17,12]:[33,9,2,41]
  return `<section class="related"><h2>${t('You might also like','ممكن يعجبك كمان')}</h2>
    <div>${choices.filter(n=>n!==id).slice(0,3).map(n=>card(n,'suggestion')).join('')}</div></section>`
}

// The animation shares the print's coordinates. The shoreline, boats, cup and rail stay still.
function water() {
  return Array.from({length:14},(_,band)=>{
    const y = 435+band*16
    const end = Math.min(1380, 1130-(y-586)*8)
    let glints = '', shadows = ''
    for (let x=band%2*26; x<end; x+=53) {
      if ((x<196 && y>556) || (x>930 && x<1220 && y<508)) continue
      const seed = Math.sin(x+band*73)
      const length = Math.round(17+seed*11+band)
      const segment = `M${x} ${y+Math.round(seed*6)}q${length/3} -3 ${length} -1l-9 1 -8 2Z`
      if ((band+x)%3) glints+=segment
      else shadows+=segment
    }
    return `<g class="ripple" style="animation-delay:-${band*1.73}s;animation-duration:${3.2+band%5*.7}s">
      <path fill="#fff4bf" d="${glints}"/><path fill="#064840" d="${shadows}"/></g>`
  }).join('')
}

const photo = new URLSearchParams(location.search).get('hero')==='photo'

// Project small wave crests onto the water between the horizon and the rail.
// The two interfering swells turn individual crests towards the sun in sequence.
function sunlitWater(canvas) {
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const crests = []
  for (let i=0;i<4200;i++) {
    const x = Math.random()*1410, y = Math.random()*270
    if (y>295-.14*x || y>222-.066*x || (x<222 && y>120)) continue
    if (y<78 && ((x>965 && x<1040) || (x>1124 && x<1208))) continue
    const depth = .35+y/155
    const sun = Math.exp(-(((x-345)/(128+y*.4))**2))
    const width = depth*(2+Math.random()*9)
    crests.push({x,y,depth,sun,width,phase:Math.random()*6.28})
  }
  let frame, last, time=0, visible=false, playing=false
  function draw(now) {
    frame = requestAnimationFrame(draw)
    if (now-last<32) return
    time += Math.min(50,now-last || 0)/1000
    last = now
    ctx.clearRect(0,0,canvas.width,canvas.height)
    for (const {x,y,depth,sun,width,phase} of crests) {
      const swell = Math.sin(.024*x+.22*y-2.7*time)
      const ripple = Math.cos(.07*x-.37*y+4*time+phase)
      const light = .55*swell+.45*ripple
      if (Math.abs(light)<.45) continue
      ctx.fillStyle = light<0?'#063c50':sun>.24?'#fff6d3':'#dafbff'
      ctx.globalAlpha = light<0 ? .28*light*light : (.4+.6*sun)*light**4
      ctx.beginPath()
      ctx.ellipse(x+depth*ripple*3,y+depth*swell,width,depth*(.5+sun),.04*ripple,0,Math.PI*2)
      ctx.fill()
    }
  }
  function sync() {
    cancelAnimationFrame(frame)
    if (visible && playing) frame = requestAnimationFrame(draw)
  }
  const observer = new IntersectionObserver(([entry])=>{visible=entry.isIntersecting; sync()})
  observer.observe(canvas)
  return {
    play(enabled) { playing=enabled; sync() },
    destroy() { observer.disconnect(); cancelAnimationFrame(frame) }
  }
}

function balcony(t,btn) {
  const flock = [[19,0,1],[24,84,.66],[22,30,.78],[29,112,.49]]
  return `<section class="balcony${photo?' photographic':''}">
    <div class="seascape" aria-hidden="true">
      <img src="../images/hero4${photo?'-photo':''}.webp" alt="" fetchpriority="high">
      ${photo?'<canvas width="1410" height="270"></canvas>':''}
      <svg viewBox="0 0 2021 778" class="tide">
        ${photo?'':water()}
        <g class="steam"><path d="M1520 478q20-27-3-52t4-61"/><path d="M1550 484q20-27-3-52t4-62"/></g>
        ${flock.map(([seconds,y,size],i)=>`<g class="flight" style="animation-duration:${seconds}s;animation-delay:-${seconds*(.38+i*.057)}s">
          <g transform="translate(0,${y}) scale(${size})" class="gull">
            <path class="wings" style="animation-delay:-${i*.54}s" d="M-49 -17Q-23 -19 0 0Q21 -22 49 -20Q18 -14 0 9Q-24 -10 -49 -17Z"/>
            <path d="M-9 2Q-1 -6 7 2L13 3L5 5L-1 10Z"/>
          </g></g>`).join('')}
      </svg>
    </div>
    <div class="invitation">
      <h1>${t('Coffee by <em>the sea</em>','قهوة على <em>البحر</em>')}</h1>
      <p>${t('From our Alexandria café to your doorstep.','من بيت البن في إسكندرية لحد باب بيتك.')}</p>
      ${btn('picks',t('Explore menu','تصفّح المنيو'))}
    </div>
    <button id="motion"></button>
  </section>`
}

const reduce = matchMedia('(prefers-reduced-motion: reduce)')
let paused = reduce.matches
let stopped = reduce.matches
let timer
let reflections
function toggleIcon(toggle,off,name) {
  toggle.setAttribute('aria-label',name)
  toggle.title = name
  toggle.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${off?'M7 4L20 12L7 20Z':'M8 5V19M16 5V19'}"/></svg>`
}

function stop() {
  clearInterval(timer)
  reflections?.destroy()
  reflections = null
  reduce.onchange = null
}
function start(t,ar) {
  const scene = document.querySelector('#motion')
  if (photo) reflections = sunlitWater(document.querySelector('.seascape canvas'))
  const rotate = document.querySelector('#rotate')
  const slides = document.querySelector('.slides')
  function update() {
    document.querySelector('.balcony').classList.toggle('paused',paused)
    reflections?.play(!paused)
    toggleIcon(scene,paused,paused?t('Play seaside animation','شغّل حركة البحر'):t('Pause seaside animation','أوقف حركة البحر'))
    toggleIcon(rotate,stopped,stopped?t('Play slideshow','تشغيل العرض'):t('Pause slideshow','إيقاف العرض'))
  }
  scene.onclick = () => { paused = !paused; update() }
  rotate.onclick = () => { stopped = !stopped; update() }
  reduce.onchange = () => { paused = stopped = reduce.matches; update() }
  update()
  function slide(step) {
    const limit = slides.scrollWidth-slides.clientWidth
    const pos = Math.abs(slides.scrollLeft)
    const pitch = Math.abs(slides.children[1].offsetLeft-slides.children[0].offsetLeft)
    let target = pos + step*pitch
    if (step>0 && pos>=limit-2) target = 0
    if (step<0 && pos<2) target = limit
    slides.scrollTo({left:(ar?-1:1)*target,behavior:reduce.matches?'instant':'smooth'})
  }
  function pause() {
    stopped = true
    update()
  }
  slides.onpointerdown = pause
  slides.addEventListener('focusin',pause)
  document.querySelector('.previous').onclick = () => { pause(); slide(-1) }
  document.querySelector('.next').onclick = () => { pause(); slide(1) }
  timer = setInterval(()=>{
    if (stopped || document.hidden || slides.matches(':hover')) return
    const bounds = slides.getBoundingClientRect()
    if (bounds.bottom>0 && bounds.top<innerHeight) slide(1)
  },5500)
}

export {links,info,setupInfo,picks,pairings,balcony,start,stop}
