import requests,bs4,concurrent.futures,json,pathlib,urllib.parse
base='https://rcai2027.nitc.ac.in/'
pages=['index.php','about.php','contact.php','team.php','scommitte.php','panel.php','cproject.php','cpaper.php','author.php','soon.php','dates.php','techpgm.php','venue.php','creg.php','organizers.php','sponsors.php','policies.php','hackathon.php','hackathon/registrations/hackathon-signup.php','hackathon/registrations/hackathon-login.php']
p=pathlib.Path('/home/user/rcai-research'); (p/'sources').mkdir(exist_ok=True)
def get(x):
 try:
  r=requests.get(base+x,timeout=45);s=bs4.BeautifulSoup(r.text,'html.parser');links=sorted(set(urllib.parse.urljoin(base+x,a['href']) for a in s.select('a[href]')))
  (p/'sources'/(x.replace('/','_')+'.html')).write_text(r.text)
  for a in s.select('nav,header,footer,script,style'):a.decompose()
  text=s.get_text('\n',strip=True);(p/'sources'/(x.replace('/','_')+'.txt')).write_text(text)
  return {'url':base+x,'status':r.status_code,'links':links,'text':text}
 except Exception as e:return {'url':base+x,'error':str(e)}
a=list(concurrent.futures.ThreadPoolExecutor(max_workers=8).map(get,pages));(p/'site-pages.json').write_text(json.dumps(a,indent=2));
for x in a:print('\n===',x['url'],'===\n',x.get('text','ERROR'))
print('\n=== ALL LINKS ===\n'+'\n'.join(sorted(set(y for x in a for y in x.get('links',[])))))
