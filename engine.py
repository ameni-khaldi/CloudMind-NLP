import csv,hashlib,itertools,json,re,sqlite3,time,sys
from pathlib import Path
from functools import lru_cache
import faiss,numpy as np,onnxruntime as ort
from tokenizers import Tokenizer

source=Path('hotel_reviews_100k.csv')
fields='review_id hotel_name city country sentiment primary_aspect secondary_aspect has_complaint complaint_severity resolution_status rating review_date trip_type booking_channel dataset_split'.split()
@lru_cache
def model():
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    tok=Tokenizer.from_file('encoder/tokenizer.json')
    tok.enable_padding()
    tok.enable_truncation(max_length=256)
    return tok,ort.InferenceSession('encoder/model.onnx',opt,providers=['CPUExecutionProvider'])

def embed(texts):
    tok,sess=model()
    enc=tok.encode_batch(texts)
    ids=np.array([e.ids for e in enc],dtype='int64')
    mask=np.array([e.attention_mask for e in enc],dtype='int64')
    x=sess.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
    v=(x*mask[:,:,None].astype('f')).sum(1)
    faiss.normalize_L2(v)
    return v

def build(n):
    t=time.perf_counter()
    db=sqlite3.connect(f'{n}.db')
    db.execute("attach 'cache.db' as cache")
    db.execute('create table if not exists cache.vec(k text primary key,v blob)')
    db.execute('create table if not exists checkpoint(sig text)')
    version='sentence2'+''.join(hashlib.sha256(Path('encoder/'+f).read_bytes()).hexdigest() for f in ['model.onnx','tokenizer.json'])
    @lru_cache(maxsize=4096)
    def sentence(s):
        return embed([s])[0]
    sig=version+hashlib.sha256(source.read_bytes()).hexdigest()
    if db.execute('select * from checkpoint').fetchone()!=(sig,):
        db.executescript('drop table if exists r;drop table if exists f;delete from checkpoint;create table r('+','.join(fields)+',k,unique(review_id));create virtual table f using fts5(body);')
        db.execute('insert into checkpoint values(?)',(sig,))
        db.commit()
    db.execute('pragma cache_size=-120000')
    db.execute('pragma cache.cache_size=-120000')
    start=db.execute('select count(*) from r').fetchone()[0]
    with source.open(encoding='utf-8-sig',newline='') as file:
        rows=itertools.islice(csv.DictReader(file),start,n)
        while batch:=list(itertools.islice(rows,4096)):
            pending={}
            for row in batch:
                body=' '.join(row['review_text'].split())
                if not body: raise ValueError(row['review_id'])
                k=hashlib.sha256((version+body).encode()).hexdigest()
                if not db.execute('select 1 from cache.vec where k=?',(k,)).fetchone():pending[k]=body
                db.execute('insert into r values('+','.join('?'*(len(fields)+1))+')',[row[f] for f in fields]+[k])
                db.execute('insert into f(body) values(?)',(body,))
            items=list(pending.items())
            if items:
                keys,texts=zip(*items)
                vectors=np.array([np.mean([sentence(s) for s in re.split(r'(?<=[.!?])\s+',body)],axis=0) for body in texts])
                faiss.normalize_L2(vectors)
                db.executemany('insert into cache.vec values(?,?)',zip(keys,map(bytes,vectors)))
            db.commit()
    idx=faiss.IndexFlatIP(384)
    cursor=db.execute('select v from r join cache.vec using(k) order by r.rowid')
    while b:=cursor.fetchmany(1024):
        idx.add(np.frombuffer(b''.join(x[0] for x in b),'f').reshape(-1,384))
    assert idx.ntotal==n
    faiss.write_index(idx,f'{n}.tmp')
    Path(f'{n}.tmp').replace(f'{n}.faiss')
    print(n,start,time.perf_counter()-t,flush=True)
    db.close()

@lru_cache(maxsize=128)
def query(q):
    return embed([q])

def tokens(s):
    return [w for w in re.findall(r'\w+',s.lower()) if len(w)>2 and w not in 'the and how what was are did for with about guests hotel were'.split()]

def where(filters):
    if not set(filters)<=set(fields):raise ValueError(filters)
    return ' and '.join('r.'+k+'=?' for k in filters) or '1',list(filters.values())

class Search:
    def __init__(self,n):
        self.db=sqlite3.connect(f'{n}.db')
        self.db.row_factory=sqlite3.Row
        self.idx=faiss.read_index(f'{n}.faiss')
        assert self.idx.ntotal==self.db.execute('select count(*) from r').fetchone()[0]==n
    def find(self,q,mode='rerank',filters=None,k=5):
        cond,args=where(filters or {})
        words=set(tokens(q))
        sem,lex={},{}
        if mode!='bm25':
            allowed={r[0] for r in self.db.execute('select rowid from r where '+cond,args)} if filters else None
            d,ids=self.idx.search(query(q),self.idx.ntotal if filters else min(500,self.idx.ntotal))
            for i,s in zip(ids[0],d[0]):
                j=int(i)+1
                if allowed is None or j in allowed:sem[j]=float(s)
                if len(sem)>=250:break
        if mode!='semantic' and words:
            sql='select f.rowid,bm25(f) from f join r on r.rowid=f.rowid where f match ? and '+cond+' order by rank limit 250'
            lex=dict(self.db.execute(sql,[' OR '.join('"'+w+'"' for w in sorted(words))]+args))
        scores={}
        for group in [sem,lex]:
            for rank,j in enumerate(group,1):scores[j]=scores.get(j,0)+1/(60+rank)
        out=[]
        seen=set()
        for j in sorted(scores,key=scores.get,reverse=True):
            row=dict(self.db.execute('select r.*,body from r join f on r.rowid=f.rowid where r.rowid=?',(j,)).fetchone())
            if row['k'] in seen:continue
            seen.add(row.pop('k'))
            overlap=len(words.intersection(tokens(row['body'])))/max(1,len(words))
            score=scores[j]*30
            if mode=='rerank':
                cos=sem.get(j)
                if cos is None:cos=float(self.idx.reconstruct(j-1)@query(q)[0])
                score=.2*score+.55*cos+.25*overlap
            out.append(dict(row,score=score,cos=sem.get(j),bm25=lex.get(j),before=len(out)+1))
            if len(out)==30:break
        return sorted(out,key=lambda x:-x['score'])[:k]

if __name__=='__main__':build(int(sys.argv[1]))

