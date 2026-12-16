"""Página web do ARA 253 — colunas teal/lima, vidro escuro, progresso vivo."""
PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 253 · Listas Coletivas</title>
<style>
:root{--bg:#03201c;--vidro:rgba(20,83,77,.45);--borda:rgba(153,246,228,.22);
--texto:#ecfdf5;--muted:#99f6e4;--lima:#a3e635;--teal:#2dd4bf}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 85% -10%,#115e59 0,transparent 60%),
radial-gradient(700px 420px at -10% 110%,#3f6212 0,transparent 55%),var(--bg);min-height:100vh}
main{max-width:1180px;margin:0 auto;padding:28px 20px 48px}
header{display:flex;flex-wrap:wrap;gap:16px;align-items:end;justify-content:space-between}
h1{margin:0;font-size:34px;letter-spacing:-.5px}h1 span{color:var(--lima)}
.sub{color:var(--muted);margin:6px 0 0}
nav{display:flex;gap:8px}nav button{border:1px solid var(--borda);background:var(--vidro);
color:var(--texto);padding:8px 16px;border-radius:999px;cursor:pointer;backdrop-filter:blur(8px)}
nav button.ativo{background:var(--lima);color:#1a2e05;font-weight:700;border-color:transparent}
.numeros{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:24px 0}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:20px;padding:18px;
backdrop-filter:blur(10px);box-shadow:0 18px 40px rgba(0,0,0,.35)}
.cartao b{font-size:40px;display:block;line-height:1}.cartao small{color:var(--muted)}
.barra{height:12px;border-radius:999px;background:#134e4a;overflow:hidden;margin-top:12px}
.barra i{display:block;height:100%;background:linear-gradient(90deg,var(--teal),var(--lima));
border-radius:999px;transition:width .35s}
.colunas{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:16px;align-items:start}
.coluna h2{margin:0 0 4px;font-size:19px}.coluna .meta{color:var(--muted);font-size:13px}
.item{display:flex;gap:10px;align-items:flex-start;padding:11px 12px;margin-top:10px;
background:rgba(4,32,29,.55);border:1px solid var(--borda);border-radius:14px;cursor:pointer}
.item.feito{opacity:.55}.item.feito .titulo{text-decoration:line-through}
.caixa{width:20px;height:20px;border-radius:6px;border:2px solid var(--teal);flex:none;margin-top:1px;
display:grid;place-items:center;color:#1a2e05;font-weight:900;font-size:13px}
.item.feito .caixa{background:var(--lima);border-color:var(--lima)}
.pilula{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11px;font-weight:700;
background:rgba(163,230,53,.16);color:#bef264;margin-right:5px}
.pilula.alta{background:rgba(248,113,113,.18);color:#fca5a5}
.pilula.quem{background:rgba(45,212,191,.16);color:#5eead4}
textarea{width:100%;min-height:110px;border-radius:14px;border:1px solid var(--borda);
background:rgba(4,32,29,.6);color:var(--texto);padding:12px;font-family:ui-monospace,monospace}
.acao{background:var(--lima);color:#1a2e05;border:0;border-radius:999px;padding:10px 20px;
font-weight:800;cursor:pointer;margin-top:10px}
.aviso{color:var(--muted);font-size:13px;margin-top:18px}
</style></head><body><main>
<header><div><h1>ARA 253 · Listas <span>Coletivas</span></h1>
<p class="sub">Compras, tarefas e desejos em conjunto — clique num item para marcar feito.</p></div>
<nav><button class="ativo" data-filtro="todas">Todas</button>
<button data-filtro="compra">Compras</button><button data-filtro="tarefa">Tarefas</button>
<button data-filtro="desejo">Desejos</button></nav></header>
<section class="numeros" id="numeros"></section>
<section class="colunas" id="colunas"></section>
<section class="cartao" style="margin-top:18px"><h2 style="margin-top:0">Analisar suas listas</h2>
<p class="sub">Cole um JSON <code>{"itens":[...]}</code> — a análise roda só nesta máquina.</p>
<textarea id="entrada" aria-label="JSON das listas"></textarea>
<button class="acao" id="analisar">Analisar localmente</button>
<p class="aviso" id="recado"></p></section>
<p class="aviso">Local e privado em 127.0.0.1:2530 · sem rede externa · segredos mascarados.</p>
</main><script>
let rel=null,filtro="todas";
const reais=c=>"R$ "+(c/100).toFixed(2).replace(".",",");
function render(){
 const abertos=rel.listas.flatMap(l=>l.itens).filter(i=>!i.feito).length;
 const total=rel.total,feitos=total-abertos,pct=total?Math.round(1000*feitos/total)/10:0;
 document.getElementById("numeros").innerHTML=
  `<div class="cartao"><b>${pct}%</b><small>progresso geral · ${feitos}/${total} feitos</small>
   <div class="barra"><i style="width:${pct}%"></i></div></div>
   <div class="cartao"><b>${abertos}</b><small>itens abertos</small></div>
   <div class="cartao"><b>${reais(rel.custo_aberto_centavos)}</b><small>custo aberto estimado</small></div>
   <div class="cartao"><b>${rel.duplicados.length}</b><small>duplicados detectados</small></div>`;
 document.getElementById("colunas").innerHTML=rel.listas.map((l,li)=>{
  const itens=l.itens.map((i,ii)=>({i,ii})).filter(({i})=>filtro==="todas"||i.tipo===filtro);
  const feitosL=l.itens.filter(i=>i.feito).length,pctL=l.total?100*feitosL/l.total:0;
  return `<article class="cartao coluna"><h2>${l.lista}</h2>
   <div class="meta">${feitosL}/${l.total} feitos · aberto ${reais(l.custo_aberto_centavos)}</div>
   <div class="barra"><i style="width:${pctL}%"></i></div>`+
   itens.map(({i,ii})=>`<div class="item ${i.feito?"feito":""}" data-l="${li}" data-i="${ii}">
    <span class="caixa">${i.feito?"✓":""}</span><div><div class="titulo">${i.titulo}</div>
    <span class="pilula quem">${i.responsavel}</span><span class="pilula ${i.prioridade}">${i.prioridade}</span>
    <span class="pilula">${i.tipo}${i.quantidade>1?" ×"+i.quantidade:""}</span>
    ${i.custo_centavos?`<span class="pilula">${reais(i.custo_centavos)}</span>`:""}</div></div>`).join("")
   +"</article>"}).join("");
 document.querySelectorAll(".item").forEach(el=>el.onclick=()=>{
   const it=rel.listas[+el.dataset.l].itens[+el.dataset.i];it.feito=!it.feito;render();});
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{
 document.querySelectorAll("nav button").forEach(x=>x.classList.remove("ativo"));
 b.classList.add("ativo");filtro=b.dataset.filtro;render();});
fetch("/api/demo").then(r=>r.json()).then(d=>{rel=d;render();});
document.getElementById("analisar").onclick=async()=>{
 const recado=document.getElementById("recado");
 try{const r=await fetch("/api/analisar",{method:"POST",headers:{"Content-Type":"application/json"},
   body:document.getElementById("entrada").value});
  const d=await r.json();if(!r.ok)throw new Error(d.erro||r.status);
  rel=d;render();recado.textContent="Análise local concluída.";}
 catch(e){recado.textContent="Não deu: "+e.message;}};
</script></body></html>
"""
