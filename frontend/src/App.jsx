import './accessibility.css';
import PrintReport from './PrintReport.jsx';
import DemoPanel from './DemoPanel.jsx';
import ImportPanel from './ImportPanel.jsx';
import AccountSettings from './AccountSettings.jsx';
import Templates from './Templates.jsx';
import Trends from './Trends.jsx';
import Goals from './Goals.jsx';
import Comparison from './Comparison.jsx';
import CashflowScene from './CashflowScene.jsx';
import Budgets from './Budgets.jsx';
import './budgets.css';
import Ledger from './Ledger.jsx';
import './ledger.css';
import {useEffect,useState} from 'react';
import {api} from './api.js';
import {money,localDate} from './money.js';

function Summary({report}) {
  const stats=[['Income',report.income_minor,'income'],['Expenses',report.expense_minor,'expense'],['Net cash flow',report.net_minor,'net']];
  const maximum=Math.max(1,...report.daily.flatMap(day=>[day.income_minor,day.expense_minor]));
  return <>
    <section className="hero">
      <div><p className="overline">Monthly cash flow</p><h2>{money(report.net_minor)}</h2><p>Recorded income less recorded expenses for {report.month}.</p></div>
      <CashflowScene income={report.income_minor} expense={report.expense_minor}/>
    </section>
    <div className="metric-grid">{stats.map(([label,value,style])=><article className={'metric '+style} key={label}><span>{label}</span><strong>{money(value)}</strong></article>)}</div>
    <div className="analytics-grid">
      <section className="panel"><div className="panel-head"><h2>Daily activity</h2><div className="legend"><span className="income-dot"/>Income <span className="expense-dot"/>Expense</div></div>
        {report.daily.length===0?<p className="empty">No transactions in this month yet.</p>:<div className="daily-chart">{report.daily.map(day=><div className="daily-col" key={day.occurred_on} title={day.occurred_on+': income '+money(day.income_minor)+', expenses '+money(day.expense_minor)}>
          <div className="daily-pair"><i style={{height:(day.income_minor/maximum*100)+'%'}}/><i style={{height:(day.expense_minor/maximum*100)+'%'}}/></div><small>{day.occurred_on.slice(-2)}</small></div>)}</div>}
      </section>
      <section className="panel"><div className="panel-head"><h2>Spending categories</h2></div>
        {report.categories.length===0?<p className="empty">No expenses recorded.</p>:<div className="category-list">{report.categories.map(row=><div key={row.category}><div><span>{row.category}</span><strong>{money(row.amount_minor)}</strong></div><div className="meter"><i style={{width:row.amount_minor/Math.max(1,report.expense_minor)*100+'%'}}/></div></div>)}</div>}
      </section>
    </div>
  </>;
}

export default function App({user,onLogout,onProfileChanged,onSessionEnded}){
  const [month,setMonth]=useState(localDate().slice(0,7));
  const [revision,setRevision]=useState(0);
  const [snapshot,setSnapshot]=useState(null);
  const [error,setError]=useState('');
  useEffect(()=>{
    const c=new AbortController();
    api.report(month,c.signal).then(value=>{if(!c.signal.aborted){setSnapshot(value);setError('');}})
      .catch(err=>{if(!c.signal.aborted)setError(err.message);});
    return ()=>c.abort();
  },[month,revision]);
  const report=snapshot?.month===month?snapshot:null;
  function refresh(){setRevision(n=>n+1);}
  async function exportReport(){try{await api.downloadCsv(month);}catch(err){setError(err.message);}}
  return <main className="finora-frame">
    <a className="skip-link" href="#overview">Skip to workspace</a>
    <aside className="sidebar"><a className="brand" href="#overview"><span className="brand-mark">F</span>Finora</a><nav aria-label="Workspace navigation"><a href="#overview">Overview</a><a href="#ledger">Transactions</a><a href="#budgets">Budgets</a><a href="#goals">Goals</a><a href="#templates">Templates</a><a href="#import">Import</a><a href="#settings">Account</a></nav><p className="local-label">Local workspace</p></aside>
    <section className="workspace" id="overview" tabIndex={-1}><header className="workspace-head"><div><p className="breadcrumb">Workspace / Overview</p><h1>Financial overview</h1><p>Understand your income, expenses and monthly cash flow.</p></div>
      <div className="actions"><span className="account-display">{user.display_name}</span><button className="secondary" onClick={()=>void onLogout()}>Sign out</button><label className="month-label">Reporting month<input type="month" value={month} onChange={event=>{if(event.target.value){setError('');setMonth(event.target.value);}}}/></label><button className="secondary" onClick={refresh}>Refresh</button><button className="secondary" onClick={()=>void exportReport()}>Export CSV</button><button className="secondary" disabled={!report} onClick={()=>window.print()}>Print report</button></div></header>
      {error&&<p className="error" role="alert">{error}</p>}
      {!report&&!error&&<p className="empty" role="status">Loading monthly report...</p>}
      {report&&<PrintReport report={report}/>}
      {report&&<Summary report={report}/>}
      {report&&<Comparison key={month} month={month} revision={revision}/>}
      {report&&<Trends key={month} month={month} revision={revision}/>}
      {report&&<Ledger key={month} start={report.start} end={report.end} revision={revision} onChanged={refresh}/>}
      {report&&<Budgets key={month} month={month} revision={revision} onChanged={refresh}/>}
      {report&&<Goals/>}
      {report&&<Templates key={month} start={report.start} end={report.end} onChanged={refresh}/>} 
      <DemoPanel key={month} month={month} onChanged={refresh}/>
      <ImportPanel onChanged={refresh}/>
      <AccountSettings user={user} onProfileChanged={onProfileChanged} onSessionEnded={onSessionEnded}/> 
    </section>
  </main>;
}
