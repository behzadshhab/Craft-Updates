import os,json,urllib.request,urllib.error,hashlib
tok=os.environ.get('GITHUB_TOKEN')
def req(url,method='GET',data=None,ctype='application/json',accept='application/vnd.github+json'):
    r=urllib.request.Request(url,data=data,method=method,headers={'Authorization':'Bearer '+tok,'Accept':accept,'Content-Type':ctype,'X-GitHub-Api-Version':'2022-11-28'})
    try:
        with urllib.request.urlopen(r) as resp: return resp.status,resp.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
s,b=req('https://api.github.com/repos/behzadshhab/Craft-Launcher-Private/releases/tags/craft-latest')
rel=json.loads(b); asset=[a for a in rel['assets'] if a['name']=='craft.apk'][0]
s,apk=req(asset['url'],accept='application/octet-stream')
sha=hashlib.sha256(apk).hexdigest(); print('APK',len(apk),sha)
notes='TEST build - please verify main map, not confirmed fixed. Precise white/black player arrow at exact position, visible waypoint ring, gang-zone color/alpha fixed so zones no longer cover the map, vanilla blips/legend kept. Same signing key; install over 2.2.4. Size %d bytes. sha256 %s'%(len(apk),sha)
def upload(relobj):
    for a in relobj.get('assets',[]):
        if a['name']=='craft.apk': print('delete old',req(a['url'],'DELETE')[0])
    url=relobj['upload_url'].split('{')[0]+'?name=craft.apk'
    s,b=req(url,'POST',apk,'application/vnd.android.package-archive')
    print('upload',s,json.loads(b).get('browser_download_url'))
s,b=req('https://api.github.com/repos/behzadshhab/Craft-Updates/releases/tags/v2.2.5')
if s==200: r225=json.loads(b)
else:
    s,b=req('https://api.github.com/repos/behzadshhab/Craft-Updates/releases','POST',json.dumps({'tag_name':'v2.2.5','name':'Craft 2.2.5 TEST','body':notes,'prerelease':True}).encode())
    print('create v2.2.5',s); r225=json.loads(b)
upload(r225)
s,b=req('https://api.github.com/repos/behzadshhab/Craft-Updates/releases/tags/craft-latest')
latest=json.loads(b); upload(latest)
print('patch latest',req(latest['url'],'PATCH',json.dumps({'name':'Craft 2.2.5 TEST','body':notes,'prerelease':True}).encode())[0])
upd={'versionCode':20035,'versionName':'2.2.5','apkUrl':'https://github.com/behzadshhab/Craft-Updates/releases/download/craft-latest/craft.apk','sha256':sha,'sizeBytes':len(apk),'notes':'TEST: main map player arrow, waypoint ring, gang-zone fix. Please verify.'}
open('update.json','w').write(json.dumps(upd,indent=2)+'\n')
open('craft.apk','wb').write(apk)
print('DONE225')
