import {useEffect,useState} from 'react';
import {api,setAccessToken,onUnauthorized} from './api.js';
import App from './App.jsx';
import './auth.css';

export default function AuthGate(){
  const [user,setUser]=useState(null),[mode,setMode]=useState('login'),[username,setUsername]=useState(''),[displayName,setDisplayName]=useState(''),[password,setPassword]=useState(''),[visible,setVisible]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState('');
  useEffect(()=>onUnauthorized(()=>{setUser(null);setPassword('');setError('Your session ended. Sign in again.');}),[]);
  async function submit(event){
    event.preventDefault();setBusy(true);setError('');
    try{
      const credentials={username:username.trim().toLowerCase(),password};
      if(mode==='register')await api.register({...credentials,display_name:displayName.trim()});
      const session=await api.login(credentials);
      setAccessToken(session.access_token);
      const profile=await api.profile();
      setUser(profile);setPassword('');
    }catch(err){setAccessToken(null);setError(err.message);}
    finally{setBusy(false);}
  }
  async function logout(){
    try{await api.logout();setError('');}
    catch{setError('Signed out on this device. If the server was unreachable, the session will expire automatically.');}
    finally{setAccessToken(null);setPassword('');setUser(null);}
  }
  function passwordChanged(){setAccessToken(null);setUser(null);setPassword('');setError('Password changed. Sign in again.');}
  if(user)return <App user={user} onLogout={logout} onProfileChanged={setUser} onSessionEnded={passwordChanged}/>;
  return <main className="finora-auth"><section className="auth-art" aria-hidden="true"><div className="auth-grid"/><div className="auth-orbit"/><div className="auth-cards"><div className="auth-card-plane plane-back"/><div className="auth-card-plane plane-mid"/><div className="auth-card-plane plane-front"><span className="auth-card-mark">F</span><div className="auth-card-lines"><i/><i/><i/></div></div></div><div className="auth-art-copy"><h2>Make every record count.</h2><p>A dedicated workspace for your personal ledger.</p></div></section>
    <section className="auth-entry"><div className="auth-form-wrap"><div className="brand"><span className="brand-mark">F</span>Finora</div><h1>{mode==='register'?'Create your workspace':'Welcome back'}</h1><p>{mode==='register'?'Create a local account to start tracking your finances.':'Sign in to your private local ledger.'}</p>
      {error&&<p className="error" role="alert">{error}</p>}
      <form className="auth-form" onSubmit={submit}>
        {mode==='register'&&<label>Display name<input required maxLength={80} value={displayName} onChange={e=>setDisplayName(e.target.value)} autoComplete="name"/></label>}
        <label>Username<input required minLength={3} maxLength={40} value={username} onChange={e=>setUsername(e.target.value)} autoComplete="username" placeholder="your-username"/></label>
        <label>Password<div className="auth-password-row"><input required type={visible?'text':'password'} minLength={mode==='register'?12:1} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)} autoComplete={mode==='register'?'new-password':'current-password'}/><button type="button" className="secondary" onClick={()=>setVisible(v=>!v)} aria-label={visible?'Hide password':'Show password'}>{visible?'Hide':'Show'}</button></div>{mode==='register'&&<small>Use 12 or more characters.</small>}</label>
        <button className="primary auth-submit" disabled={busy}>{busy?'Please wait...':mode==='register'?'Create account':'Sign in'}</button>
      </form>
      <div className="auth-switch"><span>{mode==='register'?'Already registered?':'New to Finora?'}</span><button className="table-button" disabled={busy} onClick={()=>{setMode(m=>m==='register'?'login':'register');setError('');setPassword('');}}>{mode==='register'?'Sign in':'Create account'}</button></div>
    </div></section>
  </main>;
}
