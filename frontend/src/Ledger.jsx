import './search.css';
import {useEffect,useState} from 'react';
import {api} from './api.js';
import {categories,money,parseMinor,localDate} from './money.js';

function initial(start,end){
  const today=localDate();
  return {direction:'expense',amount:'',category:'Food',occurred_on:today>=start&&today<=end?today:start,note:''};
}
export default function Ledger({start,end,revision,onChanged}){
  const [rows,setRows]=useState(null),[form,setForm]=useState(()=>initial(start,end)),[editing,setEditing]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const [query,setQuery]=useState(''),[directionFilter,setDirectionFilter]=useState(''),[categoryFilter,setCategoryFilter]=useState('');
  useEffect(()=>{
    const c=new AbortController();
    api.list(start,end,c.signal,{q:query,direction:directionFilter,category:categoryFilter}).then(value=>{if(!c.signal.aborted)setRows(value);}).catch(err=>{if(!c.signal.aborted)setError(err.message);});
    return ()=>c.abort();
  },[start,end,revision,query,directionFilter,categoryFilter]);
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
    <div className="panel-head ledger-head"><h2>Latest 100 transactions</h2></div>
    <div className="ledger-filters"><label>Search<input type="search" maxLength={80} value={query} onChange={e=>setQuery(e.target.value)} placeholder="Note or category"/></label>
      <label>Direction<select value={directionFilter} onChange={e=>setDirectionFilter(e.target.value)}><option value="">All</option><option value="income">Income</option><option value="expense">Expense</option></select></label>
      <label>Category<select value={categoryFilter} onChange={e=>setCategoryFilter(e.target.value)}><option value="">All categories</option>{categories.map(c=><option key={c}>{c}</option>)}</select></label></div>
    {!rows?<p className="empty" role="status">Loading ledger...</p>:rows.length===0?<p className="empty">Your ledger is empty for this month.</p>:<div className="table-wrap"><table><thead><tr><th>Date</th><th>Category</th><th>Note</th><th>Amount</th><th>Actions</th></tr></thead><tbody>{rows.map(row=><tr key={row.id}><td>{row.occurred_on}</td><td>{row.category}</td><td>{row.note||'—'}</td><td className={row.direction==='income'?'credit':'debit'}>{row.direction==='income'?'+':'−'}{money(row.amount_minor)}</td><td><button className="table-button" disabled={busy} onClick={()=>{setEditing(row.id);setForm({...row,amount:(row.amount_minor/100).toFixed(2)});}}>Edit</button><button className="table-button" disabled={busy} onClick={()=>void remove(row.id)}>Delete</button></td></tr>)}</tbody></table></div>}
  </section>;
}
