"""Página do ARA 591: tabuleiro de madeira jogável + relógio de xadrez."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 591 · Xadrez &amp; Tabuleiros</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#f0e2c4;
 background:radial-gradient(ellipse at 50% 30%,#2e5d43,#1d3d2c 70%,#142b1f);
 min-height:100vh;padding:22px 16px 40px}
header{text-align:center;margin-bottom:14px}
h1{margin:0;font-size:30px;letter-spacing:.5px;color:#f6ead0;
 text-shadow:0 2px 0 #00000055}
h1 .n{color:#d9a94e}
.sub{margin:4px 0 0;font-style:italic;color:#cfe0cf;font-size:15px}
.mesa{display:flex;gap:22px;justify-content:center;align-items:flex-start;
 flex-wrap:wrap;max-width:1180px;margin:0 auto}
.coluna{display:flex;flex-direction:column;gap:14px;width:300px}
.quadro{background:linear-gradient(160deg,#6d4423,#4e2e15);border-radius:10px;
 padding:14px;box-shadow:0 10px 26px #000a,inset 0 1px 0 #ffffff33}
.quadro h2{margin:0 0 8px;font-size:15px;letter-spacing:2px;text-transform:uppercase;
 color:#e8c98a;border-bottom:1px solid #ffffff2a;padding-bottom:6px}
.quadro p,.quadro li{font-size:14px;line-height:1.5;color:#f3e7cd}
.quadro ul{margin:0;padding-left:18px}
.grande{font-size:34px;font-weight:bold;color:#fff3d6;line-height:1}
.placa{background:#c9a24e;color:#3b2412;border-radius:4px;text-align:center;
 font-variant:small-caps;letter-spacing:2px;padding:5px;font-size:13px;
 box-shadow:inset 0 1px 0 #fff8,0 2px 5px #0007;margin-top:10px}
/* relógio de xadrez */
.relogio{background:linear-gradient(180deg,#8a5a2e,#6d4423);border-radius:12px;
 padding:12px 14px 14px;box-shadow:0 12px 28px #000b,inset 0 1px 0 #ffffff44}
.botoes-topo{display:flex;justify-content:space-between;margin-bottom:8px}
.botao-relogio{width:96px;height:16px;border-radius:5px 5px 2px 2px;border:1px solid #2c1a0a;
 background:linear-gradient(180deg,#d8d2c4,#9d968a);cursor:pointer;
 box-shadow:0 3px 0 #2c1a0a;transition:transform .08s,box-shadow .08s}
.botao-relogio.pressionado{transform:translateY(3px);box-shadow:0 0 0 #2c1a0a;
 background:linear-gradient(180deg,#8f887c,#6f695e)}
.mostradores{display:flex;gap:12px}
.mostrador{flex:1;background:#f6efdb;border-radius:8px;border:3px solid #3b2412;
 text-align:center;padding:8px 2px 6px;box-shadow:inset 0 2px 8px #0003}
.mostrador.ativo{outline:3px solid #d9a94e}
.mostrador.caido{background:#e8b7a5}
.mostrador .quem{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#6b4a26}
.mostrador .tempo{font-family:'Courier New',monospace;font-size:34px;font-weight:bold;
 color:#2c1a0a;line-height:1.15}
.mostrador.ativo .tempo{color:#8a2f16}
.controles{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;justify-content:center}
button.acao{font-family:inherit;font-size:13px;cursor:pointer;border-radius:6px;
 border:1px solid #2c1a0a;background:linear-gradient(180deg,#e9d9ae,#cdb276);
 color:#3b2412;padding:6px 12px;box-shadow:0 2px 0 #2c1a0a}
button.acao:active{transform:translateY(2px);box-shadow:none}
select{font-family:inherit;font-size:13px;border-radius:6px;padding:5px;
 background:#f6efdb;color:#3b2412;border:1px solid #2c1a0a}
/* tabuleiro */
.moldura{background:linear-gradient(145deg,#7c4f27,#54331a 60%,#6d4423);
 padding:34px;border-radius:8px;position:relative;
 box-shadow:0 18px 44px #000c,inset 0 2px 0 #ffffff33,inset 0 -3px 8px #0008}
.tabuleiro{display:grid;grid-template-columns:repeat(8,64px);
 grid-template-rows:repeat(8,64px);border:3px solid #2c1a0a;
 box-shadow:0 4px 14px #0009}
.casa{border:0;padding:0;cursor:pointer;position:relative;
 font-size:46px;line-height:64px;text-align:center;font-family:'DejaVu Sans',sans-serif}
.casa.clara{background:#ecdcb9}.casa.escura{background:#b58863}
.casa.selecionada{box-shadow:inset 0 0 0 4px #d9a94e,inset 0 0 18px #d9a94e}
.casa.ultima{box-shadow:inset 0 0 0 64px #d9a94e55}
.casa .coord{position:absolute;font-size:10px;line-height:1;font-family:monospace;
 opacity:.75;pointer-events:none}
.casa .coord.f{right:3px;bottom:3px}.casa .coord.r{left:3px;top:3px}
.casa.clara .coord{color:#b58863}.casa.escura .coord{color:#ecdcb9}
.peca-branca{color:#fdfdf8;text-shadow:0 0 2px #000,0 2px 2px #000a,1px 0 1px #000}
.peca-preta{color:#171310;text-shadow:0 1px 1px #ffffff55}
.capturadas{min-height:30px;font-size:24px;font-family:'DejaVu Sans',sans-serif;
 letter-spacing:2px;padding:2px 6px}
#estado{text-align:center;font-style:italic;color:#e8dcbb;margin:10px 0 0;font-size:15px}
#lances{font-family:'Courier New',monospace;font-size:13px;max-height:150px;
 overflow:auto;line-height:1.7;color:#f3e7cd}
footer{text-align:center;color:#b9cdb9;font-size:13px;margin-top:26px;font-style:italic}
@media(max-width:640px){.tabuleiro{grid-template-columns:repeat(8,11.5vw);
 grid-template-rows:repeat(8,11.5vw)}.casa{font-size:8.5vw;line-height:11.5vw}
 .moldura{padding:16px}.coluna{width:100%}}
</style></head><body>
<header>
 <h1><span class="n">ARA 591</span> · Xadrez &amp; Tabuleiros</h1>
 <p class="sub">aberturas, táticas, partidas e clubes de jogo — na sua mesa, sem sair da máquina</p>
</header>
<div class="mesa">
 <div class="coluna">
  <div class="relogio" aria-label="Relógio de xadrez">
   <div class="botoes-topo">
    <button class="botao-relogio" id="botao-pretas" title="Aperta o relógio das pretas"></button>
    <button class="botao-relogio" id="botao-brancas" title="Aperta o relógio das brancas"></button>
   </div>
   <div class="mostradores">
    <div class="mostrador" id="mostrador-pretas"><div class="quem">Pretas</div>
     <div class="tempo" id="tempo-pretas">10:00</div></div>
    <div class="mostrador" id="mostrador-brancas"><div class="quem">Brancas</div>
     <div class="tempo" id="tempo-brancas">10:00</div></div>
   </div>
   <div class="controles">
    <select id="ritmo" aria-label="Ritmo">
     <option value="180">blitz 3 min</option>
     <option value="300">rápida 5 min</option>
     <option value="600" selected>clássica 10 min</option>
     <option value="1800">pensada 30 min</option>
    </select>
    <button class="acao" id="pausar">Pausar</button>
    <button class="acao" id="zerar-relogio">Zerar relógio</button>
   </div>
  </div>
  <div class="quadro"><h2>Partidas registradas</h2>
   <div class="grande" id="aproveitamento">—</div>
   <p id="placar">carregando a súmula…</p>
   <p id="forma"></p>
   <div class="placa">súmula do clube</div>
  </div>
  <div class="quadro"><h2>Aberturas em estudo</h2><ul id="aberturas"></ul></div>
 </div>

 <div>
  <div class="capturadas" id="capturadas-pretas" title="Peças pretas capturadas"></div>
  <div class="moldura"><div class="tabuleiro" id="tabuleiro" role="grid"
    aria-label="Tabuleiro de xadrez jogável"></div></div>
  <div class="capturadas" id="capturadas-brancas" title="Peças brancas capturadas"></div>
  <p id="estado">Brancas jogam. Clique numa peça e depois na casa de destino —
   movimento livre, como num tabuleiro de análise.</p>
  <div class="controles">
   <button class="acao" id="novo">Nova partida</button>
   <button class="acao" id="desfazer">Desfazer lance</button>
   <button class="acao" id="virar">Virar tabuleiro</button>
  </div>
 </div>

 <div class="coluna">
  <div class="quadro"><h2>Rating informado</h2>
   <div class="grande" id="rating">—</div><p id="rating-detalhe"></p></div>
  <div class="quadro"><h2>Lances da mesa</h2><div id="lances">— nenhum lance ainda —</div></div>
  <div class="quadro"><h2>Clubes &amp; encontros</h2><ul id="clubes"></ul></div>
 </div>
</div>
<footer>ARA 591 · família 5xx · roda só em 127.0.0.1:5910 · sem rede, sem telemetria</footer>
<script>
const GLIFOS={K:'♚',Q:'♛',R:'♜',B:'♝',N:'♞',P:'♟'};
const NOMES={K:'Rei',Q:'Dama',R:'Torre',B:'Bispo',N:'Cavalo',P:'Peão'};
const INICIAL=['r','n','b','q','k','b','n','r',
 'p','p','p','p','p','p','p','p',
 '','','','','','','','','','','','','','','','',
 '','','','','','','','','','','','','','','','',
 'P','P','P','P','P','P','P','P',
 'R','N','B','Q','K','B','N','R'];
let pecas, selecionada, historico, capturadas, virado, ultima;
let tempos, ativo, rodando, ultimoTick;

function casaNome(i){return 'abcdefgh'[i%8]+(8-Math.floor(i/8));}
function corDe(p){return p===p.toUpperCase()?'brancas':'pretas';}

function desenhar(){
 const tab=document.getElementById('tabuleiro'); tab.innerHTML='';
 const ordem=[...Array(64).keys()];
 if(virado) ordem.reverse();
 for(const i of ordem){
  const f=i%8, r=Math.floor(i/8);
  const b=document.createElement('button');
  b.className='casa '+(((f+r)%2===0)?'clara':'escura');
  if(i===selecionada)b.classList.add('selecionada');
  if(ultima&&(i===ultima[0]||i===ultima[1]))b.classList.add('ultima');
  let html='';
  if((virado?f===7:f===0))html+='<span class="coord r">'+(8-r)+'</span>';
  if((virado?r===0:r===7))html+='<span class="coord f">'+'abcdefgh'[f]+'</span>';
  const p=pecas[i];
  if(p)html+='<span class="peca-'+(p===p.toUpperCase()?'branca':'preta')+'">'
    +GLIFOS[p.toUpperCase()]+'</span>';
  b.innerHTML=html;
  b.title=casaNome(i)+(p?' · '+NOMES[p.toUpperCase()]+' das '+corDe(p):'');
  b.onclick=()=>clicar(i);
  tab.appendChild(b);
 }
 const cap=c=>capturadas.filter(p=>corDe(p)===c)
   .map(p=>GLIFOS[p.toUpperCase()]).join('');
 document.getElementById('capturadas-pretas').innerHTML=
   '<span class="peca-preta">'+cap('pretas')+'</span>';
 document.getElementById('capturadas-brancas').innerHTML=
   '<span class="peca-branca">'+cap('brancas')+'</span>';
 const linhas=[];
 historico.forEach((h,i)=>{ if(i%2===0)linhas.push((i/2+1)+'. '+h.notacao);
   else linhas[linhas.length-1]+='  '+h.notacao; });
 document.getElementById('lances').textContent=
   linhas.length?linhas.join('\n'):'— nenhum lance ainda —';
 document.getElementById('lances').style.whiteSpace='pre-line';
}

function clicar(i){
 if(selecionada===null){
  if(!pecas[i])return;
  selecionada=i; desenhar(); return;
 }
 if(i===selecionada){selecionada=null;desenhar();return;}
 const origem=selecionada, peca=pecas[origem], alvo=pecas[i];
 if(alvo&&corDe(alvo)===corDe(peca)){selecionada=i;desenhar();return;}
 historico.push({pecas:[...pecas],capturadas:[...capturadas],ultima,
   notacao:''});
 let movida=peca, promocao='';
 if(peca.toUpperCase()==='P'&&(Math.floor(i/8)===0||Math.floor(i/8)===7)){
  movida=peca==='P'?'Q':'q'; promocao='=D';
 }
 if(alvo)capturadas.push(alvo);
 pecas[i]=movida; pecas[origem]=''; ultima=[origem,i]; selecionada=null;
 const letra=peca.toUpperCase()==='P'?'':({K:'R',Q:'D',R:'T',B:'B',N:'C'}[peca.toUpperCase()]);
 historico[historico.length-1].notacao=
   letra+casaNome(origem)+(alvo?'x':'–')+casaNome(i)+promocao;
 const quem=corDe(peca), outro=quem==='brancas'?'pretas':'brancas';
 document.getElementById('estado').textContent=
   (alvo?'Captura em '+casaNome(i)+'! ':'')+
   (outro==='brancas'?'Brancas':'Pretas')+' jogam.';
 apertarRelogio(quem);
 desenhar();
}

function formatar(seg){
 seg=Math.max(0,Math.ceil(seg));
 return Math.floor(seg/60)+':'+String(seg%60).padStart(2,'0');
}
function mostrarTempos(){
 for(const c of ['brancas','pretas']){
  document.getElementById('tempo-'+c).textContent=formatar(tempos[c]);
  document.getElementById('mostrador-'+c).classList.toggle('ativo',ativo===c&&rodando);
  document.getElementById('mostrador-'+c).classList.toggle('caido',tempos[c]<=0);
  document.getElementById('botao-'+c).classList.toggle('pressionado',ativo!==c);
 }
}
function apertarRelogio(quem){
 ativo=(quem==='brancas'?'pretas':'brancas'); rodando=true; ultimoTick=Date.now();
 document.getElementById('pausar').textContent='Pausar';
 mostrarTempos();
}
setInterval(()=>{
 if(!rodando||!ativo)return;
 const agora=Date.now();
 tempos[ativo]-=(agora-ultimoTick)/1000; ultimoTick=agora;
 if(tempos[ativo]<=0){tempos[ativo]=0;rodando=false;
  document.getElementById('estado').textContent=
   'A seta caiu: o tempo das '+ativo+' acabou.';}
 mostrarTempos();
},100);

function novaPartida(){
 pecas=[...INICIAL]; selecionada=null; historico=[]; capturadas=[];
 ultima=null; desenhar();
 document.getElementById('estado').textContent=
  'Brancas jogam. Clique numa peça e depois na casa de destino.';
}
function zerarRelogio(){
 const seg=+document.getElementById('ritmo').value;
 tempos={brancas:seg,pretas:seg}; ativo=null; rodando=false; mostrarTempos();
}
document.getElementById('novo').onclick=()=>{novaPartida();zerarRelogio();};
document.getElementById('virar').onclick=()=>{virado=!virado;desenhar();};
document.getElementById('desfazer').onclick=()=>{
 const h=historico.pop(); if(!h)return;
 pecas=h.pecas; capturadas=h.capturadas; ultima=h.ultima; selecionada=null;
 desenhar();
};
document.getElementById('pausar').onclick=e=>{
 rodando=!rodando&&!!ativo; ultimoTick=Date.now();
 e.target.textContent=rodando?'Pausar':'Retomar'; mostrarTempos();
};
document.getElementById('zerar-relogio').onclick=zerarRelogio;
document.getElementById('ritmo').onchange=zerarRelogio;
document.getElementById('botao-brancas').onclick=()=>apertarRelogio('brancas');
document.getElementById('botao-pretas').onclick=()=>apertarRelogio('pretas');
virado=false; novaPartida(); zerarRelogio();

fetch('/api/demo').then(r=>r.json()).then(d=>{
 const p=d.partidas;
 document.getElementById('aproveitamento').textContent=
   p.aproveitamento_pct.toFixed(1).replace('.',',')+'%';
 document.getElementById('placar').textContent=
   p.partidas+' partidas · '+p.vitorias+'V '+p.empates+'E '+p.derrotas+'D · '+
   p.pontos.toFixed(1).replace('.',',')+' pontos · melhor abertura: '+
   p.melhor_abertura;
 document.getElementById('forma').textContent=
   'Forma recente: '+p.forma_recente+' · de brancas '+
   p.por_cor.brancas.aproveitamento_pct+'% · de pretas '+
   p.por_cor.pretas.aproveitamento_pct+'%';
 document.getElementById('aberturas').innerHTML=d.aberturas.aberturas.map(a=>
   '<li><b>'+a.nome+'</b> ('+a.eco+') — domínio '+a.dominio+'/5'+
   (a.precisa_revisar?' · revisar':'')+'</li>').join('');
 document.getElementById('rating').textContent=d.rating.atual;
 document.getElementById('rating-detalhe').textContent=
   (d.rating.variacao>=0?'+':'')+d.rating.variacao+' desde '+
   d.rating.serie[0].data+' · tendência: '+d.rating.tendencia+' · '+
   d.rating.ritmo_por_mes.toFixed(1).replace('.',',')+' pts/mês';
 document.getElementById('clubes').innerHTML=d.clubes.proximos.map(e=>
   '<li><b>'+e.clube+'</b><br>'+e.data+' às '+e.horario+' — '+e.tipo+
   ' ('+e.local+')</li>').join('');
}).catch(()=>{document.getElementById('placar').textContent=
 'Não consegui ler /api/demo.';});
</script></body></html>
"""
