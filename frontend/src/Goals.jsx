import GoalEntries from './GoalEntries.jsx';
import {useEffect,useState} from 'react';
import {api} from './api.js';
import {money,parseMinor} from './money.js';
import './goals.css';

const blank=()=>({name:'',amount:'',due_on:''});
export default function Goals(){
  const [rows,setRows]=useState(null),[version,setVersion]=useState(0),[form,setForm]=useState(blank),[editing,setEditing]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const [selected,setSelected]=useState(null);
  const current=(rows??[]).find(row=>row.id===selected);
  function refresh(){setVersion(n=>n+1);}
  useEffect(()=>{const c=new AbortController();api.goals(c.signal).then(data=>{if(!c.signal.aborted)setRows(data);}).catch(err=>{if(!c.signal.aborted)setError(err.message);});return()=>c.abort();},[version]);
  function field(key,value){setForm(old=>({...old,[key]:value}));}
  function reset(){setEditing(null);setForm(blank());}
  async function save(event){
    event.preventDefault();setBusy(true);setError('');
    try{const data={name:form.name.trim(),target_minor:parseMinor(form.amount),due_on:form.due_on||null};if(editing===null)await api.createGoal(data);else await api.updateGoal(editing,data);reset();refresh();}
    catch(err){setError(err.message);}finally{setBusy(false);}
  }
  async function remove(id){
    if(!window.confirm('Remove this goal and its tracking history? Ledger transactions will not be changed.'))return;
    setBusy(true);setError('');
    try{await api.removeGoal(id);if(editing===id)reset();refresh();}catch(err){setError(err.message);}finally{setBusy(false);}
  }
  return <section className="panel goals-panel" id="goals"><div className="panel-head"><h2>Savings goals</h2>{editing!==null&&<button className="secondary" onClick={reset}>Cancel edit</button>}</div>
    <p className="goal-copy">Set your own savings targets. Tracked contributions do not move money or modify your ledger.</p>
    {error&&<p role="alert" className="error">{error}</p>}
    <form className="goal-form" onSubmit={save}><label>Goal name<input required maxLength={80} value={form.name} onChange={e=>field('name',e.target.value)}/></label><label>Target (INR)<input required inputMode="decimal" value={form.amount} onChange={e=>field('amount',e.target.value)} placeholder="0.00"/></label><label>Target date (optional)<input type="date" value={form.due_on} onChange={e=>field('due_on',e.target.value)}/></label><button className="primary" disabled={busy}>{editing===null?'Create goal':'Save goal'}</button></form>
    {!rows?<p className="empty" role="status">Loading goals...</p>:!rows.length?<p className="empty">No goals created yet.</p>:<div className="goal-grid">{rows.map(row=>{
      const percent=row.tracked_minor/row.target_minor*100;
      return <article className="goal-card" key={row.id}><div className="panel-head"><h3>{row.name}</h3><strong>{Math.round(percent)}%</strong></div><h4>{money(row.tracked_minor)}</h4><p>Target {money(row.target_minor)}{row.due_on?' · By '+row.due_on:''}</p><div className="meter" aria-label={Math.round(percent)+' percent of target tracked'}><i style={{width:Math.min(100,percent)+'%'}}/></div>
        <div className="goal-actions"><button className="secondary" onClick={()=>setSelected(row.id)}>Track progress</button><button className="table-button" onClick={()=>{setEditing(row.id);setForm({name:row.name,amount:(row.target_minor/100).toFixed(2),due_on:row.due_on||''});}}>Edit</button><button className="table-button" disabled={busy} onClick={()=>void remove(row.id)}>Remove</button></div></article>;
    })}</div>}
    {current&&<GoalEntries key={current.id} goal={current} version={version} onChanged={refresh}/>}
  </section>;
}
