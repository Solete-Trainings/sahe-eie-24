"use strict";
// UI talks to app.py. Every reading is saved by Python in SQLite.
const $ = id => document.getElementById(id);
const pages = {home:"Mission Control",simulator:"Plant Simulator",dashboard:"Live Dashboard",analytics:"Analytics & Observations",reports:"Engineering Reports"};
const keys = ["temperature","pressure","flow","level"];
let state = null, page = "home", requestNumber = 0, noticeTimer, formBuilt = false;
const fmt = (v, digits=2) => v == null ? "—" : Number(v).toLocaleString(undefined,{minimumFractionDigits:0,maximumFractionDigits:digits});
const esc = v => String(v ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const localTime = value => value ? new Date(value).toLocaleString(undefined,{dateStyle:"short",timeStyle:"medium"}) : "—";
const badge = s => '<span class="badge '+(s==="NORMAL"||s==="GOOD"?"good":s==="HIGH"?"high":s==="INVALID"?"bad":"neutral")+'">'+esc(s)+'</span>';
const readNumber = el => el.value.trim()==="" ? null : Number(el.value);
function notify(message,error=false){
  const n=$("notice"); n.textContent=message;n.className=error?"error":"";n.hidden=false;
  clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>n.hidden=true,6500);
}
async function api(path, options){
  const response=await fetch(path,options);
  const body=await response.json();
  if(!response.ok)throw Error(body.error||"Could not complete the request.");
  return body;
}
function post(path,data){return api(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});}
function selectedWindow(){return page==="analytics"?Number($("analytics-limit").value):page==="reports"?Number($("report-limit").value):200;}
function fillSelects(){
  const opts=keys.map(k=>'<option value="'+k+'">'+esc(state.sensors[k].tag+" · "+state.sensors[k].name)+'</option>').join("");
  for(const id of ["dashboard-sensor","analytics-sensor","report-sensor"]){
    const el=$(id), old=el.value;
    if(el.options.length>1) continue;
    el.innerHTML=(id==="report-sensor"?'<option value="all">All instruments</option>':"")+opts;
    el.value=old|| (id==="report-sensor"?"all":"temperature");
  }
}
async function refresh(showError=true){
  const token=++requestNumber;
  try {
    const incoming=await api("/api/state?limit="+selectedWindow());
    if(token!==requestNumber)return;
    state=incoming; $("connection").innerHTML='<span class="dot"></span> Local server online';$("connection").classList.remove("offline");
    fillSelects();
    render();
    return true;
  } catch(e){
    if(token!==requestNumber)return;
    $("connection").textContent="Local server offline";$("connection").classList.add("offline");
    if(showError)notify(e.message+" Check that python app.py is still running.",true);
    return false;
  }
}
function navigate(){
  const next=location.hash.slice(1) || "home";
  page=pages[next]?next:"home";
  for(const k of Object.keys(pages))$(k).hidden=k!==page;
  document.querySelectorAll("nav [data-page]").forEach(el=>{el.classList.toggle("active",el.dataset.page===page);if(el.dataset.page===page)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current");});
  $("page-title").textContent=pages[page];
  document.title="InstruPulse X — "+pages[page];
  window.scrollTo({top:0,behavior:"instant"});
  // Fetch the proper window before displaying its data.
  refresh();
}
function render(){
  if(!state)return;
  if(page==="home")renderHome();
  if(page==="simulator")renderSimulator();
  if(page==="dashboard")renderDashboard();
  if(page==="analytics")renderAnalytics();
  if(page==="reports")renderReport();
}
function renderHome(){
  $("home-sensors").innerHTML=keys.map(k=>{
    const s=state.sensors[k];
    return '<article class="sensor-card"><div class="tag">'+esc(s.tag)+'</div><h3>'+esc(s.name)+'</h3><p>'+esc(s.description)+'</p><div class="value">'+esc(s.unit)+'</div><p class="hint">Input range: '+s.raw_min+'–'+s.raw_max+' '+esc(s.raw_unit)+'</p></article>';
  }).join("");
}
function renderSimulator(){
  if(formBuilt){updatePreviews();return;}
  $("measurement-fields").innerHTML=keys.map(k=>{
    const s=state.sensors[k], v=state.latest[k]?.raw??s.default_raw;
    return '<label class="field-row"><div><span class="name">'+esc(s.name)+'</span><small>'+esc(s.tag)+' · '+esc(s.description)+'</small></div><div><div class="number-input"><input id="raw-'+k+'" name="'+k+'" type="number" step="any" value="'+esc(v)+'" aria-label="'+esc(s.name+' raw input')+'"><span>'+esc(s.raw_unit)+'</span></div><small id="preview-'+k+'"></small></div></label>';
  }).join("");
  $("limit-fields").innerHTML=keys.map(k=>{
    const s=state.sensors[k];
    return '<label class="field-row"><div><span class="name">'+esc(s.name)+'</span><small>'+esc(s.minimum)+'–'+esc(s.maximum)+' '+esc(s.unit)+'</small></div><div class="number-input"><input id="limit-'+k+'" name="'+k+'" type="number" step="any" min="'+s.minimum+'" max="'+s.maximum+'" value="'+esc(state.limits[k])+'" required aria-label="'+esc(s.name+' high threshold')+'"><span>'+esc(s.unit)+'</span></div></label>';
  }).join("");
  keys.forEach(k=>$("raw-"+k).addEventListener("input",updatePreviews));
  formBuilt=true;updatePreviews();
}
function updatePreviews(){
  if(!state || !formBuilt)return;
  for(const k of keys){
    const s=state.sensors[k],v=readNumber($("raw-"+k)), el=$("preview-"+k);
    if(v===null){el.textContent="Missing reading → INVALID";el.style.color="var(--red)";}
    else if(!Number.isFinite(v)||v<s.raw_min||v>s.raw_max){el.textContent="Outside classroom range → INVALID";el.style.color="var(--red)";}
    else {const scaled=k==="pressure"?(v-4)*10/16:v;el.textContent=fmt(scaled)+" "+s.unit+" · "+(scaled>=state.limits[k]?"HIGH":"NORMAL");el.style.color=scaled>=state.limits[k]?"var(--amber)":"var(--green)";}
  }
}
async function submit(el,task){
  const buttons=[...el.querySelectorAll("button")];buttons.forEach(b=>b.disabled=true);
  try{const result=await task();notify(result.message);await refresh();}catch(e){notify(e.message,true);}
  finally{buttons.forEach(b=>b.disabled=false);}
}
$("snapshot-form").addEventListener("submit",e=>{e.preventDefault();const values=Object.fromEntries(keys.map(k=>[k,readNumber($("raw-"+k))]));submit(e.currentTarget,()=>post("/api/snapshot",{values}));});
$("config-form").addEventListener("submit",e=>{e.preventDefault();const limits=Object.fromEntries(keys.map(k=>[k,readNumber($("limit-"+k))]));submit(e.currentTarget,()=>post("/api/config",{limits}));});
$("fill-normal").addEventListener("click",()=>{keys.forEach(k=>$("raw-"+k).value=state.sensors[k].default_raw);updatePreviews();});
$("scenario-form").addEventListener("submit",e=>{e.preventDefault();submit(e.currentTarget,()=>post("/api/generate",{scenario:$("scenario").value,count:Number($("scenario-count").value)}));});
function renderDashboard(){
  const latest=state.latest;const first=Object.values(latest)[0];
  $("latest-time").textContent=first?"Snapshot #"+first.snapshot_id+" · "+localTime(first.recorded_at)+" · "+first.source:"No snapshots recorded";
  $("dashboard-cards").innerHTML=keys.map(k=>{
    const s=state.sensors[k],r=latest[k];if(!r)return '<div class="sensor-card">No reading</div>';
    const pct=r.value==null?0:Math.max(0,Math.min(100,(r.value-s.minimum)/(s.maximum-s.minimum)*100));
    const cls=r.status==="HIGH"?"high":r.status==="INVALID"?"invalid":"normal";
    return '<article class="sensor-card '+cls+'"><div class="tag">'+esc(s.tag)+'</div><h3>'+esc(s.name)+'</h3><div class="value">'+fmt(r.value)+' <span class="unit">'+esc(s.unit)+'</span></div>'+badge(r.status)+'<div class="range" aria-label="Position in configured valid range"><span style="width:'+pct+'%"></span></div><p class="hint">Saved high limit: '+fmt(r.limit_at_save)+' '+esc(s.unit)+'</p><p class="hint">Raw: '+fmt(r.raw)+' '+esc(s.raw_unit)+'</p></article>';
  }).join("");
  $("observations").innerHTML=keys.map(k=>{
    const s=state.sensors[k],r=latest[k];if(!r)return "";
    const message=r.status==="INVALID"?"Invalid input: "+r.quality+". No engineering value calculated.":r.status==="HIGH"?fmt(r.value)+" "+s.unit+" is at or above "+fmt(r.limit_at_save)+" "+s.unit:fmt(r.value)+" "+s.unit+" is below "+fmt(r.limit_at_save)+" "+s.unit;
    return '<div class="obs"><div>'+badge(r.status)+'</div><div><b>'+esc(s.name)+'</b><p>'+esc(message)+'</p></div></div>';
  }).join("");
  const totals=Object.values(state.summary).reduce((a,b)=>({valid:a.valid+b.valid,invalid:a.invalid+b.invalid,high:a.high+b.high}),{valid:0,invalid:0,high:0});
  $("dashboard-counts").innerHTML=metric(state.total_snapshots,"All saved snapshots")+metric(totals.valid,"Valid readings in latest "+state.window_snapshots)+metric(totals.invalid,"Invalid in latest "+state.window_snapshots)+metric(totals.high,"High in latest "+state.window_snapshots);
  plot($("dashboard-chart"),$("dashboard-sensor").value,30);
}
function metric(val,label){return '<div><b>'+esc(val)+'</b><small>'+esc(label)+'</small></div>'}
function renderAnalytics(){
  const k=$("analytics-sensor").value||"temperature",s=state.sensors[k],stats=state.summary[k];
  $("analytics-scope").textContent="Showing "+state.window_snapshots+" of "+state.total_snapshots+" saved snapshots";
  $("analytics-title").textContent=s.name+" trend ("+s.unit+")";
  $("analytics-stats").innerHTML=metric(fmt(stats.min),"Minimum · "+s.unit)+metric(fmt(stats.max),"Maximum · "+s.unit)+metric(fmt(stats.mean),"Average · "+s.unit)+metric(fmt(stats.std),"Population SD · "+s.unit)+metric(stats.valid,"Valid readings")+metric(stats.invalid,"Invalid readings")+metric(stats.high,"High readings")+metric(stats.normal,"Normal readings");
  let rows=state.rows.filter(r=>r.sensor===k).reverse();
  $("table-count").textContent=rows.length+" matching readings. Most recent first; all rows in selected window.";
  $("analytics-rows").innerHTML=rows.map(r=>'<tr><td>#'+r.snapshot_id+'</td><td>'+esc(localTime(r.recorded_at))+'</td><td>'+fmt(r.raw)+' '+esc(s.raw_unit)+'</td><td>'+fmt(r.value)+' '+esc(s.unit)+'</td><td>'+fmt(r.limit_at_save)+'</td><td>'+esc(r.quality)+'</td><td>'+badge(r.status)+'</td></tr>').join("");
  plot($("analytics-chart"),k,500);
}
function renderReport(){
  const filter=$("report-sensor").value||"all",selected=filter==="all"?keys:[filter];
  const totals=selected.reduce((a,k)=>{const s=state.summary[k];return {count:a.count+s.count,valid:a.valid+s.valid,invalid:a.invalid+s.invalid,high:a.high+s.high};},{count:0,valid:0,invalid:0,high:0});
  const first=state.rows[0],last=state.rows[state.rows.length-1];
  $("report-scope").textContent=state.window_snapshots+" snapshots · "+selected.length+" instrument(s) · "+(first?localTime(first.recorded_at)+" to "+localTime(last.recorded_at):"No data");
  $("report-totals").innerHTML=metric(totals.count,"Measurements")+metric(totals.valid,"Valid")+metric(totals.invalid,"Invalid")+metric(totals.high,"High");
  $("report-summary").innerHTML=selected.map(k=>{const s=state.sensors[k],v=state.summary[k];return '<tr><td>'+esc(s.tag+" · "+s.name)+'</td><td>'+v.valid+' / '+v.count+'</td><td>'+fmt(v.min)+' '+esc(s.unit)+'</td><td>'+fmt(v.max)+' '+esc(s.unit)+'</td><td>'+fmt(v.mean)+' '+esc(s.unit)+'</td><td>'+v.high+'</td><td>'+v.invalid+'</td></tr>';}).join("");
  $("report-observations").innerHTML=selected.map(k=>{const s=state.sensors[k],v=state.summary[k];return '<div class="report-observation"><strong>'+esc(s.name)+':</strong> '+(v.valid?esc("Average "+fmt(v.mean)+" "+s.unit+". "):"No valid measurements. ")+esc(v.high+" high and "+v.invalid+" invalid reading(s) in the selected window.")+'</div>';}).join("");
  $("csv-export").href="/api/report.csv?limit="+encodeURIComponent(state.selected_limit)+"&sensor="+encodeURIComponent(filter);
}
function plot(canvas,k,maxPoints){
  if(!state || !state.sensors[k] || canvas.clientWidth===0)return;
  const rows=state.rows.filter(r=>r.sensor===k).slice(-maxPoints),s=state.sensors[k];
  const dpr=Math.min(2,window.devicePixelRatio||1),w=canvas.clientWidth,h=canvas.clientHeight;
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
  const ctx=canvas.getContext("2d");ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);
  const margin={left:55,right:19,top:24,bottom:42};
  const pw=Math.max(20,w-margin.left-margin.right),ph=h-margin.top-margin.bottom;
  const numbers=rows.flatMap(r=>[r.value,r.limit_at_save]).filter(v=>v!=null);
  if(!numbers.length){ctx.fillStyle="#aec1d1";ctx.font="15px system-ui";ctx.fillText("No numeric measurements in this window.",20,h/2);return;}
  let low=Math.min(...numbers),high=Math.max(...numbers),padding=Math.max(0.5,(high-low)*.1);
  low-=padding;high+=padding;
  const x=i=>margin.left+(rows.length===1?pw/2:pw*i/(rows.length-1));
  const y=v=>margin.top+ph*(high-v)/(high-low);
  ctx.font="12px system-ui";ctx.textAlign="right";ctx.textBaseline="middle";
  for(let i=0;i<5;i++){const v=low+(high-low)*i/4,yy=y(v);ctx.strokeStyle="#30485e";ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(margin.left,yy);ctx.lineTo(margin.left+pw,yy);ctx.stroke();ctx.fillStyle="#a9bdcf";ctx.fillText(fmt(v,1),margin.left-8,yy);}
  ctx.textAlign="left";ctx.fillStyle="#a9bdcf";ctx.fillText(s.unit,5,9);
  function drawSeries(field,color,dashed){
    ctx.strokeStyle=color;ctx.lineWidth=2.5;ctx.setLineDash(dashed?[7,5]:[]);ctx.beginPath();let start=true;
    rows.forEach((r,i)=>{if(r[field]==null){start=true;return;}const xx=x(i),yy=y(r[field]);if(start){ctx.moveTo(xx,yy);start=false;}else ctx.lineTo(xx,yy);});ctx.stroke();ctx.setLineDash([]);
  }
  drawSeries("limit_at_save","#ffc360",true);drawSeries("value","#4dc7f5",false);
  for(let i=0;i<rows.length;i++){const r=rows[i];if(r.value!=null && (rows.length<=60||r.status==="HIGH")){ctx.fillStyle=r.status==="HIGH"?"#ffc360":"#4dc7f5";ctx.beginPath();ctx.arc(x(i),y(r.value),3.2,0,2*Math.PI);ctx.fill();}else if(r.value==null){ctx.fillStyle="#ff9b8b";ctx.beginPath();ctx.arc(x(i),margin.top+ph,3,0,2*Math.PI);ctx.fill();}}
  ctx.textAlign="center";ctx.fillStyle="#aec1d1";ctx.textBaseline="top";
  const ticks=Math.min(rows.length,w<420?3:6);
  for(let j=0;j<ticks;j++){let i=ticks===1?0:Math.round((rows.length-1)*j/(ticks-1));ctx.fillText("#"+rows[i].snapshot_id,x(i),margin.top+ph+10);}
  ctx.fillText("Snapshot ID (recorded order)",margin.left+pw/2,h-17);
  canvas.setAttribute("aria-label",s.name+" trend of "+rows.length+" recent snapshots. Invalid measurements are shown as gaps.");
}
$("dashboard-sensor").addEventListener("change",renderDashboard);
$("analytics-sensor").addEventListener("change",renderAnalytics);
$("analytics-limit").addEventListener("change",()=>refresh());
$("report-sensor").addEventListener("change",renderReport);
$("report-limit").addEventListener("change",()=>refresh());
$("generate-report").addEventListener("click",async()=>{if(await refresh())notify("Report refreshed from SQLite.");});
$("print-report").addEventListener("click",()=>window.print());
$("refresh").addEventListener("click",()=>refresh());
window.addEventListener("hashchange",navigate);
let resizeTimer;window.addEventListener("resize",()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>{if(page==="dashboard")plot($("dashboard-chart"),$("dashboard-sensor").value,30);if(page==="analytics")plot($("analytics-chart"),$("analytics-sensor").value,500);},100);});
setInterval(()=>{if(page==="dashboard")refresh(false);},10000);
navigate();
