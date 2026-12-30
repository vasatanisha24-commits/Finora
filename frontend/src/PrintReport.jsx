import {money} from './money.js';
import './print-report.css';

export default function PrintReport({report}){
  return <section className="print-report" aria-label="Printable monthly report">
    <header><div><strong className="print-brand">Finora</strong><h1>Monthly cash-flow report</h1></div><span>{report.month}</span></header>
    <p>{report.start} – {report.end} · INR</p>
    <div className="print-metrics"><div><span>Income</span><strong>{money(report.income_minor)}</strong></div><div><span>Expenses</span><strong>{money(report.expense_minor)}</strong></div><div><span>Net cash flow</span><strong>{money(report.net_minor)}</strong></div></div>
    <h2>Spending categories</h2>
    {report.categories.length===0?<p>No expenses recorded.</p>:<table><thead><tr><th>Category</th><th>Recorded expenses</th></tr></thead><tbody>{report.categories.map(row=><tr key={row.category}><td>{row.category}</td><td>{money(row.amount_minor)}</td></tr>)}</tbody></table>}
    <h2>Daily activity</h2>
    {report.daily.length===0?<p>No transactions recorded.</p>:<table><thead><tr><th>Date</th><th>Income</th><th>Expenses</th></tr></thead><tbody>{report.daily.map(row=><tr key={row.occurred_on}><td>{row.occurred_on}</td><td>{money(row.income_minor)}</td><td>{money(row.expense_minor)}</td></tr>)}</tbody></table>}
    <footer>Based on recorded entries for the selected period. This summary may contain private financial information.</footer>
  </section>;
}
