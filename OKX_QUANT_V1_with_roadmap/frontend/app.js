const $ = id => document.getElementById(id);
const fmt = n => Number(n).toLocaleString("en-US",{maximumFractionDigits:8});
async function api(path, options={}) {
  const r = await fetch(path, {headers:{"Content-Type":"application/json"},...options});
  if(!r.ok) throw new Error(await r.text());
  return r.json();
}
function card(s){
  const isLong=s.side==="LONG";
  return `<article class="signal">
    <div class="signal-top"><span class="coin">${s.instrument.replace("-USDT-SWAP","/USDT")}</span><span class="side ${isLong?"long":"short"}">${isLong?"做多 LONG":"做空 SHORT"}</span></div>
    <div class="levels">
      <div class="level"><small>參考進場</small><b>${fmt(s.entry)}</b></div>
      <div class="level"><small>止損</small><b>${fmt(s.stop)}</b></div>
      <div class="level"><small>TP1 · 1R</small><b>${fmt(s.tp1)}</b></div>
      <div class="level"><small>TP2 · 2.5R</small><b>${fmt(s.tp2)}</b></div>
      <div class="level"><small>估算風險</small><b>${fmt(s.risk_usdt)} USDT</b></div>
      <div class="level"><small>下單數量</small><b>人工計算</b></div>
    </div>
    <p class="reason">${s.reason}</p>
    <p class="muted">${new Date(s.created_at).toLocaleString()}</p>
    <p class="muted">狀態：${s.status}</p>
    ${s.status==="待確認"?`<div class="actions"><button onclick="confirmSignal(${s.id})">人工確認</button><button class="dismiss" onclick="dismissSignal(${s.id})">忽略</button></div>`:""}
  </article>`;
}
async function load(){
  try{
    const [status,signals]=await Promise.all([api("/api/status"),api("/api/signals")]);
    $("status").textContent="伺服器正常";
    $("risk").textContent=status.risk_pct+"%";
    $("equity").textContent=fmt(status.paper_equity_usdt)+" USDT";
    $("lastscan").textContent="最近掃描："+(status.last_scan?new Date(status.last_scan).toLocaleString():"等待首次掃描");
    $("errors").innerHTML=Object.entries(status.errors||{}).map(([k,v])=>`<div class="error">${k}：${v}</div>`).join("");
    $("signals").innerHTML=signals.length?signals.map(card).join(""):'<div class="empty">目前尚無符合條件的訊號。系統會持續掃描，不需要為了交易而強迫進場。</div>';
  }catch(e){$("status").textContent="連線異常";$("lastscan").textContent="無法連接伺服器："+e.message}
}
async function confirmSignal(id){if(!confirm("確認這筆交易計畫？此動作只記錄確認，不會送出 OKX 訂單。"))return;await api(`/api/signals/${id}/confirm`,{method:"POST"});load()}
async function dismissSignal(id){await api(`/api/signals/${id}/dismiss`,{method:"POST"});load()}
$("refresh").addEventListener("click",load);
if("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(()=>{});
load();setInterval(load,15000);
