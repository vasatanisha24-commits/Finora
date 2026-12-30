import {useEffect,useState} from 'react';
import {api} from './api.js';
import {money} from './money.js';
import './trends.css';

export default function Trends({month,revision}){
  const [windowSize,setWindowSize]=useState(6),[data,setData]=useState(null),[error,setError]=useState('');
  useEffect(()=>{const c=new AbortController();api.trend(month,windowSize,c.signal).then(value=>{if(!c.signal.aborted){setData(value);setError('');}}).catch(err=>{if(!c.signal.aborted)setError(err.message);});return()=>c.abort();},[month,windowSize,revision]);
  const rows=data?.end_month===month&&data.months.length===windowSize?data.months:null;
  const maximum=Math.max(1,...(rows??[]).flatMap(r=>[r.income_minor,r.expense_minor]));
  return <section className="panel trend-panel"><div className="panel-head"><h2>Historical cash flow</h2><label className="trend-window">Period<select value={windowSize} onChange={e=>setWindowSize(Number(e.target.value))}><option value={3}>3 months</option><option value={6}>6 months</option><option value={12}>12 months</option></select></label></div>
    <div className="legend"><span className="income-dot"/>Income <span className="expense-dot"/>Expense</div>
    {error&&<p role="alert" className="error">{error}</p>}
    {!rows&&!error&&<p role="status" className="empty">Loading historical records...</p>}
    {rows&&<div className="trend-chart">{rows.map(row=><div className="trend-column" key={row.month}><div className="trend-bars" role="img" aria-label={row.month+', income '+money(row.income_minor)+', expenses '+money(row.expense_minor)+', '+row.transaction_count+' recorded transactions'} title={money(row.income_minor)+' income / '+money(row.expense_minor)+' expenses'}><i style={{height:row.income_minor/maximum*100+'%'}}/><i style={{height:row.expense_minor/maximum*100+'%'}}/></div><strong>{row.month.slice(2)}</strong><small>{row.transaction_count?row.transaction_count+' records':'No records'}</small></div>)}</div>}
    <p className="trend-note">Months without entries are shown as no records, not projected activity.</p>
  </section>;
}
