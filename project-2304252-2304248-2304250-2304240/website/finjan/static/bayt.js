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


const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const motion = document.querySelector('#motion');
const slides = document.querySelector('.slides');
const rotate = document.querySelector('#rotate');
const adminMenu = document.querySelector('.admin-menu');
if (adminMenu) {
  const compact = matchMedia('(max-width: 720px)');
  const updateMenu = () => { adminMenu.open = !compact.matches; };
  compact.addEventListener('change', updateMenu);
  updateMenu();
}

function switchButton(button, stopped) {
  button.textContent = stopped ? '▶' : 'Ⅱ';
  button.setAttribute('aria-label', stopped ? button.dataset.play : button.dataset.pause);
  button.title = button.getAttribute('aria-label');
}

if (motion) {
  const reflections = sunlitWater(document.querySelector('.seascape canvas'));
  let paused = reducedMotion.matches;
  function updateMotion() {
    document.querySelector('.balcony').classList.toggle('paused', paused);
    reflections?.play(!paused);
    switchButton(motion, paused);
  }
  motion.addEventListener('click', () => { paused = !paused; updateMotion(); });
  reducedMotion.addEventListener('change', () => { paused = reducedMotion.matches; updateMotion(); });
  updateMotion();
}

if (slides && rotate) {
  const rtl = document.documentElement.dir === 'rtl';
  let stopped = reducedMotion.matches;
  function updateSlide() { switchButton(rotate, stopped); }
  function pause() { stopped = true; updateSlide(); }
  function slide(step) {
    if (slides.children.length < 2) return;
    const limit = slides.scrollWidth - slides.clientWidth;
    const pos = Math.abs(slides.scrollLeft);
    const pitch = Math.abs(slides.children[1].offsetLeft - slides.children[0].offsetLeft);
    let target = Math.max(0, Math.min(limit, pos + step * pitch));
    if (step > 0 && pos >= limit - 2) target = 0;
    if (step < 0 && pos < 2) target = limit;
    slides.scrollTo({left: (rtl ? -1 : 1) * target, behavior: reducedMotion.matches ? 'instant' : 'smooth'});
  }
  rotate.addEventListener('click', () => { stopped = !stopped; updateSlide(); });
  document.querySelector('.previous').addEventListener('click', () => { pause(); slide(-1); });
  document.querySelector('.next').addEventListener('click', () => { pause(); slide(1); });
  slides.addEventListener('pointerdown', pause);
  slides.addEventListener('focusin', pause);
  reducedMotion.addEventListener('change', () => { stopped = reducedMotion.matches; updateSlide(); });
  updateSlide();
  setInterval(() => {
    const bounds = slides.getBoundingClientRect();
    if (!stopped && !document.hidden && !slides.matches(':hover') && bounds.bottom > 0 && bounds.top < innerHeight) slide(1);
  }, 5500);
}

const cups = document.querySelector('#cups');
if (cups) {
  const savedCups = Number(sessionStorage.getItem('finjan.brewCups'));
  if (Number.isInteger(savedCups) && savedCups >= 1 && savedCups <= 4) cups.value = savedCups;
  function calculate() {
    const count = cups.valueAsNumber;
    document.querySelector('#grounds').textContent = count * 15;
    document.querySelector('#bloom').textContent = count * 45;
    document.querySelector('#water').textContent = count * 250;
    cups.style.setProperty('--fill', ((count - 1) / 3 * 100) + '%');
    document.querySelectorAll('.cup-scale span').forEach((mark, index) => {
      mark.classList.toggle('active', index + 1 === count);
    });
    sessionStorage.setItem('finjan.brewCups', String(count));
  }
  cups.addEventListener('input', calculate);
  calculate();
}
const message = document.querySelector('#message');
if (message) {
  message.addEventListener('submit', event => {
    event.preventDefault();
    document.querySelector('#draft-message').textContent =
      document.querySelector('#topic').value + '\n' + document.querySelector('#note').value;
  });
}

const configuration = document.querySelector('.customization');
if (configuration && document.querySelector('#configured-price')) {
  function estimate() {
    const checked = configuration.querySelectorAll('input[data-price]:checked');
    const unitCents = [...checked].reduce((sum, option) => sum + Math.round(Number(option.dataset.price) * 100), 0);
    const quantity = configuration.querySelector('[name=quantity]').valueAsNumber;
    const value = Number.isInteger(quantity) && quantity >= 1 && quantity <= 99 ? (unitCents * quantity / 100).toFixed(2) : '—';
    document.querySelector('#configured-price').textContent = value;
  }
  configuration.addEventListener('input', estimate);
  estimate();
}
