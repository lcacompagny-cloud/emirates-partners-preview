(()=>{
 const root=document.querySelector('.ep-continuous');if(!root)return;
 const rail=root.querySelector('.ep-track'),originals=[...rail.querySelectorAll('.ep-tile')],n=originals.length,prev=root.querySelector('.ep-prev'),next=root.querySelector('.ep-next'),dots=root.querySelector('.ep-dots'),pause=root.querySelector('.ep-pause'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const clone=c=>{const el=c.cloneNode(true);el.setAttribute('aria-hidden','true');return el};
 rail.prepend(...originals.map(clone));rail.append(...originals.map(clone));const cards=[...rail.children];
 let active=n+3,period=0,start=0,pos=0,raf=0,last=0,visible=false,paused=false,hover=false,focus=false,drag=false,hold=0,auto=false,initialized=false;
 const buttons=originals.map((c,i)=>{const b=document.createElement('button');b.type='button';b.className='ep-dot';b.setAttribute('aria-label','Afficher '+c.querySelector('h3').textContent);b.addEventListener('click',()=>go(i));dots.append(b);return b});
 const center=c=>c.offsetLeft+c.offsetWidth/2-rail.clientWidth/2;
 function paint(){const x=rail.scrollLeft;let i=0;for(let j=1;j<cards.length;j++)if(Math.abs(center(cards[j])-x)<Math.abs(center(cards[i])-x))i=j;if(i!==active||!initialized){active=i;cards.forEach((c,j)=>c.classList.toggle('is-active',j===i));buttons.forEach((b,j)=>b.setAttribute('aria-current',String(j===i%n)));initialized=true}}
 function wrap(x){return period>0?start+((x-start)%period+period)%period:x}
 function put(x){auto=true;rail.scrollLeft=x;auto=false;paint()}
 function size(){const logical=active%n;rail.style.setProperty('--ep-card',Math.round(innerWidth<=720?rail.clientWidth*.87:Math.max(205,Math.min(330,rail.clientWidth*.29)))+'px');period=cards[2*n].offsetLeft-cards[n].offsetLeft;start=center(cards[n]);pos=center(cards[n+logical]);put(pos)}
 function blocked(){return !visible||paused||hover||focus||drag||reduced.matches||document.hidden||performance.now()<hold}
 function frame(t){raf=0;if(!visible||document.hidden||paused||hover||focus||drag||reduced.matches){last=0;return}if(!blocked()){const dt=last?Math.min(50,t-last):0;pos=wrap(pos+dt*.028);put(pos)}last=t;raf=requestAnimationFrame(frame)}
 function wake(){if(raf)cancelAnimationFrame(raf);raf=0;last=0;if(visible&&!document.hidden&&!paused&&!hover&&!focus&&!drag&&!reduced.matches)raf=requestAnimationFrame(frame)}
 function manual(){hold=performance.now()+2400;pos=rail.scrollLeft;last=0;wake()}
 function go(i){manual();const logical=(i%n+n)%n;const targets=cards.filter((c,j)=>j%n===logical).map(center);const target=targets.reduce((a,b)=>Math.abs(a-rail.scrollLeft)<Math.abs(b-rail.scrollLeft)?a:b);rail.scrollTo({left:target,behavior:reduced.matches?'auto':'smooth'});}
 prev.addEventListener('click',()=>go(active%n-1));next.addEventListener('click',()=>go(active%n+1));
 rail.addEventListener('scroll',()=>{paint();if(auto)return;if(blocked()){pos=rail.scrollLeft;if(drag||performance.now()<hold)hold=performance.now()+2400}},{passive:true});
 rail.addEventListener('pointerdown',()=>{drag=true;manual()},{passive:true});window.addEventListener('pointerup',()=>{if(drag){drag=false;manual()}},{passive:true});window.addEventListener('pointercancel',()=>{if(drag){drag=false;manual()}},{passive:true});rail.addEventListener('wheel',manual,{passive:true});
 rail.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(active%n+(e.key==='ArrowRight'?1:-1))}});
 root.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;wake()}});root.addEventListener('pointerleave',()=>{hover=false;pos=rail.scrollLeft;wake()});
 root.addEventListener('focusin',e=>{if(e.target.matches(':focus-visible')){focus=true;wake()}});root.addEventListener('focusout',()=>{setTimeout(()=>{focus=!!root.querySelector(':focus-visible');wake()},0)});
 pause.addEventListener('click',()=>{paused=!paused;pause.setAttribute('aria-pressed',String(paused));pause.textContent=paused?'Reprendre':'Pause';pos=rail.scrollLeft;wake()});
 document.addEventListener('visibilitychange',wake);reduced.addEventListener?.('change',wake);
 if('IntersectionObserver'in window)new IntersectionObserver(es=>{visible=es[0].isIntersecting;wake()},{threshold:.1}).observe(rail);else{visible=true;wake()}
 size();if('ResizeObserver'in window)new ResizeObserver(size).observe(rail);else window.addEventListener('resize',size);
})();
