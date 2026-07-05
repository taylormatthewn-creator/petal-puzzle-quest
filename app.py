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
    .block-container { padding-top: 1.2rem; max-width: 1320px; }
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
      <p>A cozy nature jigsaw puzzle game with harder levels, hints, a reference photo, and fun mini-game rewards.</p>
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
    st.write("Look at the target photo, then drag pieces from the tray to the board. Pieces snap into place when close enough. Use hints when stuck.")
    st.markdown("---")
    st.subheader("Level Style")
    st.write("Levels 1–9 use beginner-friendly tile pieces. Levels 10+ unlock interlocking jigsaw-style pieces.")

piece_counts = [50, 70, 90, 120, 160, 200, 250, 300, 360, 420, 500, 600]
pieces = piece_counts[level - 1]
advanced_pieces = level >= 10

html = r'''
<div id="game-wrap">
  <div class="topbar">
    <div>
      <div class="eyebrow">Current Quest</div>
      <div class="title"><span id="themeLabel"></span> · <span id="levelLabel"></span></div>
    </div>
    <div class="stats">
      <span id="pieceStat"></span>
      <span id="styleStat"></span>
      <span id="placedStat">Placed: 0</span>
      <span id="timerStat">Time: 0:00</span>
    </div>
  </div>

  <div class="play-layout">
    <aside class="side-card">
      <div class="side-title">🖼️ Target Photo</div>
      <canvas id="referenceCanvas" width="360" height="305"></canvas>
      <p class="side-note">Use this picture as your guide while you solve the puzzle.</p>
      <div class="side-title small">💡 Hint Rules</div>
      <p class="side-note">Press Hint to briefly show the image on the board. After 25 seconds, the game will remind you if you seem stuck.</p>
      <div class="side-title small">🎮 Reward Mini-Game</div>
      <p class="side-note">Finish the puzzle to unlock a mini-game. Each mini-game now explains the goal, controls, score, and timer before it starts.</p>
    </aside>

    <main class="main-card">
      <div class="controls">
        <button id="shuffleBtn">🔀 Shuffle</button>
        <button id="hintBtn">💡 Hint</button>
        <button id="previewBtn">🖼️ Board Preview</button>
        <button id="resetBtn">🔁 Reset Progress</button>
      </div>

      <div id="message" class="message">Start by matching colors and objects from the target photo. Drag pieces from the tray onto the board.</div>

      <div class="stage">
        <canvas id="board" width="1060" height="690"></canvas>
      </div>
    </main>
  </div>

  <div id="winPanel" class="win-panel hidden">
    <div class="win-card">
      <h2>🎉 Puzzle Complete!</h2>
      <p>You unlocked the reward mini-game: <b>Butterfly Bloom Dash</b>.</p>
      <div class="instruction-box">
        <h3>How the mini-game works</h3>
        <p><b>Goal:</b> collect as many butterflies and flowers as you can before time runs out.</p>
        <p><b>Controls:</b> click or tap each butterfly/flower that appears.</p>
        <p><b>Scoring:</b> butterflies are worth 2 points, flowers are worth 1 point.</p>
        <p><b>Timer:</b> you get 20 seconds.</p>
      </div>
      <button id="miniStart">Play Mini-Game</button>
      <button id="nextLevel">Next Level ➜</button>
    </div>
  </div>

  <div id="miniPanel" class="mini-panel hidden">
    <div class="mini-card">
      <div id="miniIntro" class="mini-intro">
        <h2>🦋 Butterfly Bloom Dash</h2>
        <div class="instruction-box left">
          <h3>Instructions</h3>
          <p><b>Goal:</b> catch butterflies and flowers before the timer reaches zero.</p>
          <p><b>How to play:</b> click or tap the butterflies and flowers on the meadow.</p>
          <p><b>Score:</b> 🦋 = 2 points, 🌸 = 1 point.</p>
          <p><b>Tip:</b> butterflies are worth more, so grab those first!</p>
        </div>
        <button id="miniBegin">Start 20-Second Game</button>
      </div>
      <div id="miniGameArea" class="hidden">
        <div class="mini-head">
          <h2>🦋 Butterfly Bloom Dash</h2>
          <div><span id="miniScore">Score: 0</span> · <span id="miniTime">20</span>s</div>
        </div>
        <canvas id="miniCanvas" width="800" height="450"></canvas>
        <button id="closeMini">Back to Puzzle</button>
      </div>
    </div>
  </div>
</div>

<style>
#game-wrap { font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; color: #253044; }
.topbar { max-width: 1240px; margin: 0 auto; display:flex; justify-content:space-between; gap:18px; align-items:center; padding:16px 18px; border-radius:22px; background:rgba(255,255,255,.82); box-shadow:0 12px 30px rgba(70,70,120,.12); border:1px solid rgba(120,100,180,.15); }
.eyebrow { color:#6b7280; font-size:12px; text-transform:uppercase; letter-spacing:.12em; font-weight:800; }
.title { font-size:24px; font-weight:900; color:#26314f; }
.stats { display:flex; flex-wrap:wrap; gap:9px; justify-content:flex-end; }
.stats span { background:#f0f7ff; padding:9px 12px; border-radius:999px; font-weight:800; color:#31546f; border:1px solid #d8ecff; }
.play-layout { max-width:1240px; margin:14px auto 0; display:grid; grid-template-columns: 310px 1fr; gap:14px; align-items:start; }
.side-card, .main-card { background:rgba(255,255,255,.76); border:1px solid rgba(93,88,160,.14); border-radius:26px; box-shadow:0 18px 48px rgba(70,70,120,.14); }
.side-card { padding:14px; position:sticky; top:10px; }
.side-title { font-size:18px; font-weight:950; color:#26314f; margin:3px 0 9px; }
.side-title.small { font-size:15px; margin-top:14px; }
.side-note { color:#475569; font-weight:700; line-height:1.35; margin:8px 0 0; }
#referenceCanvas { width:100%; height:auto; display:block; border-radius:18px; background:#f8fafc; box-shadow: inset 0 0 0 2px rgba(255,255,255,.7); }
.main-card { padding:12px; overflow:auto; }
.controls { display:flex; gap:10px; flex-wrap:wrap; }
button { border:0; background:linear-gradient(135deg,#7c6ee6,#4fb8a8); color:white; padding:11px 15px; border-radius:14px; font-weight:900; cursor:pointer; box-shadow:0 9px 18px rgba(73,97,166,.22); }
button:hover { transform: translateY(-1px); filter:brightness(1.04); }
.message { margin-top:12px; padding:12px 16px; background:rgba(255,255,255,.72); border:1px solid rgba(120,100,180,.13); border-radius:18px; color:#475569; font-weight:750; }
.stage { margin-top:12px; background:rgba(255,255,255,.76); border:1px solid rgba(93,88,160,.14); border-radius:22px; padding:12px; overflow:auto; }
#board { width:100%; max-width:1060px; height:auto; display:block; margin:0 auto; border-radius:18px; background:#f8fafc; }
.win-panel, .mini-panel { position:fixed; inset:0; display:flex; justify-content:center; align-items:center; background:rgba(30,41,59,.46); z-index:20; padding:24px; }
.hidden { display:none !important; }
.win-card, .mini-card { background:linear-gradient(135deg,#ffffff,#fff7e8); border-radius:28px; padding:26px; width:min(790px, 95vw); box-shadow:0 22px 80px rgba(15,23,42,.3); border:1px solid rgba(255,255,255,.8); text-align:center; }
.win-card h2, .mini-card h2 { margin:0 0 10px 0; color:#26314f; font-size:34px; }
.instruction-box { text-align:left; background:#f7fbff; border:1px solid #d9ecff; border-radius:18px; padding:14px 16px; margin:16px auto; color:#334155; max-width:640px; }
.instruction-box h3 { margin:0 0 8px; color:#26314f; }
.instruction-box p { margin:6px 0; font-weight:700; }
.mini-card { width:min(900px, 96vw); }
.mini-head { display:flex; justify-content:space-between; align-items:center; gap:12px; font-weight:900; margin-bottom:10px; }
#miniCanvas { width:100%; height:auto; border-radius:18px; background:linear-gradient(#c9f6ff,#fff6d7); box-shadow: inset 0 0 0 2px rgba(255,255,255,.6); cursor:crosshair; }
@media(max-width: 950px) { .play-layout { grid-template-columns:1fr; } .side-card { position:static; } }
</style>

<script>
const CONFIG = { pieces: __PIECES__, level: __LEVEL__, theme: "__THEME__", advanced: __ADVANCED__ };
const canvas = document.getElementById('board');
const ctx = canvas.getContext('2d');
const refCanvas = document.getElementById('referenceCanvas');
const refCtx = refCanvas.getContext('2d');
const imageCanvas = document.createElement('canvas');
const imageCtx = imageCanvas.getContext('2d');
imageCanvas.width = 660; imageCanvas.height = 560;

const W = canvas.width, H = canvas.height;
const boardX = 30, boardY = 40, boardW = 660, boardH = 560;
const trayX = 720, trayY = 40, trayW = 310, trayH = 560;
let cols, rows, pw, ph, tab, pieces = [], placed = 0, dragging = null, offsetX = 0, offsetY = 0;
let startTime = Date.now(), timerInt = null, preview = false, hintUntil = 0;
const storageKey = `petalPuzzle_v2_${CONFIG.level}_${CONFIG.theme}`;

const rand = (() => { let seed = 123456 + CONFIG.level * 971 + CONFIG.theme.length * 37; return () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; })();

document.getElementById('themeLabel').textContent = CONFIG.theme;
document.getElementById('levelLabel').textContent = `Level ${CONFIG.level}`;
document.getElementById('pieceStat').textContent = `Pieces: ${CONFIG.pieces}`;
document.getElementById('styleStat').textContent = CONFIG.advanced ? 'Interlocking: On' : 'Beginner Tiles';

function gridFor(n) {
  let best = {c:10, r:5, diff:999};
  for (let c=5; c<=32; c++) {
    let r = Math.ceil(n/c);
    let ratio = c/r;
    let diff = Math.abs(ratio - 1.18) + Math.abs(c*r-n)/n;
    if (diff < best.diff) best = {c, r, diff};
  }
  return best;
}

function drawPuzzleArt(targetCtx, x, y, w, h) {
  const g = targetCtx.createLinearGradient(x,y,x,y+h);
  if (CONFIG.theme.includes('Ocean')) { g.addColorStop(0,'#8be9ff'); g.addColorStop(.5,'#58c2ee'); g.addColorStop(1,'#1d79b5'); }
  else if (CONFIG.theme.includes('Forest')) { g.addColorStop(0,'#bff7cf'); g.addColorStop(.55,'#72c98b'); g.addColorStop(1,'#2f7d4d'); }
  else if (CONFIG.theme.includes('Mountain')) { g.addColorStop(0,'#bfe4ff'); g.addColorStop(.55,'#e8edf2'); g.addColorStop(1,'#8ccf8c'); }
  else { g.addColorStop(0,'#c7f9ff'); g.addColorStop(.62,'#ffe1ef'); g.addColorStop(1,'#9ee6a8'); }
  targetCtx.fillStyle = g; targetCtx.fillRect(x,y,w,h);
  targetCtx.fillStyle = '#fff3a3'; targetCtx.beginPath(); targetCtx.arc(x+w*.82,y+h*.18,Math.max(22,w*.073),0,Math.PI*2); targetCtx.fill();
  if (CONFIG.theme.includes('Ocean')) {
    for(let i=0;i<7;i++){ targetCtx.fillStyle = i%2?'rgba(255,255,255,.36)':'rgba(9,107,158,.22)'; targetCtx.beginPath(); targetCtx.ellipse(x+w*(.08+.14*i), y+h*(.68+.04*(i%3)), w*.21, h*.043, 0, 0, Math.PI*2); targetCtx.fill(); }
    ['🐢','🐬','🐠','🦀','🐳','⭐'].forEach((e,i)=>drawEmoji(targetCtx,e,x+w*(.12+i*.14),y+h*(.34+(i%2)*.2),w*.08));
  } else if (CONFIG.theme.includes('Forest')) {
    for(let i=0;i<8;i++){ drawTree(targetCtx,x+w*(.06+i*.12),y+h*(.63+(i%3)*.04),w*.105); }
    ['🦊','🦌','🐿️','🦉','🐇'].forEach((e,i)=>drawEmoji(targetCtx,e,x+w*(.13+i*.17),y+h*(.43+(i%2)*.2),w*.085));
  } else if (CONFIG.theme.includes('Butterfly')) {
    for(let i=0;i<10;i++){ drawFlower(targetCtx,x+w*(.08+i*.09),y+h*(.73+Math.sin(i)*.06),w*.045); }
    ['🦋','🌼','🦋','🌷','🐝','🦋'].forEach((e,i)=>drawEmoji(targetCtx,e,x+w*(.14+i*.13),y+h*(.28+(i%2)*.22),w*.082));
  } else if (CONFIG.theme.includes('Mountain')) {
    drawMountain(targetCtx,x+w*.06,y+h*.63,w*.38,h*.46); drawMountain(targetCtx,x+w*.35,y+h*.68,w*.47,h*.59); drawMountain(targetCtx,x+w*.73,y+h*.64,w*.35,h*.46);
    ['🦅','🐻','🌲','🦌','🌻'].forEach((e,i)=>drawEmoji(targetCtx,e,x+w*(.14+i*.17),y+h*(.38+(i%2)*.21),w*.085));
  } else {
    for(let i=0;i<12;i++){ drawFlower(targetCtx,x+w*(.05+i*.083),y+h*(.70+Math.sin(i*1.7)*.08),w*.043); }
    ['🌸','🌻','🐞','🦋','🌺','🐝','🌼'].forEach((e,i)=>drawEmoji(targetCtx,e,x+w*(.08+i*.13),y+h*(.29+(i%2)*.2),w*.082));
  }
  // deterministic sparkle texture
  let localSeed = 999 + CONFIG.level * 17 + CONFIG.theme.length * 31;
  function localRand(){ localSeed = (localSeed * 1103515245 + 12345) & 0x7fffffff; return localSeed / 0x7fffffff; }
  for(let i=0;i<90;i++){ targetCtx.fillStyle = `rgba(255,255,255,${.15+localRand()*.22})`; targetCtx.beginPath(); targetCtx.arc(x+localRand()*w,y+localRand()*h,localRand()*2.2,0,Math.PI*2); targetCtx.fill(); }
}
function drawEmoji(t,e,x,y,s){ t.font = `${s}px serif`; t.textAlign='center'; t.textBaseline='middle'; t.fillText(e,x,y); }
function drawFlower(t,x,y,s){ t.save(); t.translate(x,y); for(let i=0;i<6;i++){ t.rotate(Math.PI/3); t.fillStyle='#ff7db8'; t.beginPath(); t.ellipse(s*.45,0,s*.35,s*.18,0,0,Math.PI*2); t.fill(); } t.fillStyle='#ffe36e'; t.beginPath(); t.arc(0,0,s*.2,0,Math.PI*2); t.fill(); t.restore(); }
function drawTree(t,x,y,s){ t.fillStyle='#7a4e2e'; t.fillRect(x-5,y,s*.13,s*.5); t.fillStyle='#257a45'; t.beginPath(); t.moveTo(x,y-s*.65); t.lineTo(x-s*.42,y+s*.1); t.lineTo(x+s*.42,y+s*.1); t.closePath(); t.fill(); }
function drawMountain(t,x,y,w,h){ t.fillStyle='rgba(87,104,122,.72)'; t.beginPath(); t.moveTo(x,y); t.lineTo(x+w*.5,y-h); t.lineTo(x+w,y); t.closePath(); t.fill(); t.fillStyle='rgba(255,255,255,.86)'; t.beginPath(); t.moveTo(x+w*.5,y-h); t.lineTo(x+w*.36,y-h*.62); t.lineTo(x+w*.64,y-h*.62); t.closePath(); t.fill(); }

function makeMasterImage(){
  imageCtx.clearRect(0,0,boardW,boardH);
  drawPuzzleArt(imageCtx,0,0,boardW,boardH);
  refCtx.clearRect(0,0,refCanvas.width,refCanvas.height);
  drawPuzzleArt(refCtx,0,0,refCanvas.width,refCanvas.height);
}

function buildPieces() {
  const g = gridFor(CONFIG.pieces); cols = g.c; rows = g.r;
  pw = boardW / cols; ph = boardH / rows; tab = CONFIG.advanced ? Math.min(pw, ph) * 0.22 : 0;
  pieces = []; placed = 0;
  const edges = [];
  for(let r=0;r<rows;r++){
    edges[r] = [];
    for(let c=0;c<cols;c++){
      const idx = r*cols+c; if(idx >= CONFIG.pieces) continue;
      const top = r===0 ? 0 : -edges[r-1][c].bottom;
      const left = c===0 ? 0 : -edges[r][c-1].right;
      const right = (c===cols-1 || idx+1>=CONFIG.pieces) ? 0 : (rand()>.5 ? 1 : -1);
      const bottom = (r===rows-1 || idx+cols>=CONFIG.pieces) ? 0 : (rand()>.5 ? 1 : -1);
      edges[r][c] = {top,right,bottom,left};
      pieces.push({id:idx, c, r, edges:edges[r][c], correctX:boardX+c*pw, correctY:boardY+r*ph, x:trayX + rand()*(trayW-pw), y:trayY + rand()*(trayH-ph), placed:false});
    }
  }
}
function save(){ localStorage.setItem(storageKey, JSON.stringify(pieces.map(p=>({id:p.id,x:p.x,y:p.y,placed:p.placed})))); }
function load(){ try { const saved = JSON.parse(localStorage.getItem(storageKey)||'null'); if(!saved) return; for(const s of saved){ const p=pieces.find(z=>z.id===s.id); if(p){p.x=s.x;p.y=s.y;p.placed=s.placed;}} placed=pieces.filter(p=>p.placed).length; } catch(e){} }
function shuffle(){ for(const p of pieces){ if(!p.placed){ p.x=trayX+rand()*(trayW-pw); p.y=trayY+rand()*(trayH-ph); } } save(); draw(); }

function piecePath(p, x, y) {
  const e = p.edges;
  const knob = tab;
  ctx.beginPath();
  ctx.moveTo(x, y);
  // top
  if(CONFIG.advanced && e.top!==0){ ctx.lineTo(x+pw*.33,y); ctx.bezierCurveTo(x+pw*.36,y-e.top*knob,x+pw*.64,y-e.top*knob,x+pw*.67,y); ctx.lineTo(x+pw,y); } else ctx.lineTo(x+pw,y);
  // right
  if(CONFIG.advanced && e.right!==0){ ctx.lineTo(x+pw,y+ph*.33); ctx.bezierCurveTo(x+pw+e.right*knob,y+ph*.36,x+pw+e.right*knob,y+ph*.64,x+pw,y+ph*.67); ctx.lineTo(x+pw,y+ph); } else ctx.lineTo(x+pw,y+ph);
  // bottom
  if(CONFIG.advanced && e.bottom!==0){ ctx.lineTo(x+pw*.67,y+ph); ctx.bezierCurveTo(x+pw*.64,y+ph+e.bottom*knob,x+pw*.36,y+ph+e.bottom*knob,x+pw*.33,y+ph); ctx.lineTo(x,y+ph); } else ctx.lineTo(x,y+ph);
  // left
  if(CONFIG.advanced && e.left!==0){ ctx.lineTo(x,y+ph*.67); ctx.bezierCurveTo(x+e.left*knob,y+ph*.64,x+e.left*knob,y+ph*.36,x,y+ph*.33); ctx.lineTo(x,y); } else ctx.lineTo(x,y);
  ctx.closePath();
}

function drawPiece(p) {
  ctx.save();
  piecePath(p, p.x, p.y);
  ctx.clip();
  ctx.drawImage(imageCanvas, p.x - p.correctX, p.y - p.correctY, boardW, boardH);
  ctx.restore();
  ctx.save();
  piecePath(p, p.x, p.y);
  ctx.lineWidth = p.placed ? 1 : 2;
  ctx.strokeStyle = p.placed ? 'rgba(255,255,255,.58)' : 'rgba(55,65,81,.50)';
  ctx.stroke();
  if(!p.placed){ ctx.shadowColor='rgba(15,23,42,.22)'; ctx.shadowBlur=5; ctx.shadowOffsetY=2; }
  ctx.restore();
}
function roundedRect(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
function draw() {
  ctx.clearRect(0,0,W,H);
  ctx.fillStyle='#ffffff'; roundedRect(boardX-8,boardY-8,boardW+16,boardH+16,18); ctx.fill();
  ctx.strokeStyle='rgba(89,105,140,.18)'; ctx.lineWidth=2; ctx.stroke();
  ctx.fillStyle='rgba(255,255,255,.65)'; roundedRect(trayX-12,trayY-8,trayW+24,trayH+16,18); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#475569'; ctx.font='bold 18px system-ui'; ctx.fillText('Puzzle Board', boardX+18, boardY-16); ctx.fillText('Piece Tray', trayX+14, trayY-16);

  if (preview || Date.now() < hintUntil) { ctx.globalAlpha = .24; ctx.drawImage(imageCanvas, boardX, boardY, boardW, boardH); ctx.globalAlpha = 1; }
  ctx.strokeStyle='rgba(148,163,184,.23)'; ctx.lineWidth=1;
  for(let c=0;c<=cols;c++){ ctx.beginPath(); ctx.moveTo(boardX+c*pw,boardY); ctx.lineTo(boardX+c*pw,boardY+boardH); ctx.stroke(); }
  for(let r=0;r<=rows;r++){ ctx.beginPath(); ctx.moveTo(boardX,boardY+r*ph); ctx.lineTo(boardX+boardW,boardY+r*ph); ctx.stroke(); }
  pieces.filter(p=>p.placed).forEach(drawPiece); pieces.filter(p=>!p.placed && p!==dragging).forEach(drawPiece); if(dragging) drawPiece(dragging);
  document.getElementById('placedStat').textContent = `Placed: ${placed}`;
}
function pos(evt){ const rect=canvas.getBoundingClientRect(); const clientX=evt.touches?evt.touches[0].clientX:evt.clientX; const clientY=evt.touches?evt.touches[0].clientY:evt.clientY; return {x:(clientX-rect.left)*canvas.width/rect.width, y:(clientY-rect.top)*canvas.height/rect.height}; }
function hitPiece(p, m){ return m.x >= p.x - tab && m.x <= p.x + pw + tab && m.y >= p.y - tab && m.y <= p.y + ph + tab; }
function pointerDown(evt){ const m=pos(evt); for(let i=pieces.length-1;i>=0;i--){ const p=pieces[i]; if(!p.placed && hitPiece(p,m)){ dragging=p; offsetX=m.x-p.x; offsetY=m.y-p.y; pieces.splice(i,1); pieces.push(p); evt.preventDefault(); return; } } }
function pointerMove(evt){ if(!dragging) return; const m=pos(evt); dragging.x=m.x-offsetX; dragging.y=m.y-offsetY; draw(); evt.preventDefault(); }
function pointerUp(evt){ if(!dragging) return; const dx=dragging.x-dragging.correctX, dy=dragging.y-dragging.correctY; const snap = Math.max(16, Math.min(pw,ph)*.38); if(Math.hypot(dx,dy)<snap){ dragging.x=dragging.correctX; dragging.y=dragging.correctY; dragging.placed=true; placed++; document.getElementById('message').textContent = 'Nice! That piece snapped into place.'; if(placed===pieces.length) win(); } else if(Date.now()-startTime > 25000) { document.getElementById('message').textContent = 'Need help? Try the Hint button or look at the target photo on the left.'; }
  dragging=null; save(); draw(); evt.preventDefault(); }
function win(){ localStorage.setItem(`petalPuzzle_level_${CONFIG.level}_complete`, 'yes'); document.getElementById('winPanel').classList.remove('hidden'); }
function updateTimer(){ const sec=Math.floor((Date.now()-startTime)/1000); document.getElementById('timerStat').textContent = `Time: ${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}`; }

canvas.addEventListener('mousedown', pointerDown); canvas.addEventListener('mousemove', pointerMove); window.addEventListener('mouseup', pointerUp);
canvas.addEventListener('touchstart', pointerDown, {passive:false}); canvas.addEventListener('touchmove', pointerMove, {passive:false}); canvas.addEventListener('touchend', pointerUp, {passive:false});
document.getElementById('shuffleBtn').onclick = shuffle;
document.getElementById('hintBtn').onclick = () => { hintUntil = Date.now()+5000; document.getElementById('message').textContent='Hint shown for 5 seconds. Match colors and objects near the faint picture.'; draw(); };
document.getElementById('previewBtn').onclick = () => { preview=!preview; document.getElementById('previewBtn').textContent = preview ? '🙈 Hide Board Preview' : '🖼️ Board Preview'; draw(); };
document.getElementById('resetBtn').onclick = () => { localStorage.removeItem(storageKey); buildPieces(); save(); draw(); };
document.getElementById('nextLevel').onclick = () => { document.getElementById('message').textContent='Choose the next level from the sidebar.'; document.getElementById('winPanel').classList.add('hidden'); };

// Mini-game
const miniPanel=document.getElementById('miniPanel'), miniCanvas=document.getElementById('miniCanvas'), mctx=miniCanvas.getContext('2d');
let miniItems=[], miniScore=0, miniLeft=20, miniInt=null;
function spawnMini(){ miniItems=[]; for(let i=0;i<12;i++){ miniItems.push({x:40+Math.random()*720,y:50+Math.random()*340,r:18+Math.random()*14,emoji:Math.random()>.5?'🦋':'🌸'}); } }
function drawMini(){ mctx.clearRect(0,0,800,450); const grad=mctx.createLinearGradient(0,0,0,450); grad.addColorStop(0,'#bff4ff'); grad.addColorStop(1,'#fff1be'); mctx.fillStyle=grad; mctx.fillRect(0,0,800,450); for(let i=0;i<18;i++){ drawMiniFlower(30+i*45,410+Math.sin(i)*8); } miniItems.forEach(it=>{ mctx.font=`${it.r*2}px serif`; mctx.textAlign='center'; mctx.textBaseline='middle'; mctx.fillText(it.emoji,it.x,it.y); }); }
function drawMiniFlower(x,y){ mctx.fillStyle='#7fcf86'; mctx.fillRect(x,y-25,4,25); mctx.font='28px serif'; mctx.fillText('🌼',x+2,y-28); }
function openMiniIntro(){ document.getElementById('winPanel').classList.add('hidden'); document.getElementById('miniIntro').classList.remove('hidden'); document.getElementById('miniGameArea').classList.add('hidden'); miniPanel.classList.remove('hidden'); }
function startMini(){ miniScore=0; miniLeft=20; spawnMini(); document.getElementById('miniScore').textContent='Score: 0'; document.getElementById('miniTime').textContent='20'; document.getElementById('miniIntro').classList.add('hidden'); document.getElementById('miniGameArea').classList.remove('hidden'); drawMini(); clearInterval(miniInt); miniInt=setInterval(()=>{ miniLeft--; document.getElementById('miniTime').textContent=miniLeft; if(miniLeft<=0){ clearInterval(miniInt); mctx.fillStyle='rgba(255,255,255,.88)'; mctx.fillRect(175,160,450,115); mctx.fillStyle='#26314f'; mctx.font='bold 30px system-ui'; mctx.textAlign='center'; mctx.fillText(`Great job! Score: ${miniScore}`,400,215); mctx.font='bold 18px system-ui'; mctx.fillText('Press Back to Puzzle when you are ready.',400,248); } },1000); }
miniCanvas.addEventListener('click', e=>{ if(miniLeft<=0) return; const rect=miniCanvas.getBoundingClientRect(); const x=(e.clientX-rect.left)*800/rect.width, y=(e.clientY-rect.top)*450/rect.height; for(let i=miniItems.length-1;i>=0;i--){ const it=miniItems[i]; if(Math.hypot(x-it.x,y-it.y)<it.r+18){ miniScore+= it.emoji==='🦋'?2:1; miniItems.splice(i,1); document.getElementById('miniScore').textContent=`Score: ${miniScore}`; if(miniItems.length<5) miniItems.push({x:40+Math.random()*720,y:50+Math.random()*340,r:18+Math.random()*14,emoji:Math.random()>.5?'🦋':'🌸'}); drawMini(); break; } } });
document.getElementById('miniStart').onclick=openMiniIntro; document.getElementById('miniBegin').onclick=startMini; document.getElementById('closeMini').onclick=()=>{ miniPanel.classList.add('hidden'); clearInterval(miniInt); };

makeMasterImage(); buildPieces(); load(); draw(); timerInt=setInterval(()=>{updateTimer(); if(Date.now()<hintUntil) draw();},500);
</script>
'''
html = html.replace("__PIECES__", str(pieces)).replace("__LEVEL__", str(level)).replace("__THEME__", theme).replace("__ADVANCED__", "true" if advanced_pieces else "false")

components.html(html, height=1030, scrolling=True)

st.markdown("---")
st.subheader("Parent / Builder Notes")
st.write(
    "This version adds a target photo, clearer mini-game instructions, and a level-based piece style progression. Levels 1–9 use beginner-friendly puzzle tiles. Levels 10+ unlock interlocking jigsaw-style pieces."
)
st.info(
    "Future upgrades: more mini-games, user-uploaded images, sound effects, badges, profiles, a level editor, and easier deployment polish."
)
