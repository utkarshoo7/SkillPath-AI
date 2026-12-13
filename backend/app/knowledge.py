"""Small, explicitly curated demo catalog. URLs are maintained references, not live checked."""
from .schemas import SkillGraph, Topic

def row(id,title,parent,req,hours,importance,concepts,why):
    return dict(id=id,title=title,parent=parent,prerequisites=req,hours=hours,importance=importance,concepts=concepts,description=f'Study and practise {title.lower()} through small examples.',why=why)

DEMO_GRAPHS={
'machine learning':[
row('foundations','Foundations',None,[],1,5,[],'Foundations support model development.'),
row('python','Python','foundations',[],8,5,['Functions','Collections','NumPy basics'],'Python is useful for implementing ML workflows.'),
row('statistics','Statistics','foundations',[],8,5,['Probability','Descriptive statistics','Distributions'],'Statistics helps reason about uncertainty and data.'),
row('algebra','Linear algebra','foundations',[],6,4,['Vectors','Matrices','Dot products'],'Many models operate on vectors and matrices.'),
row('core','Core machine learning',None,[],1,5,[],'Core concepts provide a practical modeling foundation.'),
row('regression','Regression','core',['python','statistics','algebra'],8,5,['Linear regression','Loss functions','Regularization'],'Regression introduces prediction of numeric outcomes.'),
row('classification','Classification','core',['python','statistics'],8,5,['Logistic regression','Decision trees','Class labels'],'Classification is used for discrete predictions.'),
row('evaluation','Model evaluation','core',['regression','classification'],6,5,['Train/test split','Cross-validation','Precision and recall'],'Evaluation measures generalization on held-out data.'),
row('practice','Applied learning',None,[],1,4,[],'Practice integrates concepts into a coherent workflow.'),
row('project','End-to-end ML project','practice',['evaluation'],10,4,['Data preparation','Training pipeline','Error analysis'],'A project connects modeling and evaluation.'),
],
'python':[
row('basics','Python foundations',None,[],1,5,[],'The core language is the starting point.'),
row('syntax','Python syntax','basics',[],5,5,['Variables','Types','Conditionals'],'Syntax is needed to read and write programs.'),
row('collections','Collections and loops','basics',['syntax'],6,5,['Lists','Dictionaries','Loops'],'Collections organize and process data.'),
row('functions','Functions','basics',['syntax'],5,5,['Arguments','Return values','Scope'],'Functions organize reusable logic.'),
row('applied','Applied Python',None,[],1,4,[],'Practice turns language knowledge into useful programs.'),
row('files','Files and errors','applied',['functions','collections'],5,4,['File I/O','Exceptions','JSON'],'Programs need to handle data and errors.'),
row('testing','Testing','applied',['functions'],4,4,['Assertions','Unit tests'],'Tests help check program behavior.'),
row('project','Python project','applied',['files','testing'],8,5,['CLI design','Implementation','Documentation'],'A project integrates the skills.'),
],
'react':[
row('foundations','Web foundations',None,[],1,5,[],'React runs in the web platform.'),
row('html','HTML and CSS','foundations',[],6,4,['Semantic HTML','CSS layout'],'Interfaces depend on browser markup and styles.'),
row('javascript','JavaScript','foundations',[],10,5,['Functions','Arrays','Async code'],'React components are JavaScript functions.'),
row('react-core','React core',None,[],1,5,[],'Core React concepts enable interactive UI.'),
row('components','Components and props','react-core',['html','javascript'],6,5,['JSX','Props','Composition'],'Components encapsulate reusable UI.'),
row('state','State and events','react-core',['components'],6,5,['State','Events','Forms'],'State makes interfaces interactive.'),
row('effects','Effects and data fetching','react-core',['state'],6,4,['Effects','Fetch','Loading states'],'Data fetching connects UI to external data.'),
row('project','React project','react-core',['effects'],8,4,['Component structure','Testing','Deployment'],'Projects integrate React concepts.'),
]}
# Parent containers are organizational only: their estimates are excluded from the plan.
CATALOG=[
('python','Python tutorial','https://docs.python.org/3/tutorial/','reading','beginner', ['python','syntax','collections','functions','files']),
('python-ex','Python exercises','https://exercism.org/tracks/python','projects','beginner',['python','syntax','collections','functions','project']),
('stats','Khan Academy statistics and probability','https://www.khanacademy.org/math/statistics-probability','videos','beginner',['statistics','probability']),
('algebra','Linear algebra – MIT OpenCourseWare','https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/','videos','intermediate',['linear algebra','algebra','vectors','matrices']),
('ml','Scikit-learn user guide','https://scikit-learn.org/stable/user_guide.html','reading','intermediate',['machine learning','regression','classification','evaluation','model evaluation']),
('ml-ex','Scikit-learn examples','https://scikit-learn.org/stable/auto_examples/index.html','projects','intermediate',['machine learning','regression','classification','evaluation','ml project']),
('ml-video','Google Machine Learning Crash Course','https://developers.google.com/machine-learning/crash-course','reading','beginner',['machine learning','regression','classification','evaluation']),
('js','MDN JavaScript guide','https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide','reading','beginner',['javascript']),
('web','MDN Learn Web Development','https://developer.mozilla.org/en-US/docs/Learn_web_development','reading','beginner',['html','css','web foundations']),
('react','React Learn','https://react.dev/learn','reading','beginner',['react','components','props','state','effects']),
('react-ex','React tutorial: Tic-Tac-Toe','https://react.dev/learn/tutorial-tic-tac-toe','projects','beginner',['react','components','state','react project']),
('pytest','Pytest getting started','https://docs.pytest.org/en/stable/getting-started.html','reading','intermediate',['testing','unit tests']),
('git','Pro Git book','https://git-scm.com/book/en/v2','reading','beginner',['git','version control']),
('sql','PostgreSQL tutorial','https://www.postgresql.org/docs/current/tutorial.html','reading','beginner',['sql','postgresql','database']),
('docker','Docker getting started','https://docs.docker.com/get-started/','reading','beginner',['docker','containers']),
('fastapi','FastAPI tutorial','https://fastapi.tiangolo.com/tutorial/','reading','beginner',['fastapi','rest api','apis']),
('rag','LangChain retrieval documentation','https://docs.langchain.com/oss/python/langchain/retrieval','reading','intermediate',['rag','retrieval','embeddings']),
('langgraph','LangGraph overview','https://docs.langchain.com/oss/python/langgraph/overview','reading','intermediate',['langgraph','agents']),
]
def resources(topic,preference,experience):
    text=(topic.title+' '+' '.join(topic.concepts)).casefold()
    import re
    rows=[]
    for id,title,url,kind,level,tags in CATALOG:
        score=sum(bool(re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',text)) for t in tags)
        if score: rows.append((score*4+(2 if preference==kind else 0)+(1 if experience==level else 0),id,title,url,kind,level))
    return [dict(id=id,title=title,url=url,format=kind,level=level,why=f'Mapped to {topic.title}; {kind} material at {level} level.',source='Curated catalog; link availability not live-checked') for _,id,title,url,kind,level in sorted(rows,reverse=True)[:3]]
