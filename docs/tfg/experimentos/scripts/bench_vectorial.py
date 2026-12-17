"""Banco del almacén vectorial (experimento 2026-12-14). Uso: python bench_vectorial.py sqlite-vec|chromadb|lancedb"""
import sys, time, os, shutil, json, numpy as np
motor=sys.argv[1]; N=10000; D=384; Q=200; K=5
rng=np.random.default_rng(0)
X=rng.standard_normal((N,D)).astype(np.float32); X/=np.linalg.norm(X,axis=1,keepdims=True)
ent=np.arange(N)%20  # 20 entrevistas
qs=X[rng.choice(N,Q,replace=False)]+0.05*rng.standard_normal((Q,D)).astype(np.float32)
qent=rng.integers(0,20,Q)
def exact(q,e):
    m=np.where(ent==e)[0]; s=X[m]@q; return set(m[np.argsort(-s)[:K]].tolist())
ruta=f"/tmp/vb/db_{motor}"; shutil.rmtree(ruta,ignore_errors=True); os.makedirs(ruta)
res={"motor":motor}
if motor=="sqlite-vec":
    import sqlite3, sqlite_vec
    db=sqlite3.connect(f"{ruta}/a.db"); db.enable_load_extension(True); sqlite_vec.load(db)
    db.execute(f"create virtual table v using vec0(id integer primary key, entrevista integer partition key, emb float[{D}] distance_metric=cosine)")
    t=time.perf_counter()
    db.executemany("insert into v(id,entrevista,emb) values(?,?,?)",[(i,int(ent[i]),X[i].tobytes()) for i in range(N)]); db.commit()
    res["insercion_s"]=time.perf_counter()-t
    def buscar(q,e): return [r[0] for r in db.execute("select id from v where emb match ? and k=? and entrevista=?",(q.tobytes(),K,int(e)))]
    def borrar(e): db.execute("delete from v where entrevista=?",(e,)); db.commit()
elif motor=="chromadb":
    import chromadb
    c=chromadb.PersistentClient(path=ruta).create_collection("vectores",metadata={"hnsw:space":"cosine"})
    t=time.perf_counter()
    for a in range(0,N,2000):
        c.add(ids=[str(i) for i in range(a,a+2000)],embeddings=X[a:a+2000],metadatas=[{"entrevista":int(ent[i])} for i in range(a,a+2000)])
    res["insercion_s"]=time.perf_counter()-t
    def buscar(q,e): return [int(i) for i in c.query(query_embeddings=[q],n_results=K,where={"entrevista":int(e)})["ids"][0]]
    def borrar(e): c.delete(where={"entrevista":e})
else:
    import lancedb, pyarrow as pa
    db=lancedb.connect(ruta)
    t=time.perf_counter()
    tb=db.create_table("v",data=[{"id":i,"entrevista":int(ent[i]),"vector":X[i]} for i in range(N)])
    res["insercion_s"]=time.perf_counter()-t
    def buscar(q,e): return [r["id"] for r in tb.search(q).metric("cosine").where(f"entrevista = {int(e)}",prefilter=True).limit(K).to_list()]
    def borrar(e): tb.delete(f"entrevista = {e}")
buscar(qs[0],qent[0])
lat=[];rec=[]
for q,e in zip(qs,qent):
    t=time.perf_counter(); r=buscar(q,e); lat.append((time.perf_counter()-t)*1000)
    rec.append(len(set(r)&exact(q,e))/K)
res["consulta_ms_mediana"]=float(np.median(lat)); res["consulta_ms_p95"]=float(np.percentile(lat,95)); res["recall@5"]=float(np.mean(rec))
t=time.perf_counter(); borrar(3); res["borrado_entrevista_ms"]=(time.perf_counter()-t)*1000
r=buscar(qs[0],3); res["tras_borrado_resultados"]=len(r)
res["disco_MB"]=sum(os.path.getsize(os.path.join(dp,f)) for dp,_,fs in os.walk(ruta) for f in fs)/1e6
print(json.dumps({k:(round(v,3) if isinstance(v,float) else v) for k,v in res.items()}))
