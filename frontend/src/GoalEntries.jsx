import {useEffect,useState} from 'react';
import {api} from './api.js';
import {money,parseMinor,localDate} from './money.js';

export default function GoalEntries({goal,version,onChanged}){
  const [rows,setRows]=useState(null),[direction,setDirection]=useState('add'),[amount,setAmount]=useState(''),[day,setDay]=useState(localDate),[note,setNote]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState('');
  useEffect(()=>{const c=new AbortController();api.goalEntries(goal.id,c.signal).then(data=>{if(!c.signal.aborted)setRows(data);}).catch(err=>{if(!c.signal.aborted)setError(err.message);});return()=>c.abort();},[goal.id,version]);
  async function save(event){event.preventDefault();setBusy(true);setError('');try{await api.addGoalEntry(goal.id,{direction,amount_minor:parseMinor(amount),recorded_on:day,note});setAmount('');setNote('');onChanged();}catch(err){setError(err.message);}finally{setBusy(false);}}
  return <section className="goal-entry-panel"><div className="panel-head"><h2>{goal.name} · Progress history</h2></div>{error&&<p className="error" role="alert">{error}</p>}
    <form className="goal-entry-form" onSubmit={save}><label>Action<select value={direction} onChange={e=>setDirection(e.target.value)}><option value="add">Add contribution</option><option value="withdraw">Record withdrawal</option></select></label><label>Amount (INR)<input required inputMode="decimal" value={amount} onChange={e=>setAmount(e.target.value)}/></label><label>Date<input required type="date" value={day} onChange={e=>setDay(e.target.value)}/></label><label>Note<input maxLength={180} value={note} onChange={e=>setNote(e.target.value)}/></label><button className="primary" disabled={busy}>Record</button></form>
    {!rows?<p role="status" className="empty">Loading entries...</p>:!rows.length?<p className="empty">No contributions recorded.</p>:<div className="goal-entry-list">{rows.map(row=><div key={row.id}><strong className={row.direction==='add'?'credit':'debit'}>{row.direction==='add'?'+':'−'}{money(row.amount_minor)}</strong><span>{row.recorded_on}{row.note?' · '+row.note:''}</span></div>)}</div>}
  </section>;
}
