"""Course content: title, explanation, runnable example. Quiz choices are derived from the topic definitions."""
import random
from urllib.parse import quote_plus
from pathlib import Path
NAMES = ['Python Fundamentals','Control Flow and Functions','Data Structures','File and Exception Handling','Object-Oriented Programming','Database Connectivity','API / Automation / Reporting']
ALL_MODULES=[]
for mid,name in enumerate(NAMES,1):
    lines=(Path(__file__).parent / ('module%d.txt'%mid)).read_text(encoding='utf-8').strip().splitlines()
    topics=[]
    for i,line in enumerate(lines,1):
        title,theory,code=line.split('|',2)
        topics.append({'id':i,'title':title,'theory':theory,'key_points':[theory, 'Run the example and change its values to practise.'],'code':code.replace('\\n','\n'),'video':'https://www.youtube.com/results?search_query='+quote_plus('Python '+title+' tutorial')})
    quiz=[]
    rng=random.Random(mid)
    for t in topics[:10]:
        options=[t['theory']]+rng.sample([x['theory'] for x in topics if x!=t],3)
        rng.shuffle(options)
        quiz.append({'question':'Which statement correctly describes '+t['title']+'?','options':options,'answer_index':options.index(t['theory'])})
    ALL_MODULES.append({'id':mid,'title':name,'topics':topics,'quiz':quiz})
def get_module(module_id):
    if not 1<=module_id<=len(ALL_MODULES): raise ValueError('Invalid module')
    return ALL_MODULES[module_id-1]
