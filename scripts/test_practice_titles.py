"""Practice backfill is cosmetic, account-scoped, repeatable and atomic."""
import json, os, pathlib, sqlite3, urllib.error, urllib.request

BASE=os.environ['QUIZFOLK_TEST_URL']
STATE=pathlib.Path(os.environ['QUIZFOLK_STATE_DIR'])/'quizfolk.sqlite'
def req(route,body=None,token=None,status=200):
    headers={'Content-Type':'application/json','X-Quizfolk-Client':'4'}
    if token:headers['Authorization']='Bearer '+token
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE+route,headers=headers,data=None if body is None else json.dumps(body).encode()),timeout=20) as response:code=response.status;data=json.load(response)
    except urllib.error.HTTPError as error:code=error.code;data=json.load(error)
    assert code==status,(route,code,data)
    return data

a=req('register',{'name':'Practice title recovery'},status=201)['token']
b=req('register',{'name':'Practice second'},status=201)['token']
pid=req('profile',token=a)['id']
# Existing online XP is deliberately below the level-ten threshold.
with sqlite3.connect(STATE) as db:
    for i in range(81):
        db.execute('INSERT INTO matches(id,player_id,topic,kind,opponent,packet,opponent_points,answers,score,opponent_score,completed,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                   (f'online-{i}',pid,'20','bot','Bot','[]','[]','[]',130 if i<80 else 66,0 if i<80 else 70,1,1))
before=req('player',token=a);wallet=req('coins',token=a)['wallet']['coins']
assert before['topics'][0]['xp']==21706 and before['topics'][0]['level']==8
assert before['titles']==[{'id':'newcomer','name':'Newcomer'}]
runs=[{'id':f'legacy-practice-{i}','topicID':'20','score':140,'opponentScore':0} for i in range(35)]
reply=req('practice-titles',{'runs':runs},a)
assert set(reply['accepted'])=={r['id'] for r in runs}
assert reply['practiceTopics']==[{'topicID':'20','xp':9800}]
assert req('practice-titles',{'runs':runs},a)==reply,'Retry must not double count'
card=req('player',token=a)
assert card['topics']==before['topics'] and card['stats']==before['stats'],'Practice must not become online XP or wins'
assert any(t['id']=='20:10' and t['name']=='Mythology Scholar' for t in card['titles'])
req('social-settings',{'titleID':'20:10'},a)
assert req('player',token=a)['title']=='Mythology Scholar'
assert req('coins',token=a)['wallet']['coins']==wallet
assert req('player',token=b)['practiceTopics']==[]
req('social-settings',{'titleID':'20:10'},b,403)
# Duplicates are scoped to the owner; a second device's fresh ID adds once.
req('practice-titles',{'runs':[runs[0]]},b)
new={'id':'other-device','topicID':'20','score':160,'opponentScore':0}
assert req('practice-titles',{'runs':[new]},a)['practiceTopics'][0]['xp']==10100
# Conflict after an earlier new item rolls the entire batch back.
req('practice-titles',{'runs':[dict(new,id='rollback'),dict(runs[0],score=139)]},a,409)
assert req('practice-titles',{'runs':[]},a)['practiceTopics'][0]['xp']==10100
for bad in [dict(new,score=161),dict(new,score=-1),dict(new,score=True),dict(new,topicID='unknown'),dict(new,id='../bad')]:
    req('practice-titles',{'runs':[bad]},a,400)
req('practice-titles',{'runs':[new]*101},a,400)
req('practice-titles',{'runs':[]},status=401)
req('delete-account',{},a)
with sqlite3.connect(STATE) as db:
    assert db.execute('SELECT COUNT(*) FROM practice_title_runs WHERE player_id=?',(pid,)).fetchone()[0]==0
print('Practice title backfill, level-ten unlock, selection, retries, isolation, validation and deletion passed.')
