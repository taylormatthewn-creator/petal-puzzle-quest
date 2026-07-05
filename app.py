import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Petal Puzzle Quest",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #eefbf1 0%, #f5efff 45%, #fff7dc 100%);
    }
    .block-container { padding-top: 1.2rem; max-width: 1250px; }
    .hero {
        padding: 18px 22px;
        border-radius: 24px;
        background: rgba(255,255,255,.72);
        border: 1px solid rgba(115, 90, 170, .18);
        box-shadow: 0 14px 42px rgba(79, 70, 120, .12);
        margin-bottom: 12px;
    }
    .hero h1 { margin: 0 0 6px 0; font-size: 2.3rem; }
    .hero p { margin: 0; font-size: 1.05rem; color: #4b5563; }
    </style>
    <div class="hero">
      <h1>🌸 Petal Puzzle Quest</h1>
      <p>A cozy nature jigsaw puzzle game with harder levels, hints, and a fun mini-game reward after each win.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Game Setup")
    theme = st.selectbox(
        "Puzzle Theme",
        ["Flower Meadow", "Forest Wildlife", "Ocean Animals", "Butterfly Garden", "Mountain Nature"],
    )
    level = st.selectbox(
        "Level",
        list(range(1, 13)),
        format_func=lambda x: f"Level {x}",
    )
    st.caption("Levels grow from 50 pieces to 600 pieces. Higher levels are meant for bigger screens.")
    st.markdown("---")
    st.subheader("How to Play")
    st.write("Drag each piece onto the board. Pieces snap into place when they are close enough. Use hints when stuck.")

piece_counts = [50, 70, 90, 120, 160, 200, 250, 300, 360, 420, 500, 600]
pieces = piece_counts[level - 1]

html = r'''
<div id="game-wrap">
  <div class="topbar">
    <div>
      <div class="eyebrow">Current Quest</div>
      <div class="title"><span id="themeLabel"></span> · <span id="levelLabel"></span></div>
    </div>
    <div class="stats">
      <span id="pieceStat"></span>
      <span id="placedStat">Placed: 0</span>
      <span id="timerStat">Time: 0:00</span>
    </div>
  </div>

  <div class="controls">
    <button id="shuffleBtn">🔀 Shuffle</button>
    <button id="hintBtn">💡 Hint</button>
    <button id="previewBtn">🖼️ Preview</button>
    <button id="resetBtn">🔁 Reset Progress</button>
  </div>

  <div id="message" class="message">Drag the pieces from the tray onto the puzzle board.</div>

  <div class="stage">
    <canvas id="board" width="1060" height="690"></canvas>
  </div>

  <div id="winPanel" class="win-panel hidden">
    <div class="win-card">
      <h2>🎉 Puzzle Complete!</h2>
      <p>You unlocked the reward mini-game: <b>Butterfly Bloom Dash</b>.</p>
      <p>Catch butterflies and flowers before time runs out!</p>
      <button id="miniStart">Play Mini-Game</button>
      <button id="nextLevel">Next Level ➜</button>
    </div>
  </div>

  <div id="miniPanel" class="mini-panel hidden">
    <div class="mini-card">
      <div class="mini-head">
        <h2>🦋 Butterfly Bloom Dash</h2>
        <div><span id="miniScore">Score: 0</span> · <span id="miniTime">20</span>s</div>
      </div>
      <canvas id="miniCanvas" width="800" height="450"></canvas>
      <button id="closeMini">Back to Puzzle</button>
    </div>
  </div>
</div>

<style>
#game-wrap { font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; color: #253044; }
.topbar, .controls, .stage, .message { max-width: 1120px; margin: 0 auto; }
.topbar { display:flex; justify-content:space-between; gap:18px; align-items:center; padding:16px 18px; border-radius:22px; background:rgba(255,255,255,.82); box-shadow:0 12px 30px rgba(70,70,120,.12); border:1px solid rgba(120,100,180,.15); }
.eyebrow { color:#6b7280; font-size:12px; text-transform:uppercase; letter-spacing:.12em; font-weight:800; }
.title { font-size:24px; font-weight:900; color:#26314f; }
.stats { display:flex; flex-wrap:wrap; gap:9px; justify-content:flex-end; }
.stats span { background:#f0f7ff; padding:9px 12px; border-radius:999px; font-weight:800; color:#31546f; border:1px solid #d8ecff; }
.controls { display:flex; gap:10px; flex-wrap:wrap; margin-top:12px; }
button { border:0; background:linear-gradient(135deg,#7c6ee6,#4fb8a8); color:white; padding:11px 15px; border-radius:14px; font-weight:900; cursor:pointer; box-shadow:0 9px 18px rgba(73,97,166,.22); }
button:hover { transform: translateY(-1px); filter:brightness(1.04); }
.message { margin-top:12px; padding:12px 16px; background:rgba(255,255,255,.72); border:1px solid rgba(120,100,180,.13); border-radius:18px; color:#475569; font-weight:700; }
.stage { margin-top:12px; background:rgba(255,255,255,.76); border:1px solid rgba(93,88,160,.14); border-radius:26px; padding:14px; box-shadow:0 18px 48px rgba(70,70,120,.14); overflow:auto; }
#board { width:100%; max-width:1060px; height:auto; display:block; margin:0 auto; border-radius:18px; background:#f8fafc; }
.win-panel, .mini-panel { position:fixed; inset:0; display:flex; justify-content:center; align-items:center; background:rgba(30,41,59,.46); z-index:20; padding:24px; }
.hidden { display:none !important; }
.win-card, .mini-card { background:linear-gradient(135deg,#ffffff,#fff7e8); border-radius:28px; padding:26px; width:min(760px, 95vw); box-shadow:0 22px 80px rgba(15,23,42,.3); border:1px solid rgba(255,255,255,.8); text-align:center; }
.win-card h2, .mini-card h2 { margin:0 0 10px 0; color:#26314f; font-size:34px; }
.mini-card { width:min(900px, 96vw); }
.mini-head { display:flex; justify-content:space-between; align-items:center; gap:12px; font-weight:900; margin-bottom:10px; }
#miniCanvas { width:100%; height:auto; border-radius:18px; background:linear-gradient(#c9f6ff,#fff6d7); box-shadow: inset 0 0 0 2px rgba(255,255,255,.6); cursor:crosshair; }
</style>

<script>
const CONFIG = { pieces: __PIECES__, level: __LEVEL__, theme: "__THEME__" };
const canvas = document.getElementById('board');
const ctx = canvas.getContext('2d');
const W = canvas.width, H = canvas.height;
const boardX = 30, boardY = 40, boardW = 660, boardH = 560;
const trayX = 720, trayY = 40, trayW = 310, trayH = 560;
let cols, rows, pw, ph, pieces = [], placed = 0, dragging = null, offsetX = 0, offsetY = 0;
let startTime = Date.now(), timerInt = null, preview = false, hintUntil = 0;
const storageKey = `petalPuzzle_${CONFIG.level}_${CONFIG.theme}`;

document.getElementById('themeLabel').textContent = CONFIG.theme;
document.getElementById('levelLabel').textContent = `Level ${CONFIG.level}`;
document.getElementById('pieceStat').textContent = `Pieces: ${CONFIG.pieces}`;

function gridFor(n) {
  let best = {c:10, r:5, diff:999};
  for (let c=5; c<=30; c++) {
    let r = Math.ceil(n/c);
    let ratio = c/r;
    let diff = Math.abs(ratio - 1.18) + Math.abs(c*r-n)/n;
    if (diff < best.diff) best = {c, r, diff};
  }
  return best;
}

function drawNatureImage(x,y,w,h) {
  const g = ctx.createLinearGradient(x,y,x,y+h);
  if (CONFIG.theme.includes('Ocean')) { g.addColorStop(0,'#8be9ff'); g.addColorStop(.5,'#58c2ee'); g.addColorStop(1,'#1d79b5'); }
  else if (CONFIG.theme.includes('Forest')) { g.addColorStop(0,'#bff7cf'); g.addColorStop(.55,'#72c98b'); g.addColorStop(1,'#2f7d4d'); }
  else if (CONFIG.theme.includes('Mountain')) { g.addColorStop(0,'#bfe4ff'); g.addColorStop(.55,'#e8edf2'); g.addColorStop(1,'#8ccf8c'); }
  else { g.addColorStop(0,'#c7f9ff'); g.addColorStop(.62,'#ffe1ef'); g.addColorStop(1,'#9ee6a8'); }
  ctx.fillStyle = g; ctx.fillRect(x,y,w,h);
  // sun / moon
  ctx.fillStyle = '#fff3a3'; ctx.beginPath(); ctx.arc(x+w*.82,y+h*.18,48,0,Math.PI*2); ctx.fill();
  // hills / waves
  if (CONFIG.theme.includes('Ocean')) {
    for(let i=0;i<7;i++){ ctx.fillStyle = i%2?'rgba(255,255,255,.36)':'rgba(9,107,158,.22)'; ctx.beginPath(); ctx.ellipse(x+w*(.15*i), y+h*(.68+.04*(i%3)), 140, 24, 0, 0, Math.PI*2); ctx.fill(); }
    ['🐢','🐬','🐠','🦀','🐳','⭐'].forEach((e,i)=>drawEmoji(e,x+80+i*92,y+185+(i%2)*110,52));
  } else if (CONFIG.theme.includes('Forest')) {
    for(let i=0;i<8;i++){ drawTree(x+40+i*82,y+330+(i%3)*22,70); }
    ['🦊','🦌','🐿️','🦉','🐇'].forEach((e,i)=>drawEmoji(e,x+85+i*110,y+230+(i%2)*115,56));
  } else if (CONFIG.theme.includes('Butterfly')) {
    for(let i=0;i<10;i++){ drawFlower(x+50+i*61,y+410+Math.sin(i)*35,30); }
    ['🦋','🌼','🦋','🌷','🐝','🦋'].forEach((e,i)=>drawEmoji(e,x+90+i*85,y+150+(i%2)*125,54));
  } else if (CONFIG.theme.includes('Mountain')) {
    drawMountain(x+40,y+350,250,260); drawMountain(x+230,y+380,310,330); drawMountain(x+480,y+360,230,260);
    ['🦅','🐻','🌲','🦌','🌻'].forEach((e,i)=>drawEmoji(e,x+90+i*112,y+210+(i%2)*120,56));
  } else {
    for(let i=0;i<12;i++){ drawFlower(x+35+i*55,y+390+Math.sin(i*1.7)*45,28); }
    ['🌸','🌻','🐞','🦋','🌺','🐝','🌼'].forEach((e,i)=>drawEmoji(e,x+55+i*85,y+160+(i%2)*110,54));
  }
  // sparkle texture
  for(let i=0;i<90;i++){ ctx.fillStyle = `rgba(255,255,255,${.15+Math.random()*.22})`; ctx.beginPath(); ctx.arc(x+Math.random()*w,y+Math.random()*h,Math.random()*2.2,0,Math.PI*2); ctx.fill(); }
}
function drawEmoji(e,x,y,s){ ctx.font = `${s}px serif`; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillText(e,x,y); }
function drawFlower(x,y,s){ ctx.save(); ctx.translate(x,y); for(let i=0;i<6;i++){ ctx.rotate(Math.PI/3); ctx.fillStyle='#ff7db8'; ctx.beginPath(); ctx.ellipse(s*.45,0,s*.35,s*.18,0,0,Math.PI*2); ctx.fill(); } ctx.fillStyle='#ffe36e'; ctx.beginPath(); ctx.arc(0,0,s*.2,0,Math.PI*2); ctx.fill(); ctx.restore(); }
function drawTree(x,y,s){ ctx.fillStyle='#7a4e2e'; ctx.fillRect(x-5,y,s*.13,s*.5); ctx.fillStyle='#257a45'; ctx.beginPath(); ctx.moveTo(x,y-s*.65); ctx.lineTo(x-s*.42,y+s*.1); ctx.lineTo(x+s*.42,y+s*.1); ctx.closePath(); ctx.fill(); }
function drawMountain(x,y,w,h){ ctx.fillStyle='rgba(87,104,122,.72)'; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+w*.5,y-h); ctx.lineTo(x+w,y); ctx.closePath(); ctx.fill(); ctx.fillStyle='rgba(255,255,255,.86)'; ctx.beginPath(); ctx.moveTo(x+w*.5,y-h); ctx.lineTo(x+w*.36,y-h*.62); ctx.lineTo(x+w*.64,y-h*.62); ctx.closePath(); ctx.fill(); }

function buildPieces() {
  const g = gridFor(CONFIG.pieces); cols = g.c; rows = g.r;
  pw = boardW / cols; ph = boardH / rows;
  pieces = []; placed = 0;
  for (let r=0; r<rows; r++) for (let c=0; c<cols; c++) {
    const idx = r*cols+c; if (idx >= CONFIG.pieces) continue;
    pieces.push({id:idx, c, r, correctX:boardX+c*pw, correctY:boardY+r*ph, x:trayX + Math.random()*(trayW-pw), y:trayY + Math.random()*(trayH-ph), placed:false});
  }
}
function save(){ localStorage.setItem(storageKey, JSON.stringify(pieces.map(p=>({id:p.id,x:p.x,y:p.y,placed:p.placed})))); }
function load(){ try { const saved = JSON.parse(localStorage.getItem(storageKey)||'null'); if(!saved) return; for(const s of saved){ const p=pieces.find(z=>z.id===s.id); if(p){p.x=s.x;p.y=s.y;p.placed=s.placed;}} placed=pieces.filter(p=>p.placed).length; } catch(e){} }
function shuffle(){ for(const p of pieces){ if(!p.placed){ p.x=trayX+Math.random()*(trayW-pw); p.y=trayY+Math.random()*(trayH-ph); } } save(); draw(); }

function drawPiece(p) {
  ctx.save(); ctx.beginPath(); roundedRect(p.x,p.y,pw,ph,Math.min(10,pw*.18)); ctx.clip();
  // draw original picture offset so each piece shows its slice
  drawNatureImage(boardX - p.c*pw + p.x - boardX, boardY - p.r*ph + p.y - boardY, boardW, boardH);
  ctx.restore();
  ctx.lineWidth = p.placed ? 1 : 2; ctx.strokeStyle = p.placed ? 'rgba(255,255,255,.55)' : 'rgba(55,65,81,.42)'; roundedRect(p.x,p.y,pw,ph,Math.min(10,pw*.18)); ctx.stroke();
}
function roundedRect(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
function draw() {
  ctx.clearRect(0,0,W,H);
  // board/tray backgrounds
  ctx.fillStyle='#ffffff'; roundedRect(boardX-8,boardY-8,boardW+16,boardH+16,18); ctx.fill();
  ctx.strokeStyle='rgba(89,105,140,.18)'; ctx.lineWidth=2; ctx.stroke();
  ctx.fillStyle='rgba(255,255,255,.65)'; roundedRect(trayX-12,trayY-8,trayW+24,trayH+16,18); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#475569'; ctx.font='bold 18px system-ui'; ctx.fillText('Puzzle Board', boardX+18, boardY-16); ctx.fillText('Piece Tray', trayX+14, trayY-16);

  if (preview || Date.now() < hintUntil) { ctx.globalAlpha = .24; drawNatureImage(boardX,boardY,boardW,boardH); ctx.globalAlpha = 1; }
  // grid
  ctx.strokeStyle='rgba(148,163,184,.23)'; ctx.lineWidth=1;
  for(let c=0;c<=cols;c++){ ctx.beginPath(); ctx.moveTo(boardX+c*pw,boardY); ctx.lineTo(boardX+c*pw,boardY+boardH); ctx.stroke(); }
  for(let r=0;r<=rows;r++){ ctx.beginPath(); ctx.moveTo(boardX,boardY+r*ph); ctx.lineTo(boardX+boardW,boardY+r*ph); ctx.stroke(); }
  // unplaced first, placed next looks cleaner
  pieces.filter(p=>p.placed).forEach(drawPiece); pieces.filter(p=>!p.placed && p!==dragging).forEach(drawPiece); if(dragging) drawPiece(dragging);
  document.getElementById('placedStat').textContent = `Placed: ${placed}`;
}
function pos(evt){ const rect=canvas.getBoundingClientRect(); const clientX=evt.touches?evt.touches[0].clientX:evt.clientX; const clientY=evt.touches?evt.touches[0].clientY:evt.clientY; return {x:(clientX-rect.left)*canvas.width/rect.width, y:(clientY-rect.top)*canvas.height/rect.height}; }
function pointerDown(evt){ const m=pos(evt); for(let i=pieces.length-1;i>=0;i--){ const p=pieces[i]; if(!p.placed && m.x>=p.x && m.x<=p.x+pw && m.y>=p.y && m.y<=p.y+ph){ dragging=p; offsetX=m.x-p.x; offsetY=m.y-p.y; pieces.splice(i,1); pieces.push(p); evt.preventDefault(); return; } } }
function pointerMove(evt){ if(!dragging) return; const m=pos(evt); dragging.x=m.x-offsetX; dragging.y=m.y-offsetY; draw(); evt.preventDefault(); }
function pointerUp(evt){ if(!dragging) return; const dx=dragging.x-dragging.correctX, dy=dragging.y-dragging.correctY; const snap = Math.max(16, Math.min(pw,ph)*.34); if(Math.hypot(dx,dy)<snap){ dragging.x=dragging.correctX; dragging.y=dragging.correctY; dragging.placed=true; placed++; document.getElementById('message').textContent = 'Nice! That piece snapped into place.'; if(placed===pieces.length) win(); } else if(Date.now()-startTime > 25000) { document.getElementById('message').textContent = 'Need help? Try the Hint button to briefly show the picture.'; }
  dragging=null; save(); draw(); evt.preventDefault(); }
function win(){ localStorage.setItem(`petalPuzzle_level_${CONFIG.level}_complete`, 'yes'); document.getElementById('winPanel').classList.remove('hidden'); }
function updateTimer(){ const sec=Math.floor((Date.now()-startTime)/1000); document.getElementById('timerStat').textContent = `Time: ${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}`; }

canvas.addEventListener('mousedown', pointerDown); canvas.addEventListener('mousemove', pointerMove); window.addEventListener('mouseup', pointerUp);
canvas.addEventListener('touchstart', pointerDown, {passive:false}); canvas.addEventListener('touchmove', pointerMove, {passive:false}); canvas.addEventListener('touchend', pointerUp, {passive:false});
document.getElementById('shuffleBtn').onclick = shuffle;
document.getElementById('hintBtn').onclick = () => { hintUntil = Date.now()+5000; document.getElementById('message').textContent='Hint shown for 5 seconds. Match colors and shapes near the faint picture.'; draw(); };
document.getElementById('previewBtn').onclick = () => { preview=!preview; document.getElementById('previewBtn').textContent = preview ? '🙈 Hide Preview' : '🖼️ Preview'; draw(); };
document.getElementById('resetBtn').onclick = () => { localStorage.removeItem(storageKey); buildPieces(); save(); draw(); };
document.getElementById('nextLevel').onclick = () => { document.getElementById('message').textContent='Choose the next level from the sidebar.'; document.getElementById('winPanel').classList.add('hidden'); };

// Mini-game
const miniPanel=document.getElementById('miniPanel'), miniCanvas=document.getElementById('miniCanvas'), mctx=miniCanvas.getContext('2d');
let miniItems=[], miniScore=0, miniLeft=20, miniInt=null;
function spawnMini(){ miniItems=[]; for(let i=0;i<12;i++){ miniItems.push({x:40+Math.random()*720,y:50+Math.random()*340,r:18+Math.random()*14,emoji:Math.random()>.5?'🦋':'🌸'}); } }
function drawMini(){ mctx.clearRect(0,0,800,450); const grad=mctx.createLinearGradient(0,0,0,450); grad.addColorStop(0,'#bff4ff'); grad.addColorStop(1,'#fff1be'); mctx.fillStyle=grad; mctx.fillRect(0,0,800,450); for(let i=0;i<18;i++){ drawMiniFlower(30+i*45,410+Math.sin(i)*8); } miniItems.forEach(it=>{ mctx.font=`${it.r*2}px serif`; mctx.textAlign='center'; mctx.textBaseline='middle'; mctx.fillText(it.emoji,it.x,it.y); }); }
function drawMiniFlower(x,y){ mctx.fillStyle='#7fcf86'; mctx.fillRect(x,y-25,4,25); mctx.font='28px serif'; mctx.fillText('🌼',x+2,y-28); }
function startMini(){ miniScore=0; miniLeft=20; spawnMini(); document.getElementById('miniScore').textContent='Score: 0'; document.getElementById('miniTime').textContent='20'; miniPanel.classList.remove('hidden'); drawMini(); clearInterval(miniInt); miniInt=setInterval(()=>{ miniLeft--; document.getElementById('miniTime').textContent=miniLeft; if(miniLeft<=0){ clearInterval(miniInt); mctx.fillStyle='rgba(255,255,255,.88)'; mctx.fillRect(210,170,380,95); mctx.fillStyle='#26314f'; mctx.font='bold 30px system-ui'; mctx.fillText(`Great job! Score: ${miniScore}`,400,225); } },1000); }
miniCanvas.addEventListener('click', e=>{ const rect=miniCanvas.getBoundingClientRect(); const x=(e.clientX-rect.left)*800/rect.width, y=(e.clientY-rect.top)*450/rect.height; for(let i=miniItems.length-1;i>=0;i--){ const it=miniItems[i]; if(Math.hypot(x-it.x,y-it.y)<it.r+18){ miniScore+= it.emoji==='🦋'?2:1; miniItems.splice(i,1); document.getElementById('miniScore').textContent=`Score: ${miniScore}`; if(miniItems.length<5) miniItems.push({x:40+Math.random()*720,y:50+Math.random()*340,r:18+Math.random()*14,emoji:Math.random()>.5?'🦋':'🌸'}); drawMini(); break; } } });
document.getElementById('miniStart').onclick=startMini; document.getElementById('closeMini').onclick=()=>{ miniPanel.classList.add('hidden'); clearInterval(miniInt); };

buildPieces(); load(); draw(); timerInt=setInterval(()=>{updateTimer(); if(Date.now()<hintUntil) draw();},500);
</script>
'''
html = html.replace("__PIECES__", str(pieces)).replace("__LEVEL__", str(level)).replace("__THEME__", theme)

components.html(html, height=960, scrolling=True)

st.markdown("---")
st.subheader("Parent / Builder Notes")
st.write(
    "This prototype uses a custom HTML canvas inside Streamlit so the puzzle can support drag-and-drop pieces, snapping, hints, saved progress, and a mini-game reward."
)
st.info(
    "Future upgrades: real interlocking jigsaw shapes, user-uploaded images, sound effects, badges, profiles, and a level editor."
)
