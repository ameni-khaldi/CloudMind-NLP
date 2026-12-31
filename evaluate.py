from engine import *
import math,statistics
topics="""breakfast|morning buffet|food at breakfast|early meal|coffee and breakfast choices
cleanliness|dirty bathroom|clean sheets|dust and stains|housekeeping hygiene
staff|friendly employees|rude personnel|helpful reception team|service attitude
location|city center|near attractions|distance to transport|convenient neighborhood
pool|swimming facilities|crowded pool|water in the pool|outdoor swim
noise|loud neighbors|quiet at night|street sound|sleep disturbance
parking|car park|space for my vehicle|parking fees|garage access
air_conditioning|room temperature|air conditioning|AC cooling|too hot inside
check_in|arrival process|check in queue|reception delays|waiting for keys
room|room size|comfortable bed|bedroom furniture|spacious suite
value|worth the price|extra charges|overpriced stay|cost versus quality
wifi|internet connection|wireless network|wifi speed|online access"""
cases=[]
for line in topics.splitlines():
    label,*qs=line.split('|')
    for i,q in enumerate(qs):
        cases.append(('dev' if i==0 else 'test','What did guests say about '+q+'?',label))
cases.extend([('test','Could guests sleep despite traffic and noisy neighbors?','noise'),('test','Could I work online using the hotel internet?','wifi')])
modes=['semantic','bm25','hybrid','rerank']
def run(n):
    s=Search(n)
    output=[]
    for split,q,label in cases:
        total=s.db.execute('select count(distinct k) from r where primary_aspect=? or secondary_aspect=?',(label,label)).fetchone()[0]
        query.cache_clear()
        for mode in modes:
            query.cache_clear()
            start=time.perf_counter()
            hits=s.find(q,mode)
            ms=1000*(time.perf_counter()-start)
            rel=[int(label in (h['primary_aspect'],h['secondary_aspect'])) for h in hits]
            dcg=lambda a:sum(v/math.log2(i+2) for i,v in enumerate(a))
            output.append(dict(split=split,q=q,label=label,mode=mode,ids=[h['review_id'] for h in hits],rel=rel,P5=sum(rel)/5,R5=sum(rel)/total,MRR5=1/(1+rel.index(1)) if any(rel) else 0,hit5=max(rel,default=0),nDCG5=dcg(rel)/dcg([1]*min(total,5)),ms=ms))
    Path(f'cases{n}.json').write_text(json.dumps(output,indent=1))
    summary={m:{k:round(statistics.mean(row[k] for row in output if row['mode']==m and row['split']=='test'),6) for k in ['P5','R5','MRR5','hit5','nDCG5','ms']} for m in modes}
    Path(f'metrics{n}.json').write_text(json.dumps(summary,indent=2))
    print(summary,flush=True)
if __name__=='__main__':run(int(sys.argv[1]))

