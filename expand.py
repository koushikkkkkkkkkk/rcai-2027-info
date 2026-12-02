import requests,bs4,pathlib,json,concurrent.futures,urllib.parse
p=pathlib.Path('/home/user/rcai-research/sources'); a=json.loads(pathlib.Path('/home/user/rcai-research/site-pages.json').read_text())
urls=set(y for x in a for y in x.get('links',[]) if y.startswith('https://www.linkedin.com/in/'))
urls.update('https://coeai.nitc.ac.in/'+x+'.php' for x in ['about','ailab','consortium','contact','crc','faculty','intern','manage','news','people','phdstudent','pop','program','research','upevents'])
urls.update('https://coeir.org/'+x+'/' for x in ['about','activities','contact','faq','rc2027','rc2024','research-colloquium-2024','research-projects-2024','donate'])
urls.update(['https://www.aerounwired.org/','https://kattangalsec.in/','https://teamunwired.in/about','https://rignitc.com/','https://regulationflow.com/','https://dpdpflow.com/','https://www.worldnitcaa.com/'])
def f(u):
 try:
  r=requests.get(u,timeout=25);s=bs4.BeautifulSoup(r.text,'html.parser');ls=sorted(set(urllib.parse.urljoin(u,a['href']) for a in s.select('a[href]')))
  for t in s.select('script,style,nav,header,footer'):t.decompose()
  tx=s.get_text('\n',strip=True);n=urllib.parse.urlparse(u);fn=n.netloc+'_'+n.path.strip('/').replace('/','_')+'.txt';(p/fn).write_text(tx)
  return {'url':u,'status':r.status_code,'file':fn,'text':tx,'links':ls}
 except Exception as e:return {'url':u,'error':str(e)}
b=list(concurrent.futures.ThreadPoolExecutor(max_workers=12).map(f,sorted(urls)));pathlib.Path('/home/user/rcai-research/extended-pages.json').write_text(json.dumps(b,indent=2))
for x in b:print(x['url'],x.get('status',x.get('error')),len(x.get('text','')))
