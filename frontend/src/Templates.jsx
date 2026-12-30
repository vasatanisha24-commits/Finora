import {useEffect,useState} from 'react';
import {api} from './api.js';
import {categories,money,parseMinor,localDate} from './money.js';
import './templates.css';

const blank=()=>({name:'',direction:'expense',amount:'',category:'Food',note:''});
export default function Templates({start,end,onChanged}){
  const [rows,setRows]=useState(null),[revision,setRevision]=useState(0),[form,setForm]=useState(blank),[editing,setEditing]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState(''),[day,setDay]=useState(()=>{const today=localDate();return today>=start&&today<=end?today:start;});
  function refresh(){setRevision(n=>n+1);}
  useEffect(()=>{const c=new AbortController();api.templates(c.signal).then(data=>{if(!c.signal.aborted)setRows(data);}).catch(err=>{if(!c.signal.aborted)setError(err.message);});return()=>c.abort();},[revision]);
  function field(key,value){setForm(old=>({...old,[key]:value}));}
  function reset(){setEditing(null);setForm(blank());}
  async function save(event){
    event.preventDefault();setBusy(true);setError('');setNotice('');
    try{const data={name:form.name.trim(),direction:form.direction,amount_minor:parseMinor(form.amount),category:form.category,note:form.note};if(editing===null)await api.createTemplate(data);else await api.updateTemplate(editing,data);reset();refresh();}
    catch(err){setError(err.message);}finally{setBusy(false);}
  }
  async function apply(id){
    if(!day||day<start||day>end){setError('Choose a date inside the reporting month.');return;}
    setBusy(true);setError('');setNotice('');
    try{const result=await api.applyTemplate(id,day);setNotice(result.created?'Transaction recorded.':'Already recorded for this date. No duplicate added.');onChanged();}
    catch(err){setError(err.message);}finally{setBusy(false);}
  }
  async function remove(id){
    if(!window.confirm('Remove this reusable template? Recorded transactions are preserved.'))return;
    setBusy(true);setError('');setNotice('');
    try{await api.removeTemplate(id);if(editing===id)reset();refresh();}
    catch(err){setError(err.message);}finally{setBusy(false);}
  }
  return <section className="panel templates-panel" id="templates"><div className="panel-head"><h2>Transaction templates</h2>{editing!==null&&<button className="secondary" onClick={reset}>Cancel edit</button>}</div><p className="template-copy">Save frequently used transactions. Nothing is posted automatically; choose a date and apply a template when you want to record it.</p>
    {error&&<p className="error" role="alert">{error}</p>}{notice&&<p role="status" className="template-notice">{notice}</p>}
    <form className="template-form" onSubmit={save}><label>Template name<input required maxLength={80} value={form.name} onChange={e=>field('name',e.target.value)}/></label><label>Type<select value={form.direction} onChange={e=>{const direction=e.target.value;setForm(old=>({...old,direction,category:direction==='income'?'Salary':'Food'}));}}><option value="expense">Expense</option><option value="income">Income</option></select></label><label>Amount (INR)<input required inputMode="decimal" value={form.amount} onChange={e=>field('amount',e.target.value)}/></label><label>Category<select value={form.category} onChange={e=>field('category',e.target.value)}>{categories.map(c=><option key={c}>{c}</option>)}</select></label><label>Note<input maxLength={180} value={form.note} onChange={e=>field('note',e.target.value)}/></label><button className="primary" disabled={busy}>{editing===null?'Save template':'Update template'}</button></form>
    {rows&&rows.length>0&&<label className="template-date">Apply to date<input type="date" required min={start} max={end} value={day} onChange={e=>setDay(e.target.value)}/></label>}
    {!rows?<p className="empty" role="status">Loading templates...</p>:!rows.length?<p className="empty">No templates saved.</p>:<div className="template-grid">{rows.map(row=><article className="template-card" key={row.id}><h3>{row.name}</h3><strong className={row.direction==='income'?'credit':'debit'}>{money(row.amount_minor)}</strong><p>{row.direction} · {row.category}</p><div><button className="primary" disabled={busy} onClick={()=>void apply(row.id)}>Apply</button><button className="table-button" onClick={()=>{setEditing(row.id);setForm({name:row.name,direction:row.direction,amount:(row.amount_minor/100).toFixed(2),category:row.category,note:row.note});}}>Edit</button><button className="table-button" disabled={busy} onClick={()=>void remove(row.id)}>Remove</button></div></article>)}</div>}
  </section>;
}
