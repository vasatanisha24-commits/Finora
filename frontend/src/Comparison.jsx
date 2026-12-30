import {useEffect,useState} from 'react';
import {api} from './api.js';
import {money} from './money.js';
import './comparison.css';

export default function Comparison({month,revision}){
  const [data,setData]=useState(null),[error,setError]=useState('');
  useEffect(()=>{const c=new AbortController();api.comparison(month,c.signal).then(value=>{if(!c.signal.aborted){setData(value);setError('');}}).catch(err=>{if(!c.signal.aborted)setError(err.message);});return()=>c.abort();},[month,revision]);
  if(error)return <p role="alert" className="error">{error}</p>;
  if(!data||data.current_month!==month)return <p className="empty" role="status">Loading month comparison...</p>;
  const metrics=[['Income','income_minor'],['Expenses','expense_minor'],['Net cash flow','net_minor']];
  return <section className="panel comparison-panel"><div className="panel-head"><h2>Month over month</h2><span className="comparison-period">{data.current_month} versus {data.previous_month}</span></div>
    <div className="comparison-grid">{metrics.map(([label,key])=><article key={key}><span>{label}</span><strong>{data.delta[key]>0?'+':''}{money(data.delta[key])}</strong><div><small>Previous {money(data.previous[key])}</small><small>Current {money(data.current[key])}</small></div></article>)}</div>
    <p className="comparison-note">Changes compare recorded transactions, not forecasts or recommendations.</p>
  </section>;
}
