import os, subprocess, time, urllib.request, urllib.error, urllib.parse
from playwright.sync_api import sync_playwright, expect
port=18765; base=f'http://127.0.0.1:{port}'
server=subprocess.Popen(['node','server.cjs'],env={**os.environ,'PORT':str(port)},stdout=subprocess.DEVNULL)
try:
 for _ in range(50):
  try: urllib.request.urlopen(base,timeout=1);break
  except Exception: time.sleep(.1)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
  errors=[]
  def new(mobile=False):
   ctx=browser.new_context(viewport={'width':390,'height':844} if mobile else {'width':1280,'height':900},accept_downloads=True)
   page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
   def bridge(body):
    req=urllib.request.Request(base+'/api',data=body.encode(),method='POST',headers={'Content-Type':'application/json'})
    try: response=urllib.request.urlopen(req,timeout=10)
    except urllib.error.HTTPError as e: response=e
    return {'status':response.status,'body':response.read().decode()}
   page.expose_function('testBackend',bridge)
   html=open('public/index.html').read().replace('<link rel="stylesheet" href="/style.css">','<style>'+open('public/style.css').read()+'</style>').replace('<script src="/app.js" defer></script>','')
   page.set_content(html)
   page.evaluate("""()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});window.fetch=async (url,opts)=>{let r=await window.testBackend(opts.body);return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})}}""")
   page.add_script_tag(content=open('public/app.js').read().replace('setInterval(poll,2200)','setInterval(poll,350)'))
   return ctx,page
  for game,n in [('shortage',3),('power',5),('matching',5)]:
   contexts=[]; c,h=new();contexts.append(c);h.locator('#prof').click();h.locator('#game').select_option(game);h.locator('button[type=submit]').click();expect(h.locator('.code')).to_be_visible(timeout=10000);code=h.locator('.code').inner_text();students=[]
   for i in range(n):
    c,s=new(i==0);contexts.append(c);s.locator('#student').click();s.locator('#game').select_option(game);s.locator('#code').fill(code);s.locator('#name').fill(f'Test student {i}');s.locator('#roll').fill(f'R{i}');s.get_by_role('button',name='Join game').click();expect(s.get_by_role('heading',name='How to play')).to_be_visible(timeout=10000);s.locator('#briefContinue').click();expect(s.get_by_text(f"You're in, Test student {i}.")).to_be_visible(timeout=10000);students.append(s)
   expect(h.locator('#screen').get_by_text(f'Test student {n-1}',exact=True)).to_be_visible(timeout=10000)
   expect(students[0].get_by_text(f'{n} students joined.',exact=False)).to_be_visible(timeout=10000)
   for r in range(1,4 if game!='shortage' else 3):
    h.locator('#start').click()
    for s in students:
     if r==1: expect(s.locator('#briefContinue')).to_be_visible(timeout=10000);s.locator('#briefContinue').click()
     expect(s.locator('#play')).to_be_visible(timeout=10000)
    if game=='shortage':
     for s in students[:(n if r==1 else n-1)]: s.locator('#inflate').click();expect(s.get_by_text('Decision locked.')).to_be_visible(timeout=10000)
     if r==1:
      students[0].get_by_role('button',name='Home').click();students[0].get_by_role('button',name='Resume saved session').click();expect(students[0].get_by_text('Decision locked.')).to_be_visible(timeout=10000)
    elif game=='power':
     a=next(s for s in students if s.locator('.role').inner_text()=='A')
     for j in range(1,5): a.locator('#inc'+str(j)).check()
     a.locator('#share0').fill('40');a.locator('#share1').fill('30');a.locator('#share2').fill('10');a.locator('#share3').fill('10');a.locator('#share4').fill('10');a.get_by_role('button',name='Send proposal').click()
     for s in students: expect(s.locator('.accept')).to_be_visible(timeout=10000);s.locator('.accept').click();expect(s.get_by_text('Decision locked.')).to_be_visible(timeout=10000)
    else:
     for s in students: s.locator('.match').last.click();expect(s.get_by_text('Decision locked.')).to_be_visible(timeout=10000)
    expected=n-1 if game=='shortage' and r==2 else n
    expect(h.locator('.metric').filter(has_text=f'{expected}/{n}')).to_be_visible(timeout=10000)
    h.locator('#reveal').click();expect(h.get_by_text(f'Round {r} · Automatic analysis')).to_be_visible(timeout=10000)
    for s in students: expect(s.get_by_role('heading',name='Round results')).to_be_visible(timeout=10000)
    if game=='shortage' and r==2: expect(h.get_by_text('1 missing decisions were filled',exact=False)).to_be_visible()
    if game=='matching': expect(h.get_by_text('Stable allocation exists?')).to_be_visible()
   with h.expect_download() as dl: h.locator('#csv').click()
   path=dl.value.path();assert 'Test student' in open(path).read()
   h.pdf(path=f'/tmp/ruleshift-{game}.pdf',print_background=True)
   assert os.path.getsize(f'/tmp/ruleshift-{game}.pdf')>1000
   assert students[0].evaluate('document.documentElement.scrollWidth <= innerWidth+1'), students[0].evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll("*")].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>[e.tagName,e.className,e.getBoundingClientRect().right])})')
   for c in contexts:c.close()
   print('PASS browser',game,n,'students; rounds, live roster, results, CSV, PDF, mobile',flush=True)
  # Saved sessions from a restarted local server should not trap the user.
  c,h=new();h.evaluate("localStorage.setItem('ruleshift-session',JSON.stringify({code:'FFFFFF',token:'invalid',host:false}))");h.locator('#prof').click();h.locator('#back').click();h.get_by_role('button',name='Resume saved session').click();expect(h.locator('#connection')).to_have_text('Session unavailable',timeout=10000);h.locator('#forgetSession').click();expect(h.locator('#prof')).to_be_visible();assert h.get_by_role('button',name='Resume saved session').count()==0;c.close()
  print('PASS browser stale session recovery',flush=True)
  assert not errors,errors
  browser.close()
finally: server.terminate();server.wait(timeout=5)
