import './scene.css';
import {money} from './money.js';
export default function CashflowScene({income,expense}){
  const max=Math.max(1,income,expense);
  const left=income===0?0:Math.max(8,Math.round(income/max*124));
  const right=expense===0?0:Math.max(8,Math.round(expense/max*124));
  return <div className="cashflow-scene" role="img" aria-label={'Monthly income '+money(income)+', expenses '+money(expense)}>
    <div className="scene-grid" aria-hidden="true"/>
    <div className="scene-pillar income-pillar" data-empty={left===0} style={{'--pillar-height':left+'px'}} aria-hidden="true"><i/><b/></div>
    <div className="scene-pillar expense-pillar" data-empty={right===0} style={{'--pillar-height':right+'px'}} aria-hidden="true"><i/><b/></div>
    <div className="scene-labels" aria-hidden="true"><span><i/>Income</span><span><i/>Expenses</span></div>
  </div>;
}
