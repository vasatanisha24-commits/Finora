import './demo-notice.css';

if(import.meta.env.VITE_PUBLIC_DEMO==='true'){
  const notice=document.createElement('aside');
  notice.className='hosted-demo-notice';
  notice.setAttribute('aria-label','Public demonstration');
  const tag=document.createElement('strong');tag.textContent='PUBLIC DEMO';
  const copy=document.createElement('span');copy.textContent='Use fictional financial data and a unique demo password. Accounts and ledger records may reset when the free service restarts.';
  notice.append(tag,copy);
  document.body.prepend(notice);
}
