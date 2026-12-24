"""List A raw cells: Grierson 1928, one column per variety. load() -> variety, item number, item name, form."""
import duckdb,sys,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from list_columns import COL
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load():
    c=duckdb.connect(R+'/data/jambu/jambu.db',read_only=True)
    q=c.sql("select Form form,Original orig,regexp_extract(Source,'concept (\\d+)_',1)::int k,regexp_extract(Source,'concept \\d+_(\\w+)',1) item,regexp_extract(Source,'form ([^\\]]*?)-\\d+_',1) col from forms where Source like 'grierson-lsi1928%' and regexp_matches(Source,'concept \\d+_')").df()
    inv={v:k for k,v in COL.items()}; q=q[q.col.isin(inv)].copy(); q['v']=q.col.map(inv); q['form']=q.form.str.strip().str.lower(); return q.drop_duplicates(['v','k','form']).reset_index(drop=True)
if __name__=='__main__':
    q=load(); a,b=int(sys.argv[1]),int(sys.argv[2]); print('varieties',q.v.nunique(),'forms',len(q),'distinct',q.drop_duplicates(['k','form']).shape[0])
    for k,g in q[q.k.between(a,b)].groupby('k'): print(k,g.item.iloc[0],':',' | '.join(sorted(g.form.unique())))
