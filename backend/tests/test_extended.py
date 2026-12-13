"""Additional deterministic acceptance and simulated-provider tests."""
import json, httpx, pytest
from copy import deepcopy
from app.schemas import SkillGraph, Intake, Profile, Account, Progress, Match
from app.planner import call_json, PlanError, parse_demo_time, validate_graph, profile_for, gap_matches, assemble, view
from app.knowledge import DEMO_GRAPHS, resources

@pytest.mark.parametrize('email,password',[('abc','password123'),('a@@b.com','password123'),('a@b','password123'),('a b@c.com','password123'),('@b.com','password123'),('abc@','password123'),('a@b.com','short'),('a@b.com','x'*129)])
def test_bad_accounts(client,email,password): assert client.post('/api/auth/register',json={'email':email,'password':password}).status_code==422
@pytest.mark.parametrize('value,expected',[('2 hrs per week',2),('60 minutes weekly',1),('24 hours every day',168),('1 hour on Saturday',1),('1.5 hours on Sunday',1.5),('2 hours on weekends plus 3 hours on weekdays',19),('0.00001 hours weekly',None),('1 hour daily and 2 hours weekends',None)])
def test_more_time(value,expected): assert parse_demo_time(value)==expected
@pytest.mark.parametrize('bad',['id','importance','description','why','hours','parent','concepts','unknown_field'])
def test_schema_bounds(bad):
    data=deepcopy(DEMO_GRAPHS['python']); t=data[1]
    t.update({'id':{'id':'invalid space'},'importance':{'importance':6},'description':{'description':''},'why':{'why':''},'hours':{'hours':0},'parent':{'parent':'nonexistent'},'concepts':{'concepts':['x']*13},'unknown_field':{'unknown':'value'}}[bad])
    with pytest.raises(ValueError): validate_graph(SkillGraph(target='Python',topics=data))
@pytest.mark.parametrize('target,node,expected',[('python','syntax','python'),('python','testing','pytest'),('react','javascript','js'),('react','components','react'),('react','html','web'),('machine learning','algebra','algebra'),('machine learning','statistics','stats'),('machine learning','evaluation','ml')])
def test_resource_catalog(target,node,expected):
    g=SkillGraph(target=target,topics=DEMO_GRAPHS[target]); t=next(t for t in g.topics if t.id==node);r=resources(t,'mixed','beginner');assert expected in {x['id'] for x in r};assert all(x['url'].startswith('https://') for x in r);assert len(r)<=3

class FakeClient:
    def __init__(self, replies,requests): self.replies=replies;self.requests=requests
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def post(self,url,**kwargs):
        self.requests.append((url,kwargs));status,body=self.replies.pop(0)
        return httpx.Response(status,json=body,request=httpx.Request('POST',url))
def reply(text):return {'choices':[{'message':{'content':text}}]}
@pytest.mark.parametrize('scenario',['valid','retry_invalid','invalid_twice','unauthorized','forbidden','rate_limit','server_error','missing_choices','bad_schema','missing_key'])
def test_provider_response(monkeypatch,scenario):
    monkeypatch.setenv('AI_MODE','live'); monkeypatch.setenv('OPENAI_MODEL','gpt-4.1-mini');monkeypatch.setenv('OPENAI_API_KEY','fake-test-key')
    valid=reply(json.dumps({'target':'Rust','skills':['Python'],'weekly_hours':5,'uncertainty':''})); bad=reply('invalid-json')
    responses={'valid':[(200,valid)],'retry_invalid':[(200,bad),(200,valid)],'invalid_twice':[(200,bad)]*2,'unauthorized':[(401,{})],'forbidden':[(403,{})],'rate_limit':[(429,{})],'server_error':[(500,{})]*2,'missing_choices':[(200,{})]*2,'bad_schema':[(200,reply('{"target":"Rust"}'))]*2,'missing_key':[]}[scenario]
    reqs=[];monkeypatch.setattr('app.planner.httpx.Client',lambda **kw:FakeClient(responses,reqs))
    if scenario=='missing_key':monkeypatch.delenv('OPENAI_API_KEY')
    if scenario in ('valid','retry_invalid'):
        p=call_json(Profile,'Extract profile',{'target':'Rust'});assert p.target=='Rust';assert p.weekly_hours==5
        assert reqs[0][1]['json']['response_format']=={'type':'json_object'};assert reqs[0][1]['json']['store'] is False;assert 'untrusted' in reqs[0][1]['json']['messages'][0]['content']
    else:
        with pytest.raises(PlanError):call_json(Profile,'Extract profile',{'target':'Rust'})
    assert not responses

