from assistant import *
from http.server import HTTPServer,BaseHTTPRequestHandler

facets='hotel_name country sentiment primary_aspect has_complaint complaint_severity resolution_status trip_type booking_channel rating'.split()
class App:
    def __init__(self,n):
        self.s=Search(n)
        self.log=sqlite3.connect('activity.db')
        self.log.execute('create table if not exists activity(q,mode,ms,escalate,vote)')
        self.meta={k:[r[0] for r in self.s.db.execute('select distinct '+k+' from r order by 1')] for k in facets}
    def call(self,url,data):
        if not isinstance(data,dict):
            raise ValueError('Expected a JSON object')
        if url in ('/chat','/lab') and (not isinstance(data.get('q'),str) or not data['q'].strip()):
            raise ValueError('Missing question')
        if url=='/chat' and (data.get('mode') not in ('semantic','bm25','hybrid','rerank') or type(data.get('use')) is not bool):
            raise ValueError('Invalid search options')
        db=self.s.db
        f=data.get('filters',{})
        cond,args=where(f)
        if url=='/init':
            return dict(meta=self.meta,docs=docs,metrics={str(n):json.loads(p.read_text()) for n in [1000,100000] if (p:=Path(f'metrics{n}.json')).exists()})
        if url=='/chat':
            result=ask(self.s,data['q'][:400],data['mode'],f,data['use'],data.get('previous','')[:400])
            with self.log:
                result['id']=self.log.execute('insert into activity values(?,?,?,?,null)',(data['q'][:400],data['mode'],result['ms'],result['escalate'])).lastrowid
            return result
        if url=='/vote':
            if data.get('vote') not in (0,1):
                raise ValueError('Invalid vote')
            with self.log:self.log.execute('update activity set vote=? where rowid=?',(int(data['vote']),int(data['id'])))
            return True
        if url=='/stats':
            def rows(columns,tail=''):
                return [list(x) for x in db.execute('select '+columns+' from r where '+cond+' '+tail,args)]
            return dict(counts=rows('count(*),count(distinct hotel_name),round(avg(rating),2),round(100*avg(has_complaint),2)')[0],
                sentiment=rows('sentiment,count(*)','group by 1'),
                topics=rows('primary_aspect,sum(has_complaint)','group by 1 order by 2 desc'),
                hotels=rows('hotel_name,round(avg(rating),2)','group by 1 order by 2 desc'),
                trend=rows('substr(review_date,1,7),round(avg(rating),2)','group by 1 order by 1'),
                usage=self.log.execute('select count(*),round(avg(ms)),sum(escalate),round(avg(vote),2) from activity').fetchone())
        if url=='/lab':
            text=data['q'][:500]
            v=embed([text])[0]
            x=self.s.idx.reconstruct_n(0,150)
            x=np.vstack([x,v])
            x-=x.mean(0)
            u,s,_=np.linalg.svd(x,full_matrices=False)
            return dict(clean=' '.join(text.split()),tokens=model()[0].encode(text).tokens,sentences=re.split(r'(?<=[.!?])\s+',text),sentiment=predict(text),pca=(u[:,:2]*s[:2]).tolist(),vector=v[:12].tolist())
        raise ValueError(url)

class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path!='/':return self.send_error(404)
        self.reply(Path('index.html').read_bytes(),'text/html')
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length',0))
            if self.headers.get_content_type()!='application/json' or not 0<size<=16000:
                return self.send_error(400)
            result=app.call(self.path,json.loads(self.rfile.read(size)))
            self.reply(json.dumps(result).encode(),'application/json')
        except (ValueError,KeyError,TypeError):
            self.send_error(400)
        except Exception as error:
            self.log_error('Internal error %s',type(error).__name__)
            self.send_error(500)
if __name__=='__main__':
    app=App(int(sys.argv[1]) if len(sys.argv)>1 else 100000)
    print('http://127.0.0.1:8765',flush=True)
    HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
