from server import *
app=App(100000)
s=app.s
assert app.call('/stats',{})['counts'][:2]==[100000,50]
assert s.db.execute('select count(distinct k) from r').fetchone()[0]==70134
assert len(app.call('/lab',dict(q='Room was dirty.'))['pca'])==151
f=dict(hotel_name='Coral Garden Sousse 1',sentiment='negative',has_complaint='1',primary_aspect='wifi')
for m in ['semantic','bm25','hybrid','rerank']:
    hits=s.find('wifi internet',m,f)
    assert hits and all(all(h[k]==v for k,v in f.items()) for h in hits)
tests={'How to filter results in CloudMind?':'CM1','CloudMind empty results':'CM2','CloudMind resume indexing after a crash':'CM3','CloudMind confidence score':'CM4','Are CloudMind reviews synthetic?':'CM5','CloudMind disable local language model':'CM6','How to modify a direct Hilton reservation?':'H1','Hilton cancellation policy':'H2','Chrome ERR_INTERNET_DISCONNECTED':'G1','Chrome ERR_CONNECTION_TIMED_OUT':'G2','What is the cancellation policy?':None,'Can I modify my reservation?':None,'Who won the world cup?':None,'How far is Mars?':None,'What are the most frequent complaints?':'SQL'}
results=[]
for q,target in tests.items():
    r=ask(s,q,use=target in ('CM3','H1'))
    found=r['hits'][0]['review_id'] if r['hits'] else None
    results.append(dict(q=q,target=target,found=found,ok=target==found,**r))
    Path('dialogues.json').write_text(json.dumps(results,indent=2))
    print(q,found,r['status'],flush=True)
print(sum(x['ok'] for x in results),'/',len(results))
