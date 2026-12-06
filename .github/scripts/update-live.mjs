import fs from 'node:fs';
import path from 'node:path';

const token = process.env.GITHUB_TOKEN;
const user = process.env.GH_USER || 'brayancortes22';

const headers = {
  Accept: 'application/vnd.github+json',
  'User-Agent': 'bscl-profile-live-updater',
  ...(token ? { Authorization: `Bearer ${token}` } : {}),
};

async function fetchJson(url) {
  const res = await fetch(url, { headers });
  if (!res.ok) return null;
  return res.json();
}

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

async function main() {
  const [userInfo, events, auroraRel, antivirusRel] = await Promise.all([
    fetchJson(`https://api.github.com/users/${user}`),
    fetchJson(`https://api.github.com/users/${user}/events/public?per_page=10`),
    fetchJson('https://api.github.com/repos/DiegoArias32/aurora-actualizaciones/releases/latest'),
    fetchJson(`https://api.github.com/repos/${user}/bscl-antivirus/releases/latest`),
  ]);

  const publicRepos = userInfo?.public_repos ?? 42;
  const pushEvent = Array.isArray(events) ? events.find((e) => e.type === 'PushEvent') : null;
  const latestRepo = pushEvent?.repo?.name?.split('/')[1] ?? 'brayancortes22.github.io';
  const latestMsg = pushEvent?.payload?.commits?.[0]?.message?.split('\n')[0]?.slice(0, 42) ?? 'feat(profile): live Bento architecture';
  const auroraTag = auroraRel?.tag_name ?? 'v0.6.x';
  const antivirusTag = antivirusRel?.tag_name ?? 'v0.2.0';
  const updatedAt = new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC';

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 176" width="1200" height="176" role="img" aria-label="Live GitHub Telemetry">
  <defs>
    <linearGradient id="scanLive" x1="0" x2="1">
      <stop offset="0" stop-color="#10B981" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#10B981"/>
      <stop offset="1" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .mono { font-family: 'Cascadia Code','SF Mono','JetBrains Mono',Consolas,monospace; }
    .sans { font-family: 'Segoe UI','Plus Jakarta Sans',Arial,sans-serif; }
    .pulse { animation: p 2s ease-in-out infinite; }
    @keyframes p { 50% { opacity: 0.35; } }
    .scan { animation: s 6s ease-in-out infinite; }
    @keyframes s { 0% { transform: translateX(-300px); } 100% { transform: translateX(1250px); } }
  </style>
  <rect width="1200" height="176" rx="16" fill="#070B14" stroke="#1E293B" stroke-width="1.5"/>
  <circle cx="38" cy="34" r="5" fill="#10B981" class="pulse"/>
  <text x="54" y="39" class="mono" font-size="12" font-weight="700" fill="#10B981" letter-spacing="1.8">LIVE TELEMETRY · ACTUALIZADO AUTOMÁTICAMENTE POR GITHUB ACTIONS (${esc(updatedAt)})</text>

  <rect x="30" y="58" width="270" height="92" rx="12" fill="#0B1120" stroke="#38BDF8" stroke-opacity="0.35"/>
  <text x="48" y="84" class="mono" font-size="11" fill="#38BDF8">ÚLTIMO PUSH PÚBLICO</text>
  <text x="48" y="108" class="sans" font-size="16" font-weight="700" fill="#F8FAFC">${esc(latestRepo)}</text>
  <text x="48" y="132" class="mono" font-size="11" fill="#94A3B8">${esc(latestMsg)}</text>

  <rect x="318" y="58" width="270" height="92" rx="12" fill="#0B1120" stroke="#F5C44B" stroke-opacity="0.35"/>
  <text x="336" y="84" class="mono" font-size="11" fill="#F5C44B">AURORA NEURAL RENDERING</text>
  <text x="336" y="108" class="sans" font-size="16" font-weight="700" fill="#F8FAFC">Release ${esc(auroraTag)}</text>
  <text x="336" y="132" class="mono" font-size="11" fill="#94A3B8">GLAC Tinto Games · ECDSA P-256</text>

  <rect x="606" y="58" width="270" height="92" rx="12" fill="#0B1120" stroke="#DEA584" stroke-opacity="0.35"/>
  <text x="624" y="84" class="mono" font-size="11" fill="#DEA584">BSCL ANTIVIRUS (RUST)</text>
  <text x="624" y="108" class="sans" font-size="16" font-weight="700" fill="#F8FAFC">Release ${esc(antivirusTag)}</text>
  <text x="624" y="132" class="mono" font-size="11" fill="#94A3B8">Tauri v2 · YARA-X · Ed25519</text>

  <rect x="894" y="58" width="276" height="92" rx="12" fill="#0B1120" stroke="#818CF8" stroke-opacity="0.35"/>
  <text x="912" y="84" class="mono" font-size="11" fill="#818CF8">ECOSISTEMA GITHUB</text>
  <text x="912" y="108" class="sans" font-size="16" font-weight="700" fill="#F8FAFC">${publicRepos} Repos Públicos</text>
  <text x="912" y="132" class="mono" font-size="11" fill="#94A3B8">brayancortes22.github.io</text>

  <rect class="scan" x="0" y="174" width="260" height="2" fill="url(#scanLive)"/>
</svg>`;

  const outPath = path.join(process.cwd(), 'assets', 'live.svg');
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, svg, 'utf8');
  console.log('Generated live telemetry SVG at', outPath);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
