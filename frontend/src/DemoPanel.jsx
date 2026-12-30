import {useState} from 'react';
import {api} from './api.js';

export default function DemoPanel({month,onChanged}){
  const [confirm,setConfirm]=useState(false),[busy,setBusy]=useState(false),[message,setMessage]=useState(''),[error,setError]=useState('');
  async function seed(){
    setBusy(true);setError('');setMessage('');
    try{const result=await api.seedDemo(month);setMessage('Added '+result.transactions+' fictional transactions and '+result.budgets+' sample budgets.');setConfirm(false);onChanged();}
    catch(err){setError(err.message);}
    finally{setBusy(false);}
  }
  return <section className="panel import-panel"><div className="panel-head"><div><h2>Explore with sample data</h2><p>Load a realistic fictional ledger for {month}. Only an empty month can be populated.</p></div><button className="secondary" disabled={busy} onClick={()=>setConfirm(value=>!value)}>{confirm?'Cancel':'Try sample month'}</button></div>{confirm&&<div><p className="import-helper">This will add sample records to your own ledger, not a separate account. Use a demonstration account rather than your real financial workspace.</p><button className="primary" disabled={busy} onClick={()=>void seed()}>Add fictional month</button></div>}{message&&<p role="status" className="settings-notice">{message}</p>}{error&&<p role="alert" className="error">{error}</p>}</section>;
}
