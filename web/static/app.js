const $ = (id) => document.getElementById(id);
let runData = null;
let animationTimer = null;
let animationIndex = 0;

const descriptions = {
  simple: 'x₁² + x₂² − 1 = 0; x₁ − x₂ = 0',
  paper_case2: 'Hệ phương trình phi tuyến 10 biến — Case Study 2 trong bài báo.',
  paper_case3: 'Hệ tuần hoàn xᵢ · xᵢ₊₁ − 1 = 0 — Case Study 3 trong bài báo.'
};
$('problem').addEventListener('change', () => {
  $('problem-description').textContent = descriptions[$('problem').value] || '';
});

$('run-button').addEventListener('click', runAlgorithm);
$('replay-button').addEventListener('click', replayProgress);

async function runAlgorithm() {
  stopAnimation();
  const button = $('run-button');
  button.disabled = true;
  button.innerHTML = '<span>◌</span> Đang chạy...';
  $('status').textContent = 'ĐANG TÍNH';
  $('chart-empty').style.display = 'grid';
  $('chart-empty').textContent = 'Python đang thực thi thuật toán SLC...';
  try {
    const response = await fetch('/api/run', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        problem: $('problem').value,
        seasons: Number($('seasons').value),
        teams: Number($('teams').value),
        seed: Number($('seed').value)
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Không thể chạy thuật toán.');
    runData = data;
    renderResult(data);
    replayProgress();
    $('status').textContent = 'HOÀN TẤT';
  } catch (error) {
    $('status').textContent = 'CÓ LỖI';
    $('chart-empty').textContent = error.message;
    $('chart-empty').style.display = 'grid';
  } finally {
    button.disabled = false;
    button.innerHTML = '<span>▶</span> Chạy thuật toán';
  }
}

function renderResult(data) {
  $('best-cost').textContent = formatNumber(data.best_cost);
  $('season-count').textContent = data.seasons_completed.toLocaleString('vi-VN');
  $('season-total').textContent = `Tối đa ${$('seasons').value} mùa`;
  $('eval-count').textContent = data.function_evaluations.toLocaleString('vi-VN');
  $('result-status').textContent = data.tolerance_reached ? 'ĐẠT NGƯỠNG' : 'ĐÃ DỪNG';
  $('solution').innerHTML = data.best_position.map((v, i) =>
    `<span class="value-chip">x${i + 1} = <b>${Number(v).toFixed(7)}</b></span>`).join('');
  $('residuals').textContent = data.residuals.map(v => Number(v).toExponential(3)).join('   ·   ');
  renderTeams(data.teams);
  drawChart(data.history, data.history.length - 1);
  $('chart-empty').style.display = 'none';
  $('replay-button').disabled = false;
}

function renderTeams(teams) {
  $('teams-grid').innerHTML = teams.map(team => {
    const sorted = [...team.players].sort((a, b) => a.cost - b.cost);
    const star = sorted[0];
    const topPlayers = sorted.slice(0, 5);
    const reserves = [...team.players].filter(p => p.type === 'Dự bị').sort((a,b)=>a.cost-b.cost).slice(0,3);
    return `<article class="team-card">
      <div class="team-top"><span class="team-name">⚽ ĐỘI ${team.id}</span><span class="team-power">POWER ${formatNumber(team.power)}</span></div>
      <div class="team-stats"><div class="team-stat"><small>Cầu thủ chính</small><b>${team.fixed_count}</b></div><div class="team-stat"><small>Dự bị</small><b>${team.substitute_count}</b></div><div class="team-stat"><small>SP cost</small><b>${formatNumber(team.star_cost)}</b></div></div>
      <div class="roster-title">CẦU THỦ NỔI BẬT (5 / 11)</div>
      ${topPlayers.map((p,i)=>`<div class="player-row ${p===star?'star':''}"><span>${p===star?'★ ':''}${escapeHtml(p.name)}</span><b>${formatNumber(p.cost)}</b></div>`).join('')}
      <div class="roster-title">DỰ BỊ TỐT NHẤT (3 / 11)</div>
      ${reserves.map(p=>`<div class="player-row bench"><span>${escapeHtml(p.name)}</span><b>${formatNumber(p.cost)}</b></div>`).join('')}
    </article>`;
  }).join('');
}

function replayProgress() {
  if (!runData) return;
  stopAnimation();
  animationIndex = 0;
  $('replay-button').disabled = true;
  const history = runData.history;
  const drawNext = () => {
    animationIndex = Math.min(animationIndex + Math.max(1, Math.ceil(history.length / 120)), history.length - 1);
    drawChart(history, animationIndex);
    const pct = Math.round(animationIndex / Math.max(1, history.length - 1) * 100);
    $('progress-bar').style.width = `${pct}%`;
    $('progress-label').textContent = `${pct}%`;
    if (animationIndex >= history.length - 1) {
      stopAnimation(); $('replay-button').disabled = false;
    }
  };
  drawNext();
  animationTimer = setInterval(drawNext, 24);
}
function stopAnimation() { if (animationTimer) clearInterval(animationTimer); animationTimer = null; }

function drawChart(values, upto) {
  const canvas = $('chart');
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(300, rect.width) * dpr;
  canvas.height = 230 * dpr;
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  const w = canvas.width / dpr, h = 230;
  const pad = {l:65, r:18, t:15, b:32};
  const shown = values.slice(0, upto + 1);
  if (!shown.length) return;
  const logs = shown.map(v => Math.log10(Math.max(v, 1e-30)));
  let min = Math.min(...logs), max = Math.max(...logs);
  if (Math.abs(max-min) < 0.01) {max += 0.5; min -= 0.5;}
  const x = i => pad.l + i / Math.max(1, values.length - 1) * (w-pad.l-pad.r);
  const y = v => pad.t + (max-v)/(max-min)*(h-pad.t-pad.b);
  ctx.clearRect(0,0,w,h);
  ctx.font = '10px DM Mono, monospace'; ctx.fillStyle = '#8091a4'; ctx.strokeStyle = '#263647'; ctx.lineWidth = 1;
  for (let j=0;j<5;j++) {
    const val = max - (max-min)*j/4, yy = y(val);
    ctx.beginPath();ctx.moveTo(pad.l,yy);ctx.lineTo(w-pad.r,yy);ctx.stroke();
    ctx.fillText(`10^${val.toFixed(1)}`,5,yy+3);
  }
  ctx.fillText('Season',w/2-16,h-7);
  if (shown.length === 1) {ctx.fillStyle='#9be15d';ctx.beginPath();ctx.arc(x(0),y(logs[0]),3,0,Math.PI*2);ctx.fill();return;}
  ctx.beginPath();
  logs.forEach((v,i)=>{if(i===0)ctx.moveTo(x(i),y(v));else ctx.lineTo(x(i),y(v));});
  ctx.strokeStyle='#9be15d';ctx.lineWidth=2.2;ctx.lineJoin='round';ctx.stroke();
  const last=logs.length-1;ctx.fillStyle='#d5ffae';ctx.beginPath();ctx.arc(x(last),y(logs[last]),4,0,Math.PI*2);ctx.fill();
}
function formatNumber(value) {
  if (!Number.isFinite(value)) return '∞';
  return Math.abs(value) < 0.0001 || Math.abs(value) >= 100000 ? value.toExponential(3) : value.toFixed(5);
}
function escapeHtml(value) {return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
window.addEventListener('resize', () => { if(runData) drawChart(runData.history, animationIndex || runData.history.length-1); });
