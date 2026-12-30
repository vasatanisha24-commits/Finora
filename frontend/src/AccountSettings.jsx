import {useState} from 'react';
import {api} from './api.js';
import './account-settings.css';

export default function AccountSettings({user,onProfileChanged,onSessionEnded}){
  const [name,setName]=useState(user.display_name),[current,setCurrent]=useState(''),[next,setNext]=useState(''),[confirm,setConfirm]=useState('');
  const [sessions,setSessions]=useState(null),[busy,setBusy]=useState(''),[notice,setNotice]=useState(''),[error,setError]=useState('');
  async function perform(id,operation){
    setBusy(id);setError('');setNotice('');
    try{await operation();}catch(err){setError(err.message);}finally{setBusy('');}
  }
  function save(event){
    event.preventDefault();
    void perform('profile',async()=>{const updated=await api.updateProfile({display_name:name.trim()});onProfileChanged(updated);setName(updated.display_name);setNotice('Profile updated.');});
  }
  function password(event){
    event.preventDefault();
    if(next!==confirm){setError('New passwords do not match.');return;}
    void perform('password',async()=>{await api.changePassword({current_password:current,new_password:next});setCurrent('');setNext('');setConfirm('');onSessionEnded();});
  }
  function loadSessions(){void perform('sessions',async()=>{const result=await api.sessions();setSessions(result.active_sessions);});}
  function revoke(){void perform('sessions',async()=>{const result=await api.revokeOtherSessions();setSessions(1);setNotice(result.revoked+' other sessions revoked.');});}
  return <section className="panel account-settings" id="settings">
    <div className="panel-head"><div><h2>Account & privacy</h2><p>Manage your identity and signed-in sessions.</p></div><span className="account-handle">@{user.username}</span></div>
    {notice&&<p role="status" className="settings-notice">{notice}</p>}{error&&<p role="alert" className="error">{error}</p>}
    <div className="settings-grid">
      <form className="settings-card" onSubmit={save}><h3>Profile</h3><label>Display name<input autoComplete="name" required maxLength={80} value={name} onChange={e=>setName(e.target.value)}/></label><button className="primary" disabled={!!busy}>Save profile</button></form>
      <form className="settings-card" onSubmit={password}><h3>Change password</h3><label>Current password<input type="password" required maxLength={128} autoComplete="current-password" value={current} onChange={e=>setCurrent(e.target.value)}/></label><label>New password<input type="password" required minLength={12} maxLength={128} autoComplete="new-password" value={next} onChange={e=>setNext(e.target.value)}/></label><label>Confirm new password<input type="password" required minLength={12} maxLength={128} autoComplete="new-password" value={confirm} onChange={e=>setConfirm(e.target.value)}/></label><small>Changing your password signs out every device, including this one.</small><button className="primary" disabled={!!busy}>Change password</button></form>
      <div className="settings-card"><h3>Active sessions</h3><strong className="settings-number">{sessions===null?'—':sessions}</strong><p>Includes the device you are using now.</p><button className="secondary" disabled={!!busy} onClick={loadSessions}>Refresh sessions</button><button className="secondary" disabled={!!busy} onClick={revoke}>Sign out other devices</button></div>
      <div className="settings-card"><h3>Data export</h3><p>Download your full personal ledger as JSON. The file contains private financial records; store it securely.</p><button className="secondary" disabled={!!busy} onClick={()=>void perform('export',async()=>{await api.downloadAccount();setNotice('Account export prepared.');})}>Download account JSON</button></div>
    </div>
  </section>;
}
