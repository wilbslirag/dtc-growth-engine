from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1280,'height':800}); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 html=Path(__file__).with_name('index.html').read_text(); page.set_content(html)
 checks=[]
 def check(name,expr):
  assert page.evaluate(expr),name
  checks.append(name)
 check('18 customers', 'S.customers.length===18')
 check('Sarah replenishment', "segment(S.customers[0])[0]==='Replenishment-ready'")
 check('Service recovery',"segment(S.customers[6])[0]==='Service recovery'")
 check('Suppressed customer',"segment(S.customers[7])[0]==='Suppressed'")
 check('Referral eligibility', 'eligible(S.customers[0])&&!eligible(S.customers[6])')
 page.evaluate("pick(1,'Retention');generate();send(S.drafts[0].id)")
 check('Unapproved blocked',"S.drafts[0].state==='Pending'")
 page.evaluate('qa(S.drafts[0].id,true);approve(S.drafts[0].id);edit(S.drafts[0].id,"Edited")')
 check('Edit invalidates approval',"S.drafts[0].state==='Pending'&&!S.drafts[0].qa")
 page.evaluate("qa(S.drafts[0].id,true);approve(S.drafts[0].id);consent(1,'email',false);send(S.drafts[0].id)")
 check('Consent invalidation',"S.drafts[0].state==='Pending'")
 page.evaluate("consent(1,'email',true);qa(S.drafts[0].id,true);approve(S.drafts[0].id);send(S.drafts[0].id);outcome(S.drafts[0].id,'Repeat purchase')")
 check('Approved simulation and outcome',"S.drafts[0].state==='Simulated'&&S.drafts[0].outcome==='Repeat purchase'")
 page.evaluate('generate();qa(S.drafts[1].id,true);approve(S.drafts[1].id);send(S.drafts[1].id)')
 check('Duplicate blocked',"S.drafts[1].state==='Approved'")
 check('Audit recorded','S.log.length>0')
 page.evaluate("show('experiments')");check('Profit simulator',"$('eResult').textContent.includes('-$10,500')")
 page.evaluate("show('referrals')");check('Referral economics',"$('rResult').textContent.includes('$1,240')")
 page.evaluate("show('roadmap')");check('Trust gate',"!$('ranking').textContent.includes('Subscription')")
 page.set_viewport_size({'width':390,'height':844})
 for tab in ['overview','customers','studio','referrals','experiments','roadmap','audit','guide']:
  page.evaluate(f"show('{tab}')");check('Mobile layout '+tab,'document.documentElement.scrollWidth<=window.innerWidth+1')
 assert not errors,errors
 print('\n'.join('PASS: '+x for x in checks));print(f'{len(checks)} checks passed; no page errors.');b.close()
