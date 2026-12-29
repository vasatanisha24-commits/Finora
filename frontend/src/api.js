const BASE = (import.meta.env.VITE_FINORA_API_URL || 'http://127.0.0.1:8002').replace(/\/+$/, '');

async function request(path, options={}) {
  let response;
  try { response = await fetch(BASE + path, {...options, headers:{'Content-Type':'application/json',...options.headers}}); }
  catch (error) { if (error.name === 'AbortError') throw error; throw new Error('Cannot connect to the local Finora API.'); }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data?.detail;
    throw new Error(Array.isArray(detail) ? detail.map(item => item.msg).join(', ') : detail || 'Request failed');
  }
  return data;
}
export const api = {
  report:(month,signal) => request('/api/reports/'+month,{signal}),
  list:(start,end,signal) => request('/api/transactions/?'+new URLSearchParams({start,end,limit:'100'}),{signal}),
  create:data => request('/api/transactions/',{method:'POST',body:JSON.stringify(data)}),
  update:(id,data) => request('/api/transactions/'+id,{method:'PUT',body:JSON.stringify(data)}),
  remove:id => request('/api/transactions/'+id,{method:'DELETE'}),
  budgets:(month,signal) => request('/api/budgets/'+month,{signal}),
  setBudget:(month,category,amount) => request('/api/budgets/'+month+'/'+encodeURIComponent(category),{method:'PUT',body:JSON.stringify({amount_minor:amount})}),
  removeBudget:(month,category) => request('/api/budgets/'+month+'/'+encodeURIComponent(category),{method:'DELETE'}),
  exportUrl:month => BASE+'/api/export/'+month+'.csv'
};
