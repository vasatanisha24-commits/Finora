import {useState} from 'react';
import {api} from './api.js';
import {money} from './money.js';
import './import-panel.css';

export default function ImportPanel({onChanged}){
  const [filename,setFilename]=useState(''),[text,setText]=useState(''),[preview,setPreview]=useState(null);
  const [busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
  async function choose(event){
    const file=event.target.files?.[0];event.target.value='';setPreview(null);setText('');setError('');setNotice('');setFilename(file?.name||'');
    if(!file)return;
    if(file.size>128*1024){setError('Choose a CSV of at most 128 KiB.');return;}
    setBusy(true);
    try{const data=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());setText(data);setPreview(await api.previewImport(data));}
    catch(err){setError(err instanceof TypeError?'CSV must be valid UTF-8.':err.message);}
    finally{setBusy(false);}
  }
  async function commit(){
    if(!preview)return;
    setBusy(true);setError('');setNotice('');
    try{const result=await api.commitImport(text,preview.digest);setNotice(result.already_imported?'This exact batch was previously imported. No new records added.':result.imported_count+' transactions imported.');setPreview(null);setText('');onChanged();}
    catch(err){setError(err.message);}
    finally{setBusy(false);}
  }
  return <section className="panel import-panel" id="import">
    <div className="panel-head"><div><h2>Import transactions</h2><p>Preview and confirm a CSV batch before adding it to your ledger.</p></div><a className="secondary" href="data:text/csv;charset=utf-8,date%2Cdirection%2Ccategory%2Camount_inr%2Cnote%0A" download="finora-import-template.csv">Download template</a></div>
    <label className="import-file">Choose UTF-8 CSV<input type="file" accept=".csv,text/csv" disabled={busy} onChange={event=>void choose(event)}/></label>
    <p className="import-helper">Up to 200 records; date, direction, category, amount_inr, note. Use exactly the template column order. Amounts are positive INR values.</p>
    {busy&&<p role="status">Working...</p>}{error&&<p className="error" role="alert">{error}</p>}{notice&&<p role="status" className="settings-notice">{notice}</p>}
    {preview&&<><p><strong>{filename}</strong> · {preview.count} valid records</p><div className="import-totals"><span>Income <strong>{money(preview.income_minor)}</strong></span><span>Expenses <strong>{money(preview.expense_minor)}</strong></span></div><div className="table-scroll import-scroll"><table><thead><tr><th>Date</th><th>Direction</th><th>Category</th><th>Amount</th><th>Note</th></tr></thead><tbody>{preview.rows.map((row,index)=><tr key={index}><td>{row.occurred_on}</td><td>{row.direction}</td><td>{row.category}</td><td>{money(row.amount_minor)}</td><td>{row.note}</td></tr>)}</tbody></table></div><p className="import-helper">Exact repeated batches are blocked, but changed files or overlapping records may create duplicates. Confirm only after reviewing every row.</p><button className="primary" disabled={busy} onClick={()=>void commit()}>Confirm import of {preview.count} records</button></>}
  </section>;
}
