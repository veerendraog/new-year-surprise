import traceback,subprocess,os,json,sqlite3,struct,zlib,time,shutil,sys
from playwright.sync_api import sync_playwright
B='http://localhost:3120';D='/tmp/qa/data';R='/home/claude/ny2027';res=[];viol=[];vpre=[]
shutil.rmtree(D,ignore_errors=True);env={**os.environ,'DATA_DIR':D,'PORT':'3120'}
subprocess.run(['node','scripts/create-admin.js','veerendra','TestPass12345'],cwd=R,env=env,capture_output=True)
srv=subprocess.Popen(['node','server.js'],cwd=R,env=env,stdout=open('/tmp/qa/s.log','w'),stderr=subprocess.STDOUT);time.sleep(2)
def T(n,f):
  try:f();res.append((n,1,''))
  except Exception as e:res.append((n,0,(str(e)[:120]+' @ '+traceback.format_exc().splitlines()[-3].strip()[-90:])))
def png(p,w=40,h=40):
  raw=b''.join(b'\x00'+b'\xff\x80\xb0'*w for _ in range(h));c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
  open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
png('/tmp/qa/a.png');png('/tmp/qa/b.png',60,30);open('/tmp/qa/m.mp3','wb').write(b'ID3'+bytes(200));open('/tmp/qa/x.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg"><script>1</script></svg>');open('/tmp/qa/e.jpg','w').write('<html>x</html>')
CHK="""()=>{const W=innerWidth,H=innerHeight,o=[];const st=document.querySelector('.stage.on');if(!st)return['nostage'];if(document.documentElement.scrollWidth>W)o.push('hscroll');
const els=[...st.querySelectorAll('h1,p,button,.msg,.gal,.env,.y,#cd')].filter(e=>e.getBoundingClientRect().width);
const n=e=>e.id||e.className||e.tagName;for(const e of els){const r=e.getBoundingClientRect();if(r.left<-1||r.right>W+1||r.top<-1||r.bottom>H+1)o.push('offscreen:'+n(e));if(e.tagName==='BUTTON'&&(r.height<40||r.width<44))o.push('smalltap:'+n(e));const f=parseFloat(getComputedStyle(e).fontSize);if(['H1','P','BUTTON'].includes(e.tagName)&&f<14)o.push('font:'+f)}
for(let i=0;i<els.length;i++)for(let j=i+1;j<els.length;j++){if(els[i].contains(els[j])||els[j].contains(els[i]))continue;const a=els[i].getBoundingClientRect(),c=els[j].getBoundingClientRect();if(a.left<c.right&&c.left<a.right&&a.top<c.bottom&&c.top<a.bottom)o.push('overlap:'+n(els[i])+'/'+n(els[j]))}return o}"""
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(viewport={'width':1280,'height':900});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:viol.append(m.text[:100]) if 'Content Security Policy' in m.text else None)
  pg.goto(B+'/admin');pg.fill('#u','veerendra');pg.fill('#p','TestPass12345');pg.click('#login button');pg.wait_for_selector('#app:not([hidden])');pg.wait_for_timeout(1500)
  fr=lambda:next(f for f in pg.frames if 'preview=1' in f.url)
  def setv(s,v):pg.eval_on_selector(s,"(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}",str(v))
  S=lambda x:pg.evaluate('()=>'+x);st=lambda u:ctx.request.get(B+u).status
  BG="()=>{const g=getComputedStyle(document.getElementById('bg'));return [g.backgroundImage,g.opacity,g.filter,g.backgroundPosition,g.backgroundSize]}"
  old={}
  def up1():
    pg.set_input_files('input[data-a="bg"]','/tmp/qa/a.png');pg.wait_for_timeout(1200);old['u']=S('S.bg.url');assert old['u'].startswith('/uploads/');assert st(old['u'])==200;assert '/uploads/' in fr().evaluate(BG)[0]
  T('bg upload',up1)
  def up2():
    pg.set_input_files('input[data-a="bg"]','/tmp/qa/b.png');pg.wait_for_timeout(1200);n=S('S.bg.url');assert n!=old['u'];assert st(n)==200;assert st(old['u'])==404,'old file kept';old['u']=n
  T('bg replace',up2)
  def dl():
    pg.click('text=Delete background');pg.wait_for_timeout(1000);assert S('S.bg.url')=='';assert st(old['u'])==404;assert fr().evaluate(BG)[0]=='none'
  T('bg delete',dl)
  def pre():
    for i in range(4):
      pg.locator('#bgpre button').nth(i).click();pg.wait_for_timeout(200);pg.click('text=Preview draft');pg.wait_for_timeout(500);assert S('S.bg.url').startswith('data:image/svg+xml'),i;assert 'data:image/svg' in fr().evaluate(BG)[0],i
  T('4 bg presets',pre)
  pg.check('#inst');fr().evaluate('window.__m=1')
  def sl():
    setv('[data-k="bg.opacity"]',.4);setv('[data-k="bg.blur"]',7);setv('[data-k="bg.brightness"]',1.3);pg.select_option('[data-k="bg.position"]','bottom');setv('[data-k="bg.size"]','contain');pg.wait_for_timeout(900)
    v=fr().evaluate(BG);assert v[1]=='0.4' and 'blur(7px)' in v[2] and '1.3' in v[2],v;assert v[3].startswith('50% 100%'),v[3];assert v[4]=='contain',v[4];assert fr().evaluate('window.__m')==1,'iframe reloaded'
  T('sliders/position/size + instant (no reload)',sl)
  SIG="()=>{const s=getComputedStyle(document.getElementById('open'));return [document.body.className,s.backgroundImage,s.backgroundColor,s.borderTopWidth,s.boxShadow,s.color,s.backdropFilter].join('|')}"
  def vars_():
    sig=set()
    for v in ['romantic','heart','glass','gradient','gold','neon','minimal','outline']:
      pg.select_option('[data-k="btn.variant"]',v);pg.wait_for_timeout(500);s=fr().evaluate(SIG);assert 'bv-'+v in s,v;sig.add(s.split('|',1)[1])
    assert len(sig)==8,'variants not all distinct: %d'%len(sig)
    pg.select_option('[data-k="btn.variant"]','heart');pg.wait_for_timeout(500);assert fr().evaluate("getComputedStyle(document.getElementById('open'),'::before').content").strip('"').startswith('❤')
  T('8 button designs',vars_)
  def cols():
    pg.select_option('[data-k="btn.variant"]','romantic');setv('#bcol','#112233');setv('#btcol','#00ff00');pg.wait_for_timeout(600);s=fr().evaluate(SIG);assert 'rgb(17, 34, 51)' in s and 'rgb(0, 255, 0)' in s,s
  T('button+text colour',cols)
  def sz():
    setv('[data-k="btn.size"]',1.8);setv('[data-k="btn.radius"]',4);pg.wait_for_timeout(600);v=fr().evaluate("(()=>{const s=getComputedStyle(document.getElementById('open'));return [s.fontSize,s.borderRadius]})()");assert v==['28.8px','4px'],v
  T('size+radius',sz)
  def sh():
    pg.uncheck('[data-k="btn.shadow"]');pg.wait_for_timeout(600);assert fr().evaluate("getComputedStyle(document.getElementById('open')).boxShadow")=='none'
    pg.check('[data-k="btn.shadow"]');pg.wait_for_timeout(600);assert fr().evaluate("getComputedStyle(document.getElementById('open')).boxShadow")!='none'
  T('shadow on/off',sh)
  def hov():
    r={}
    for h in ['lift','pulse','glow','none']:
      pg.select_option('[data-k="btn.hover"]',h);pg.wait_for_timeout(500);pg.locator('#fr').scroll_into_view_if_needed();pg.wait_for_timeout(200);bx=fr().locator('#open').bounding_box();pg.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2);pg.wait_for_timeout(500)
      r[h]=fr().evaluate("(()=>{const s=getComputedStyle(document.getElementById('open'));return [s.transform,s.animationName,s.boxShadow]})()");fr().evaluate("document.activeElement.blur()");pg.mouse.move(5,5)
    print('HOVDBG',fr().evaluate("[document.body.className,document.getElementById('open').matches(':hover'),document.getElementById('open').disabled]"),bx);assert r['lift'][0]!='none',r['lift'];assert r['pulse'][1]=='pulse',r['pulse'];assert r['glow'][2]!=r['none'][2],r['glow'];assert r['none'][0]=='none' and r['none'][1]=='none',r['none']
  T('4 hover animations',hov)
  pg.uncheck('#inst');pg.wait_for_timeout(300)
  def drf():
    setv('[data-k="bg.opacity"]',.9);pg.wait_for_timeout(700);assert fr().evaluate(BG)[1]=='0.4','draft pushed without instant';pg.click('text=Preview draft');pg.wait_for_timeout(500);assert fr().evaluate(BG)[1]=='0.9'
  T('preview draft (instant off)',drf)
  T('unsaved indicator on',lambda:(pg.wait_for_timeout(500),None) and 0 or ('Unsaved' in pg.inner_text('#dirty') or (_ for _ in ()).throw(AssertionError(pg.inner_text('#dirty')))))
  def sv():
    pg.click('text=💾 Save');pg.wait_for_timeout(900);assert 'All saved' in pg.inner_text('#dirty');pg.reload();pg.wait_for_timeout(1500)
    assert S('S.bg.opacity')==0.9 and S('S.btn.hover')=='none' and S('S.btn.color')=='#112233' and S('S.bg.size')=='contain';assert pg.input_value('[data-k="btn.variant"]')=='romantic'
  T('save + persistence after reload',sv)
  def savedv():
    setv('[data-k="bg.opacity"]',.2);pg.click('text=Preview draft');pg.wait_for_timeout(400);assert fr().evaluate(BG)[1]=='0.2';pg.click('text=Saved version');pg.wait_for_timeout(1500);assert fr().evaluate(BG)[1]=='0.9','saved version not shown'
  T('saved version reload',savedv)
  rec=[]
  def bu():
    p2=ctx.new_page();p2.goto(B+'/admin');p2.wait_for_timeout(1500);F="(()=>{const e=new Event('beforeunload',{cancelable:true});dispatchEvent(e);return e.defaultPrevented})()"
    assert p2.evaluate(F) is False,'prompts when clean';p2.eval_on_selector('[data-k="title"]',"e=>{e.value='zzz';e.dispatchEvent(new Event('input'))}");assert p2.evaluate(F) is True,'no prompt when dirty'
  T('beforeunload handler logic (native prompt not observable headless)',bu)
  pg.reload();pg.wait_for_timeout(1500)
  # photos (kept for mobile tests)
  def ph():
    pg.set_input_files('input[data-a="image"]','/tmp/qa/a.png');pg.wait_for_timeout(1200);assert S('S.images.length')==1;setv('#ph input[placeholder="Caption"]','Us ❤');setv('#ph input[type=number]',90);pg.click('text=💾 Save');pg.wait_for_timeout(700)
  T('photo upload/caption/size',ph)
  def mus():
    pg.set_input_files('input[data-a="audio"]','/tmp/qa/m.mp3');pg.wait_for_timeout(1200);assert S('S.music.url').endswith('.mp3') and S('S.music.enabled')
  T('music upload',mus)
  def qr():
    setv('[data-k="publicUrl"]','https://example.com/naveena');pg.wait_for_timeout(800);assert pg.evaluate("document.querySelector('#qrb img').naturalWidth")>0;h=pg.eval_on_selector_all('#qrb a','els=>els.map(a=>a.href)');assert any('svg' in x for x in h) and any('whatsapp' in x or 'wa.me' in x for x in h);assert ctx.request.get(h[1]).headers['content-type'].startswith('image/svg')
    setv('[data-k="publicUrl"]','');pg.wait_for_timeout(500);assert 'no placeholder' in pg.inner_text('#qrb');setv('[data-k="publicUrl"]','https://example.com/naveena');pg.click('text=💾 Save');pg.wait_for_timeout(700)
  T('QR png/svg/whatsapp + no fake QR',qr)
  def xss():
    setv('#ph input[placeholder="Caption"]','"><img src=x onerror=window.__x=1>');pg.click('text=💾 Save');pg.wait_for_timeout(700);pg.reload();pg.wait_for_timeout(1500);assert pg.evaluate('window.__x')is None,'attribute XSS in admin'
  T('admin stored-XSS (caption)',xss)
  setv('#ph input[placeholder="Caption"]','Us ❤');pg.click('text=💾 Save');pg.wait_for_timeout(600)
  # admin mobile
  for w in (320,375):
    def am(w=w):
      p3=ctx.new_page();p3.set_viewport_size({'width':w,'height':800});p3.goto(B+'/admin');p3.wait_for_timeout(1500);assert p3.evaluate('document.documentElement.scrollWidth<=innerWidth'),'admin hscroll'
    T('admin layout %d'%w,am)
  # ---------- public
  anon=b.new_context(viewport={'width':375,'height':700});anon.route('https://wa.me/**',lambda r:r.fulfill(body='ok'));
  def flow(w,full=True):
    pb=anon.new_page();pb.set_viewport_size({'width':w,'height':{320:568,375:700,393:800,430:900,768:1024,1280:800}[w]});perr=[];pb.on('pageerror',lambda e:perr.append(str(e)));pb.on('console',lambda m:viol.append(m.text[:100]) if 'Content Security Policy' in m.text else None);pb.goto(B+'/');pb.wait_for_timeout(1000);out={}
    out['s1']=pb.evaluate(CHK);assert 'Hey Naveena' in pb.inner_text('#t1');assert pb.evaluate("document.querySelector('.env')!==null");pb.click('#open');pb.wait_for_timeout(1000);assert pb.evaluate("document.getElementById('env').classList.contains('open')"),'envelope not open'
    pb.wait_for_timeout(2500);out['s3']=pb.evaluate(CHK);assert 'HAPPY NEW YEAR 2027, Naveena' in pb.inner_text('#t3');assert pb.evaluate("document.querySelectorAll('.fl').length")>0,'no hearts'
    assert pb.evaluate("(()=>{const c=document.getElementById('cv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=3;i<d.length;i+=4)if(d[i]>0)return true;return false})()"),'canvas empty (no fireworks)'
    pb.wait_for_timeout(4200);t=pb.inner_text('#msgs');assert 'Dear Naveena' in t and 'veerendra' in t and '{' not in t;out['s4']=pb.evaluate(CHK)
    assert pb.evaluate("document.querySelectorAll('#gal img').length")==1;assert pb.evaluate("[...document.querySelectorAll('#gal img')].every(i=>i.naturalWidth>0)"),'img broken'
    assert pb.evaluate("document.getElementById('snd').style.display")=='block'
    pb.click('#next');pb.wait_for_timeout(1500);out['s5']=pb.evaluate(CHK);assert 'you make this year' in pb.inner_text('#t5')
    pb.click('#replay');pb.wait_for_timeout(1200);assert pb.evaluate("document.getElementById('s1').classList.contains('on')");assert not perr,perr
    return out,pb
  pubpage={}
  def pub():
    o,pb=flow(1280);pubpage['pb']=pb
  T('public full flow (desktop)',pub)
  def share():
    pb=pubpage['pb'];pb.click('#open');pb.wait_for_timeout(7500);pb.click('#next');pb.wait_for_timeout(1200)
    with pb.expect_popup() as pu:pb.click('#share')
    assert pu.value.url.startswith('https://wa.me/') or 'wa.me' in pu.value.url,pu.value.url
    pb.add_init_script("window.__sh=[];navigator.share=d=>{window.__sh.push(d);return Promise.resolve()}");pb.reload();pb.wait_for_timeout(800);pb.click('#open');pb.wait_for_timeout(7500);pb.click('#next');pb.wait_for_timeout(800);pb.click('#share');pb.wait_for_timeout(400);assert 'example.com/naveena' in json.dumps(pb.evaluate('window.__sh')),'native share'
  T('share (WhatsApp fallback + native)',share)
  def snd():
    pb=anon.new_page();pb.goto(B+'/');pb.wait_for_timeout(800);pb.evaluate("document.getElementById('snd').click()");pb.wait_for_timeout(300);assert pb.evaluate("document.getElementById('snd').style.display")=='block'
  T('music button present/clickable',snd)
  for w in (320,375,393,430,768,1280):
    def mob(w=w):
      o,_=flow(w);bad={k:v for k,v in o.items() if v};assert not bad,bad
    T('mobile layout %d (all 4 stages)'%w,mob)
  # ---------- regression
  def reg():
    setv('[data-k="recipient"]','Priya');setv('[data-k="sender"]','Raj');pg.click('text=+ Add section');assert S('S.messages.length')==2;pg.click('text=↑ >> nth=1') if False else pg.locator('.m button:has-text("↑")').nth(1).click();assert S('S.messages[0].text')=='New section ❤️';pg.locator('.m button:has-text("Delete")').first.click();assert S('S.messages.length')==1
    pg.select_option('#pre','black');assert S('S.theme.bg1')=='#0b0b0b';pg.select_option('#pre','romantic')
    for k in ['hearts','petals','particles']:pg.locator('#an label',has_text=k).locator('input').uncheck()
    pg.click('text=💾 Save');pg.wait_for_timeout(700);pb=anon.new_page();pb.goto(B+'/');pb.wait_for_timeout(600);assert 'Hey Priya' in pb.inner_text('#t1');pb.click('#open');pb.wait_for_timeout(3500);assert pb.evaluate("document.querySelectorAll('.fl').length")==0,'floaters not disabled'
    for k in ['hearts','petals','particles']:pg.locator('#an label',has_text=k).locator('input').check()
  T('regression: names/messages/themes/animation toggles',reg)
  def exim():
    with pg.expect_download() as d:pg.click('text=Export JSON')
    j=json.load(open(d.value.path()));assert j['recipient']=='Priya';j['recipient']='ImportedX';json.dump(j,open('/tmp/qa/i.json','w'));pg.set_input_files('#imp','/tmp/qa/i.json');pg.wait_for_timeout(1800);assert S('S.recipient')=='ImportedX'
  T('regression: export/import JSON',exim)
  def dis():
    pg.uncheck('[data-k="enabled"]');pg.click('text=💾 Save');pg.wait_for_timeout(600);assert anon.request.get(B+'/api/public').json()['enabled']is False;pg.check('[data-k="enabled"]');pg.click('text=💾 Save');pg.wait_for_timeout(600);assert anon.request.get(B+'/api/public').json()['enabled']is True
  T('regression: disable website',dis)
  def rst():
    pg.once('dialog',lambda d:d.accept());pg.click('text=Restore defaults');pg.wait_for_timeout(1500);assert S('S.recipient')=='Naveena' and S('S.bg.opacity')==1 and S('S.btn.variant')=='romantic'
  T('regression: reset defaults',rst)
  T('no JS errors in admin',lambda:(not errs) or (_ for _ in ()).throw(AssertionError(errs[:2])))
  # ---------- security
  A=p.request.new_context(base_url=B)
  def unauth():
    for m,u in [('get','/api/admin/settings'),('put','/api/admin/settings'),('post','/api/admin/reset'),('post','/api/admin/upload?kind=image'),('delete','/api/admin/upload/x.png'),('get','/api/admin/qr?url=https://a.com')]:
      s=getattr(A,m)(u).status;assert s in(401,403),(m,u,s)
  T('unauthorized admin API blocked',unauth)
  def leak():
    t=A.get('/api/public').text();assert 'hash' not in t and 'password' not in t.lower() and 'secret' not in t.lower()
    for u in ['/app.db','/data/app.db','/db.js','/server.js','/package.json','/.env','/scripts/create-admin.js','/../server.js','/%2e%2e/server.js','/uploads/','/uploads/../app.db']:assert A.get(u).status in(404,403,400),(u,A.get(u).status)
  T('no private files/info exposed',leak)
  def dbs():
    h=sqlite3.connect(D+'/app.db').execute('select hash from admins').fetchone()[0];assert h.startswith('$2') and 'TestPass' not in h
    assert A.post('/api/login',data={'username':"' OR 1=1--",'password':'x'}).status==401
  T('password hashed (bcrypt) + SQLi login',dbs)
  def ses():
    r=A.post('/api/login',data={'username':'veerendra','password':'TestPass12345'});assert r.ok;sc=r.headers['set-cookie'].lower();assert 'httponly' in sc and 'samesite=strict' in sc,sc
    c=A.get('/api/me').json()['csrf'];assert A.put('/api/admin/settings',data={'recipient':'x','messages':[]}).status==403,'csrf missing';assert A.post('/api/logout').ok;assert A.get('/api/me').status==401;assert A.get('/api/admin/settings').status==401
  T('session cookie flags/CSRF/logout',ses)
  def upv():
    A.post('/api/login',data={'username':'veerendra','password':'TestPass12345'});c=A.get('/api/me').json()['csrf'];H={'x-csrf':c}
    for fn,mt,k in [('x.svg','image/png','image'),('x.svg','image/svg+xml','image'),('e.jpg','image/jpeg','image'),('m.mp3','image/png','image'),('a.png','audio/mpeg','audio')]:
      r=A.post('/api/admin/upload?kind='+k,headers=H,multipart={'file':{'name':fn,'mimeType':mt,'buffer':open('/tmp/qa/'+fn,'rb').read()}});assert r.status==400,(fn,mt,r.status)
    r=A.post('/api/admin/upload?kind=image',headers=H,multipart={'file':{'name':'big.png','mimeType':'image/png','buffer':b'\x89PNG'+bytes(16*1024*1024)}});assert r.status in(400,413) and 'application/json' in r.headers.get('content-type',''),('oversize',r.status,r.headers.get('content-type'))
    r=A.put('/api/admin/settings',headers={**H,'content-type':'application/json'},data='{bad');assert r.status==400 and 'application/json' in r.headers.get('content-type','') and 'at ' not in r.text(),('badjson',r.status,r.text()[:80])
    assert A.delete('/api/admin/upload/..%2f..%2fapp.db',headers=H).status in(200,404);assert os.path.exists(D+'/app.db')
  T('upload validation/oversize/bad JSON/traversal',upv)
  def hdr():
    h=A.get('/').headers;assert 'x-powered-by' not in h,'X-Powered-By exposed'
  T('x-powered-by hidden',hdr)
  def rl():
    codes=[A.post('/api/login',headers={'x-forwarded-for':'9.9.9.%d'%i},data={'username':'veerendra','password':'bad%d'%i}).status for i in range(10)];assert 429 in codes,codes
  T('login rate limit holds even with spoofed X-Forwarded-For (trust proxy off)',rl)
  def csp():
    a=A.get('/');c=a.headers.get('content-security-policy','');d=A.get('/admin');c2=d.headers.get('content-security-policy','')
    for x in (c,c2):assert "script-src 'nonce-" in x and 'unsafe-inline' not in x and 'unsafe-eval' not in x and "object-src 'none'" in x and "default-src 'none'" in x,x
    assert c!=A.get('/').headers['content-security-policy'],'nonce not per-request';assert '<script nonce=' in a.text() and '<script>' not in a.text() and '<script nonce=' in d.text()
    assert A.get('/index.html').headers.get('content-security-policy') and A.get('/admin.html').headers.get('content-security-policy'),'raw html bypass'
  T('CSP present, nonce per request, no unsafe-inline/eval, no bypass paths',csp)
  def inj():
    vpre.extend(viol);viol.clear()
    pg.evaluate("document.body.insertAdjacentHTML('beforeend','<img src=x onerror=window.__z=1>');const s=document.createElement('script');s.textContent='window.__y=1';document.body.append(s)");pg.wait_for_timeout(400);assert pg.evaluate('window.__z')is None and pg.evaluate('window.__y')is None,'inline script/handler executed'
  T('CSP blocks injected inline handler + script',inj)
  T('no CSP violations on admin+public pages',lambda:(not vpre) or (_ for _ in ()).throw(AssertionError(vpre[:3])))
  def tp():
    r=subprocess.run(['node','server.js'],cwd=R,env={**env,'PORT':'3121','TRUST_PROXY':'true'},capture_output=True,timeout=8);assert r.returncode!=0 and b'TRUST_PROXY' in r.stderr
  T('TRUST_PROXY=true refused at startup',tp)
  b.close()
srv.terminate()
f=[r for r in res if not r[1]];print('PASS %d / %d'%(len(res)-len(f),len(res)));print('PASSED:',', '.join(r[0] for r in res if r[1]))
for r in f:print('FAIL:',r[0],'=>',r[2])