@pytest.mark.parametrize('skills',['No Python','I do not know Python','I want to learn Python','Never used Python'])
def test_negated_prior_knowledge(client,auth,payload,skills):
    r=client.post('/api/roadmaps',headers=auth,json={**payload,'current_skills':skills});assert r.status_code==201;assert next(t for t in r.json()['topics'] if t['id']=='python')['gap']=='missing'
def test_ambiguous_availability(client,auth,payload):
    r=client.post('/api/roadmaps',headers=auth,json={**payload,'availability':'Whenever I am free'}).json();assert r['estimated_weeks'] is None;assert r['profile']['uncertainty'];assert all(t['week_start'] is None for t in r['topics'])
def test_long_target_graceful(client,auth,payload): assert client.post('/api/roadmaps',headers=auth,json={**payload,'target':'x'*200}).status_code==422
def test_many_skills_graceful(client,auth,payload): assert client.post('/api/roadmaps',headers=auth,json={**payload,'current_skills':','.join('Skill '+str(i) for i in range(81))}).status_code==422
def test_weekly_log(client,auth,roadmap):
    r=client.patch(f'/api/roadmaps/{roadmap["id"]}/topics/algebra',headers=auth,json={'minutes':30});assert r.status_code==200;assert r.json()['weekly_minutes']==30

def test_cache_private_data_absent(client,auth,roadmap):
    from app.db import Session,GraphCache
    with Session() as db:
        graph=db.get(GraphCache,roadmap['cache_key']);assert set(graph.data)=={'target','topics'};assert 'basic Statistics' not in json.dumps(graph.data)
def test_all_known(client,auth,payload):
    skills=', '.join(t['title'] for t in DEMO_GRAPHS['machine learning'] if t['parent']);r=client.post('/api/roadmaps',headers=auth,json={**payload,'current_skills':skills}).json();assert r['progress']==100;assert r['total']==0;assert r['estimated_weeks']==0;assert r['next_topic'] is None

def test_unknown_topic(client,auth,roadmap):assert client.patch(f'/api/roadmaps/{roadmap["id"]}/topics/unknown',headers=auth,json={'status':'completed'}).status_code==404
def test_nonowner_schedule(client,auth,roadmap):
    t=client.post('/api/auth/register',json={'email':'other@example.com','password':'password123'}).json()['token'];assert client.patch(f'/api/roadmaps/{roadmap["id"]}/availability',headers={'Authorization':'Bearer '+t},json={'availability':'5 hours weekly'}).status_code==404
def test_stage_order_and_schedule(roadmap):
    topics=roadmap['topics']; assert [t['stage'] for t in topics]==sorted(t['stage'] for t in topics); assert all(t['week_end']>=t['week_start'] for t in topics if t['week_start']);assert max(t['week_end'] or 0 for t in topics)==roadmap['estimated_weeks']

def test_live_graph_generation_cache_with_simulated_provider(monkeypatch,client):
    from app.db import Session
    from app.planner import graph_for
    monkeypatch.setenv('AI_MODE','live');monkeypatch.setenv('OPENAI_MODEL','gpt-4.1-mini'); calls=[]
    def simulated(schema,prompt,data):
        calls.append(data);return SkillGraph(target='Rust',topics=DEMO_GRAPHS['python'])
    monkeypatch.setattr('app.planner.call_json',simulated)
    p=Profile(target='Rust',skills=['PRIVATE_SKILL'],weekly_hours=4)
    with Session() as db:
        g,hit,key=graph_for(p,db);assert not hit;assert g.target=='Rust';assert calls==[{'target':'Rust'}];g2,hit2,key2=graph_for(p,db);assert hit2;assert key==key2;assert g2==g;assert len(calls)==1

def test_bad_cached_graph_replaced(client,auth,payload,roadmap):
    from app.db import Session,GraphCache
    with Session() as db:
        row=db.get(GraphCache,roadmap['cache_key']);row.data={'target':'Machine Learning','topics':[]};db.commit()
    r=client.post('/api/roadmaps',headers=auth,json=payload);assert r.status_code==201;assert not r.json()['cache_hit'];assert r.json()['cache_key']==roadmap['cache_key']
