import {useEffect,useState} from 'react';
import {api} from './api.js';
import {expenseCategories,money,parseMinor} from './money.js';

export default function Budgets({month,revision,onChanged}){
  const [rows,setRows]=useState(null),[category,setCategory]=useState('Food'),[amount,setAmount]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState('');
  useEffect(()=>{
    const c=new AbortController();
    api.budgets(month,c.signal).then(data=>{if(!c.signal.aborted)setRows(data);}).catch(err=>{if(!c.signal.aborted)setError(err.message);});
    return ()=>c.abort();
  },[month,revision]);
  async function save(event){event.preventDefault();setBusy(true);setError('');try{await api.setBudget(month,category,parseMinor(amount));setAmount('');onChanged();}catch(err){setError(err.message);}finally{setBusy(false);}}
  async function remove(name){if(!window.confirm('Remove this budget target?'))return;setBusy(true);setError('');try{await api.removeBudget(month,name);onChanged();}catch(err){setError(err.message);}finally{setBusy(false);}}
  return <section className="panel budgets" id="budgets"><div className="panel-head"><h2>Monthly budgets</h2></div><p className="budget-copy">Set your own category targets and compare them with recorded expenses.</p>
    {error&&<p role="alert" className="error">{error}</p>}
    <form className="budget-form" onSubmit={save}><label>Category<select value={category} onChange={event=>setCategory(event.target.value)}>{expenseCategories.map(c=><option key={c}>{c}</option>)}</select></label>
      <label>Monthly target (INR)<input required inputMode="decimal" value={amount} onChange={event=>setAmount(event.target.value)} placeholder="0.00"/></label><button className="primary" disabled={busy}>Save target</button></form>
    {!rows?<p className="empty" role="status">Loading budgets...</p>:rows.length===0?<p className="empty">No budget targets set for this month.</p>:<div className="budget-list">{rows.map(row=>{
      const percent=row.spent_minor/row.amount_minor*100;
      return <article className="budget-card" key={row.category}><div className="panel-head"><strong>{row.category}</strong><span className={percent>100?'debit':'credit'}>{Math.round(percent)}%</span></div>
        <p>{money(row.spent_minor)} of {money(row.amount_minor)}</p><div className={'meter '+(percent>100?'over':'')} aria-label={Math.round(percent)+' percent of target used'}><i style={{width:Math.min(percent,100)+'%'}}/></div>
        <div className="budget-actions"><button className="table-button" disabled={busy} onClick={()=>{setCategory(row.category);setAmount((row.amount_minor/100).toFixed(2));}}>Edit target</button><button className="table-button" disabled={busy} onClick={()=>void remove(row.category)}>Remove</button></div></article>;
    })}</div>}
  </section>;
}
