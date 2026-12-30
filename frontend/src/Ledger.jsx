import './search.css';
import {useEffect,useState} from 'react';
import {api} from './api.js';
import {categories,money,parseMinor,localDate} from './money.js';

function initial(start,end){
  const today=localDate();
  return {direction:'expense',amount:'',category:'Food',occurred_on:today>=start&&today<=end?today:start,note:''};
}
export default function Ledger({start,end,revision,onChanged}){
  const [page,setPage]=useState(null),[pageError,setPageError]=useState(null),[loadingMore,setLoadingMore]=useState(false),[form,setForm]=useState(()=>initial(start,end)),[editing,setEditing]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const [query,setQuery]=useState(''),[directionFilter,setDirectionFilter]=useState(''),[categoryFilter,setCategoryFilter]=useState('');
  const pageKey=JSON.stringify([start,end,revision,query,directionFilter,categoryFilter]);
  const rows=page?.key===pageKey?page.rows:null;
  const next=page?.key===pageKey?page.next:null;
  const loadError=pageError?.key===pageKey?pageError.message:'';
  useEffect(()=>{
    const c=new AbortController();
    api.transactionPage(start,end,c.signal,{q:query,direction:directionFilter,category:categoryFilter})
      .then(value=>{if(!c.signal.aborted){setPage({key:pageKey,rows:value.rows,next:value.next_cursor});setPageError(null);}})
      .catch(err=>{if(!c.signal.aborted)setPageError({key:pageKey,message:err.message});});
    return ()=>c.abort();
  },[start,end,query,directionFilter,categoryFilter,pageKey]);
  async function loadMore(){
    if(!next||loadingMore)return;
    setLoadingMore(true);setPageError(null);
    try{
      const value=await api.transactionPage(start,end,undefined,{q:query,direction:directionFilter,category:categoryFilter},next);
      setPage(current=>{
        if(current?.key!==pageKey)return current;
        const seen=new Set(current.rows.map(row=>row.id));
        return {key:pageKey,rows:[...current.rows,...value.rows.filter(row=>!seen.has(row.id))],next:value.next_cursor};
      });
    }catch(err){setPageError({key:pageKey,message:err.message});}
    finally{setLoadingMore(false);}
  }
  function field(name,value){setForm(old=>({...old,[name]:value}));}
  function reset(){setEditing(null);setForm(initial(start,end));}
  async function submit(event){
    event.preventDefault();setBusy(true);setError('');
    try{
      const payload={direction:form.direction,amount_minor:parseMinor(form.amount),category:form.category,occurred_on:form.occurred_on,note:form.note};
      if(editing===null)await api.create(payload);else await api.update(editing,payload);
      reset();onChanged();
    }catch(err){setError(err.message);}finally{setBusy(false);}
  }
  async function remove(id){
    if(!window.confirm('Delete this transaction?'))return;
    setBusy(true);setError('');
    try{await api.remove(id);if(editing===id)reset();onChanged();}catch(err){setError(err.message);}finally{setBusy(false);}
  }
  return <section className="panel ledger" id="ledger"><div className="panel-head"><h2>{editing===null?'Record a transaction':'Edit transaction'}</h2>{editing!==null&&<button className="secondary" onClick={reset}>Cancel edit</button>}</div>
    {error&&<p className="error" role="alert">{error}</p>}
    <form className="entry-form" onSubmit={submit}>
      <label>Type<select value={form.direction} onChange={event=>{const direction=event.target.value;setForm(old=>({...old,direction,category:direction==='income'?'Salary':'Food'}));}}><option value="expense">Expense</option><option value="income">Income</option></select></label>
      <label>Amount (INR)<input required inputMode="decimal" value={form.amount} onChange={event=>field('amount',event.target.value)} placeholder="0.00"/></label>
      <label>Category<select value={form.category} onChange={event=>field('category',event.target.value)}>{categories.map(c=><option key={c}>{c}</option>)}</select></label>
      <label>Date<input type="date" required min={start} max={end} value={form.occurred_on} onChange={event=>field('occurred_on',event.target.value)}/></label>
      <label className="entry-note">Note<input maxLength={180} value={form.note} onChange={event=>field('note',event.target.value)} placeholder="Optional description"/></label>
      <button className="primary" disabled={busy}>{busy?'Saving...':editing===null?'Add transaction':'Save changes'}</button>
    </form>
    <div className="panel-head ledger-head"><h2>Transaction history</h2></div>
    <div className="ledger-filters"><label>Search<input type="search" maxLength={80} value={query} onChange={e=>setQuery(e.target.value)} placeholder="Note or category"/></label>
      <label>Direction<select value={directionFilter} onChange={e=>setDirectionFilter(e.target.value)}><option value="">All</option><option value="income">Income</option><option value="expense">Expense</option></select></label>
      <label>Category<select value={categoryFilter} onChange={e=>setCategoryFilter(e.target.value)}><option value="">All categories</option>{categories.map(c=><option key={c}>{c}</option>)}</select></label></div>
    {loadError&&<p className="error" role="alert">{loadError} <button className="secondary" onClick={onChanged}>Retry</button></p>}{!rows?<p className="empty" role="status">{loadError?"Unable to load ledger.":"Loading ledger..."}</p>:rows.length===0?<p className="empty">No matching transactions for this month.</p>:<div className="table-wrap"><table><thead><tr><th>Date</th><th>Category</th><th>Note</th><th>Amount</th><th>Actions</th></tr></thead><tbody>{rows.map(row=><tr key={row.id}><td>{row.occurred_on}</td><td>{row.category}</td><td>{row.note||'—'}</td><td className={row.direction==='income'?'credit':'debit'}>{row.direction==='income'?'+':'−'}{money(row.amount_minor)}</td><td><button className="table-button" disabled={busy} onClick={()=>{setEditing(row.id);setForm({...row,amount:(row.amount_minor/100).toFixed(2)});}}>Edit</button><button className="table-button" disabled={busy} onClick={()=>void remove(row.id)}>Delete</button></td></tr>)}</tbody></table></div>}
    {rows&&rows.length>0&&<div className="pagination-actions"><p role="status">Showing {rows.length} {rows.length===1?"record":"records"}{next?" · more available":""}</p>{next&&<button className="secondary" disabled={loadingMore||busy} onClick={()=>void loadMore()}>{loadingMore?"Loading...":"Load more"}</button>}</div>}
  </section>;
}
