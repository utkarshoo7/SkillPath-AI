"""Start a real Uvicorn server with an isolated database and exercise HTTP API."""
import os,sys,subprocess,tempfile,time,json,urllib.request,urllib.error
from pathlib import Path
root=Path(__file__).resolve().parents[1]
url='http://127.0.0.1:8766'
with tempfile.TemporaryDirectory() as tmp:
    env={**os.environ,'AI_MODE':'demo','SERVE_OFFLINE_UI':'1','DATABASE_URL':f'sqlite:///{tmp}/http.db'}
    server=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8766'],cwd=root/'backend',env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        def request(path,body=None,token=None,method=None):
            headers={'Content-Type':'application/json'}
            if token:headers['Authorization']='Bearer '+token
            req=urllib.request.Request(url+path,data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method)
            with urllib.request.urlopen(req,timeout=15) as r:
                raw=r.read();return r.status,json.loads(raw) if 'application/json' in r.headers.get('content-type','') else raw.decode()
        for _ in range(100):
            try:assert request('/api/health')[1]['mode']=='demo';break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('Server unavailable')
        print('PASS — live Uvicorn HTTP health endpoint')
        assert 'SkillPath AI' in request('/')[1];assert 'makeApp' in request('/src/ui.js')[1];assert 'React v16' in request('/vendor/react.production.min.js')[1];print('PASS — HTML, application source and offline React bundle served')
        status,a=request('/api/auth/register',{'email':'smoke@example.com','password':'demo-password-123'});assert status==201;token=a['token'];print('PASS — account registered')
        payload={'target':'Machine Learning','current_skills':'Python, basic Statistics','experience':'beginner','availability':'2 hours on weekdays and 5 hours on Sunday','preference':'reading'}
        status,r=request('/api/roadmaps',payload,token);assert status==201;assert r['profile']['weekly_hours']==15;assert r['estimated_hours']==42;assert r['estimated_weeks']==3;assert r['total']==6
        print('PASS — personalized roadmap, 42 hours / 3 weeks, six gap topics')
        _,second=request('/api/roadmaps',{**payload,'current_skills':''},token);assert second['cache_hit'];assert second['total']==7;print('PASS — generic graph reused without sharing learner progress')
        id=r['id'];base=f'/api/roadmaps/{id}'
        try:request(base+'/topics/regression',{'status':'completed'},token,'PATCH');raise AssertionError('Locked completion should fail')
        except urllib.error.HTTPError as e:assert e.code==409
        print('PASS — locked prerequisite enforced by backend')
        for topic in ('statistics','algebra'):
            _,r=request(base+'/topics/'+topic,{'status':'completed'},token,'PATCH')
        assert not next(t for t in r['topics'] if t['id']=='regression')['locked'];print('PASS — dependent topics unlocked')
        _,r=request(base+'/topics/regression',{'minutes':30,'note':'Practice session'},token,'PATCH');assert r['minutes']==30;assert r['weekly_minutes']==30
        _,history=request(base+'/activity',token=token);assert any(a['note']=='Practice session' for a in history);print('PASS — learning activity and weekly time saved')
        for t in r['topics']:
            if t['gap']!='known' and t['status']!='completed':_,r=request(base+'/topics/'+t['id'],{'status':'completed'},token,'PATCH')
        assert r['progress']==100;assert request(base,token=token)[1]['progress']==100;print('PASS — complete roadmap persisted at 100%')
        request('/api/auth/logout',{},token);print('PASS — sign out')
        print('HTTP smoke test completed successfully; no live LLM provider call was made.')
    finally:server.terminate();server.wait(timeout=10)
