const BASE=(import.meta.env.VITE_FINORA_API_URL||'http://127.0.0.1:8002').replace(/\/+$/,'');
let token=null,listener=null;

export function setAccessToken(value){token=value||null;}
export function onUnauthorized(callback){listener=callback;return()=>{if(listener===callback)listener=null;};}

async function raw(path,options={}){
  const sent=token;
  let res;
  try{res=await fetch(BASE+path,{...options,headers:{'Content-Type':'application/json',...(sent?{Authorization:'Bearer '+sent}:{}),...options.headers}});}
  catch(err){if(err.name==='AbortError')throw err;throw new Error('Cannot connect to Finora.');}
  if(!res.ok){
    if(res.status===401&&sent&&sent===token){token=null;listener?.();}
    const data=await res.json().catch(()=>null),detail=data?.detail;
    throw new Error(Array.isArray(detail)?detail.map(item=>item.msg).join(', '):detail||'Request failed');
  }
  return res;
}
async function request(path,options={}){
  const res=await raw(path,options);
  return res.status===204?null:res.json();
}
export const api={
  transactionPage:(start,end,signal,filters={},cursor=null)=>request('/api/transactions/page?'+new URLSearchParams({start,end,limit:'50',...(filters.q?{q:filters.q}:{}),...(filters.direction?{direction:filters.direction}:{}),...(filters.category?{category:filters.category}:{}),...(cursor||{})}),{signal}),
  seedDemo:month=>request('/api/demo/'+encodeURIComponent(month),{method:'POST'}),
  previewImport:text=>request('/api/import/preview',{method:'POST',body:JSON.stringify({text})}),
  commitImport:(text,digest)=>request('/api/import/commit',{method:'POST',body:JSON.stringify({text,digest})}),
  downloadAccount:async()=>{
    const res=await raw('/api/account/export');
    const url=URL.createObjectURL(await res.blob());
    const link=document.createElement('a');link.href=url;link.download='finora-account.json';document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  },
  updateProfile:data=>request('/api/account/profile',{method:'PUT',body:JSON.stringify(data)}),
  changePassword:data=>request('/api/account/password',{method:'POST',body:JSON.stringify(data)}),
  sessions:()=>request('/api/account/sessions'),
  revokeOtherSessions:()=>request('/api/account/sessions/revoke-others',{method:'POST'}),
  templates:signal=>request('/api/templates/',{signal}),
  createTemplate:data=>request('/api/templates/',{method:'POST',body:JSON.stringify(data)}),
  updateTemplate:(id,data)=>request('/api/templates/'+id,{method:'PUT',body:JSON.stringify(data)}),
  removeTemplate:id=>request('/api/templates/'+id,{method:'DELETE'}),
  applyTemplate:(id,day)=>request('/api/templates/'+id+'/apply',{method:'POST',body:JSON.stringify({occurred_on:day})}),
  trend:(month,months,signal)=>request('/api/reports/'+month+'/trend?months='+months,{signal}),
  goalEntries:(id,signal)=>request('/api/goals/'+id+'/entries',{signal}),
  addGoalEntry:(id,data)=>request('/api/goals/'+id+'/entries',{method:'POST',body:JSON.stringify(data)}),
  goals:signal=>request('/api/goals/',{signal}),
  createGoal:data=>request('/api/goals/',{method:'POST',body:JSON.stringify(data)}),
  updateGoal:(id,data)=>request('/api/goals/'+id,{method:'PUT',body:JSON.stringify(data)}),
  removeGoal:id=>request('/api/goals/'+id,{method:'DELETE'}),
  comparison:(month,signal)=>request('/api/reports/'+month+'/comparison',{signal}),
  register:data=>request('/api/account/register',{method:'POST',body:JSON.stringify(data)}),
  login:data=>request('/api/account/login',{method:'POST',body:JSON.stringify(data)}),
  profile:()=>request('/api/account/me'),
  logout:()=>request('/api/account/logout',{method:'POST'}),
  report:(month,signal)=>request('/api/reports/'+month,{signal}),
  list:(start,end,signal,filters={})=>request('/api/transactions/?'+new URLSearchParams({start,end,limit:'100',...(filters.q?{q:filters.q}:{}),...(filters.direction?{direction:filters.direction}:{}),...(filters.category?{category:filters.category}:{})}),{signal}),
  create:data=>request('/api/transactions/',{method:'POST',body:JSON.stringify(data)}),
  update:(id,data)=>request('/api/transactions/'+id,{method:'PUT',body:JSON.stringify(data)}),
  remove:id=>request('/api/transactions/'+id,{method:'DELETE'}),
  budgets:(month,signal)=>request('/api/budgets/'+month,{signal}),
  setBudget:(month,category,amount)=>request('/api/budgets/'+month+'/'+encodeURIComponent(category),{method:'PUT',body:JSON.stringify({amount_minor:amount})}),
  removeBudget:(month,category)=>request('/api/budgets/'+month+'/'+encodeURIComponent(category),{method:'DELETE'}),
  downloadCsv:async month=>{
    const res=await raw('/api/export/'+month+'.csv');
    const url=URL.createObjectURL(await res.blob());
    const link=document.createElement('a');link.href=url;link.download='finora-'+month+'.csv';document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
};
