#!/usr/bin/env python3
"""Generate dual-theme (Light & Dark) animated Bento SVGs for ling-kong-ran's GitHub Profile.

Pure Python 3 stdlib (zero external packages). Designed to run both locally and
inside GitHub Actions (`.github/workflows/update-profile.yml`) so live repo stars,
forks, and language breakdown stay fresh automatically.
"""
import html
import json
import os
import pathlib
import sys
import urllib.request

USERNAME = os.environ.get('GITHUB_PROFILE_USER', 'ling-kong-ran')

FLAGSHIP = [
    {
        'repo': 'pisper',
        'file': 'card-pisper',
        'title': 'Pisper',
        'badge': 'WORKSPACE',
        'en': 'Local-first multi-agent workspace for desktop, terminal & mobile.',
        'zh': '本地优先多 Agent 工作台 · 并行会话 / 工具 / 记忆 / MCP',
        'tags': ['TypeScript', 'Rust', 'Tauri'],
        'accent_light': '#0284c7',
        'accent_dark': '#38bdf8',
        'soft_light': '#f0f9ff',
        'soft_dark': '#0c1b2e',
        'icon': '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/>',
        'fallback_stars': 300,
        'fallback_forks': 13,
    },
    {
        'repo': 'AssetStudio',
        'file': 'card-assetstudio',
        'title': 'AssetStudio',
        'badge': 'CREATIVE STUDIO',
        'en': 'Agent-native studio for 3D, skeletal motion, VFX, SFX & game UI.',
        'zh': '游戏资产 AI 工坊 · 交付 Unity / Godot / Unreal / Blender',
        'tags': ['Python', 'React', 'Three.js', 'MCP'],
        'accent_light': '#d97706',
        'accent_dark': '#fbbf24',
        'soft_light': '#fffbeb',
        'soft_dark': '#1e1608',
        'icon': '<path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/>',
        'fallback_stars': 20,
        'fallback_forks': 2,
    },
    {
        'repo': 'mcp-harbor',
        'file': 'card-mcpharbor',
        'title': 'MCP Harbor',
        'badge': 'GPU INFRA',
        'en': 'Zero-trust local GPU MCP daemon, 6 engines & OS kernel sandbox.',
        'zh': '零宿主机耦合 GPU MCP · 内核离线沙箱 / 多生态装包 / 防指纹',
        'tags': ['Python', 'AppContainer', 'bwrap', 'MCP'],
        'accent_light': '#059669',
        'accent_dark': '#34d399',
        'soft_light': '#ecfdf5',
        'soft_dark': '#091f1a',
        'icon': '<rect x="4" y="4" width="16" height="16" rx="3"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 15h3M1 9h3M1 15h3"/>',
        'fallback_stars': 16,
        'fallback_forks': 18,
    },
    {
        'repo': 'cc_zh_talk',
        'file': 'card-cczhtalk',
        'title': 'cc_zh_talk',
        'badge': 'CLAUDE MOD',
        'en': 'Native ZH ⇄ EN Claude Code Mod to keep full IQ & save tokens.',
        'zh': '双端原生双语 Mod · 防中文推理降智 / 省 Token / 零破坏代码',
        'tags': ['TypeScript', 'Claude Code Mod'],
        'accent_light': '#7c3aed',
        'accent_dark': '#2dd4bf',
        'soft_light': '#f5f3ff',
        'soft_dark': '#0a1c20',
        'icon': '<path d="M5 8l6 6"/><path d="M4 14l6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="M22 22l-5-10-5 10"/><path d="M14 18h6"/>',
        'fallback_stars': 2,
        'fallback_forks': 0,
    },
]

THEMES = {
    'light': {
        'canvas': '#ffffff',
        'surf': '#f8fafc',
        'card': '#ffffff',
        'card_top': '#fcfdff',
        'border': '#e2e8f0',
        'border_hi': '#cbd5e1',
        'ink': '#0f172a',
        'sub': '#475569',
        'mut': '#64748b',
        'dot': '#cbd5e1',
        'pill_bg': '#f1f5f9',
        'pill_bd': '#e2e8f0',
        'pill_txt': '#334155',
        'term_bg': '#0f172a',
        'term_bar': '#1e293b',
        'term_bd': '#334155',
        'grad_a': '#0f172a',
        'grad_b': '#0284c7',
        'grad_c': '#4f46e5',
        'orb_op': '0.13',
        'wave_a': '#0284c7',
        'wave_b': '#6366f1',
        'track': '#e2e8f0',
    },
    'dark': {
        'canvas': '#0d1117',
        'surf': '#111622',
        'card': '#111622',
        'card_top': '#151c2c',
        'border': '#21293a',
        'border_hi': '#303b52',
        'ink': '#f1f5f9',
        'sub': '#cbd5e1',
        'mut': '#8b98ae',
        'dot': '#1e293b',
        'pill_bg': '#172033',
        'pill_bd': '#26324a',
        'pill_txt': '#cbd5e1',
        'term_bg': '#090d16',
        'term_bar': '#111827',
        'term_bd': '#243047',
        'grad_a': '#f8fafc',
        'grad_b': '#38bdf8',
        'grad_c': '#818cf8',
        'orb_op': '0.20',
        'wave_a': '#38bdf8',
        'wave_b': '#818cf8',
        'track': '#1e293b',
    },
}

LANG_COLORS = {
    'Python': '#3572A5',
    'TypeScript': '#3178C6',
    'JavaScript': '#f59e0b',
    'Rust': '#dea584',
    'C++': '#f34b7d',
    'C': '#64748b',
}


def fetch_github_stats():
    headers = {
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'ling-kong-ran-profile-generator',
    }
    tok = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if tok:
        headers['Authorization'] = f'Bearer {tok}'

    repos = []
    try:
        req = urllib.request.Request(
            f'https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner',
            headers=headers,
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            repos = json.loads(resp.read().decode('utf-8'))
    except Exception as exc:
        print(f'[warn] GitHub API fallback ({exc})', file=sys.stderr)

    orig = [r for r in repos if isinstance(r, dict) and not r.get('fork')]
    by_name = {r['name']: r for r in orig if 'name' in r}

    total_stars = sum(int(r.get('stargazers_count', 0)) for r in orig) if orig else 340
    total_forks = sum(int(r.get('forks_count', 0)) for r in orig) if orig else 33
    orig_count = len(orig) if orig else 15

    # Count primary languages across original repos (group TS + JS visually as TS/JS)
    lang_counts = {}
    for r in orig:
        lang = r.get('language')
        if not lang or lang == 'HTML':
            continue
        key = 'TS / JS' if lang in ('TypeScript', 'JavaScript') else ('C / C++' if lang in ('C', 'C++') else lang)
        lang_counts[key] = lang_counts.get(key, 0) + 1
    if not lang_counts:
        lang_counts = {'Python': 5, 'TS / JS': 3, 'Rust': 2, 'C / C++': 2}

    total_l = sum(lang_counts.values()) or 1
    top_langs = sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
    lang_palette = {
        'Python': '#38bdf8',
        'TS / JS': '#818cf8',
        'Rust': '#f59e0b',
        'C / C++': '#34d399',
    }
    langs = [
        {
            'name': k,
            'pct': round(v * 100 / total_l),
            'color': lang_palette.get(k, '#64748b'),
        }
        for k, v in top_langs
    ]
    # Normalize percentages to sum cleanly to 100
    diff = 100 - sum(x['pct'] for x in langs)
    if langs and diff:
        langs[0]['pct'] += diff

    flagship_stats = {}
    for item in FLAGSHIP:
        r = by_name.get(item['repo'])
        flagship_stats[item['repo']] = {
            'stars': int(r['stargazers_count']) if r else item['fallback_stars'],
            'forks': int(r['forks_count']) if r else item['fallback_forks'],
        }

    return {
        'total_stars': total_stars,
        'total_forks': total_forks,
        'orig_repos': orig_count,
        'langs': langs,
        'flagship': flagship_stats,
    }


def render_banner(theme_name, stats):
    t = THEMES[theme_name]
    stars = stats['total_stars']
    forks = stats['total_forks']
    repos = stats['orig_repos']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 264" width="1200" height="264" role="img" aria-label="Lkr (@ling-kong-ran) — Local-First AI Builder">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas']}"/>
      <stop offset="100%" stop-color="{t['surf']}"/>
    </linearGradient>
    <linearGradient id="nameG" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['grad_a']}"/>
      <stop offset="55%" stop-color="{t['grad_b']}"/>
      <stop offset="100%" stop-color="{t['grad_c']}"/>
    </linearGradient>
    <linearGradient id="waveG" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['wave_a']}" stop-opacity="0.16"/>
      <stop offset="50%" stop-color="{t['wave_b']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#34d399" stop-opacity="0.16"/>
    </linearGradient>
    <radialGradient id="orb1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="{t['orb_op']}"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orb2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#818cf8" stop-opacity="{t['orb_op']}"/>
      <stop offset="100%" stop-color="#818cf8" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t['dot']}" fill-opacity="0.65"/>
    </pattern>
    <clipPath id="clip">
      <rect x="1.5" y="1.5" width="1197" height="261" rx="18"/>
    </clipPath>
    <style>
      .sans {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, Menlo, monospace; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes waveShift {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-300px); }} }}
      .dot-p {{ animation: pulse 2.2s ease-in-out infinite; }}
      .cur {{ animation: blink 1s step-end infinite; }}
      .term-float {{ animation: floatY 5.2s ease-in-out infinite; }}
      .wave-m {{ animation: waveShift 10s linear infinite; }}
    </style>
  </defs>

  <g clip-path="url(#clip)">
    <rect x="0" y="0" width="1200" height="264" fill="url(#bg)"/>
    <rect x="0" y="0" width="1200" height="264" fill="url(#dots)"/>
    <circle cx="220" cy="40" r="240" fill="url(#orb1)">
      <animate attributeName="cx" values="180;300;180" dur="14s" repeatCount="indefinite"/>
    </circle>
    <circle cx="980" cy="210" r="240" fill="url(#orb2)">
      <animate attributeName="cx" values="1000;880;1000" dur="15s" repeatCount="indefinite"/>
    </circle>
    <!-- Subtle animated bottom wave ribbon -->
    <g class="wave-m">
      <path d="M 0 242 Q 75 228, 150 242 T 300 242 T 450 242 T 600 242 T 750 242 T 900 242 T 1050 242 T 1200 242 T 1350 242 T 1500 242 L 1500 264 L 0 264 Z" fill="url(#waveG)"/>
    </g>
  </g>
  <rect x="1.5" y="1.5" width="1197" height="261" rx="18" fill="none" stroke="{t['border']}" stroke-width="1.4"/>

  <!-- Left Editorial Bio -->
  <g transform="translate(46, 30)">
    <rect x="0" y="0" width="298" height="27" rx="13.5" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <circle cx="16" cy="13.5" r="4" fill="#10b981" class="dot-p"/>
    <text x="29" y="17.5" fill="{t['pill_txt']}" font-size="11" font-weight="600" letter-spacing="0.7" class="mono">BUILDING LOCAL-FIRST AI TOOLS</text>
  </g>

  <text x="46" y="114" font-size="48" font-weight="800" fill="url(#nameG)" letter-spacing="-1.1" class="sans">Hi, I'm Lkr</text>
  <text x="296" y="110" font-size="16" font-weight="500" fill="{t['mut']}" class="mono">@ling-kong-ran</text>

  <text x="48" y="150" font-size="16" font-weight="500" fill="{t['ink']}" class="sans">Crafting multi-agent workspaces, creative studios &amp; zero-trust GPU infra.</text>
  <text x="48" y="177" font-size="13.5" fill="{t['sub']}" class="sans">专注本地优先的多 Agent 工作台、游戏资产工坊与零信任显卡算力基础设施</text>

  <!-- Crisp Minimal Stack Pills -->
  <g transform="translate(46, 202)">
    <rect x="0" y="0" width="94" height="26" rx="7" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <text x="47" y="17" text-anchor="middle" fill="{t['pill_txt']}" font-size="11" font-weight="600" class="mono">TypeScript</text>

    <rect x="102" y="0" width="70" height="26" rx="7" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <text x="137" y="17" text-anchor="middle" fill="{t['pill_txt']}" font-size="11" font-weight="600" class="mono">Python</text>

    <rect x="180" y="0" width="58" height="26" rx="7" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <text x="209" y="17" text-anchor="middle" fill="{t['pill_txt']}" font-size="11" font-weight="600" class="mono">Rust</text>

    <rect x="246" y="0" width="118" height="26" rx="7" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <text x="305" y="17" text-anchor="middle" fill="{t['pill_txt']}" font-size="11" font-weight="600" class="mono">React · Three</text>

    <rect x="372" y="0" width="112" height="26" rx="7" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
    <text x="428" y="17" text-anchor="middle" fill="{t['pill_txt']}" font-size="11" font-weight="600" class="mono">Tauri · MCP</text>
  </g>

  <!-- Right Floating Developer Terminal Card (dark contrast card looks ultra-crisp in both Light & Dark!) -->
  <g transform="translate(676, 26)">
    <g class="term-float">
      <rect x="0" y="0" width="480" height="206" rx="13" fill="{t['term_bg']}" stroke="{t['term_bd']}" stroke-width="1.2"/>
      <path d="M 13 0 L 467 0 Q 480 0 480 13 L 480 32 L 0 32 L 0 13 Q 0 0 13 0 Z" fill="{t['term_bar']}"/>
      <circle cx="18" cy="16" r="5" fill="#ef4444"/>
      <circle cx="34" cy="16" r="5" fill="#f59e0b"/>
      <circle cx="50" cy="16" r="5" fill="#22c55e"/>
      <text x="240" y="20" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="600" class="mono">lkr@local-first ~ % cat profile.json</text>

      <text x="20" y="56" fill="#64748b" font-size="12" class="mono">{{</text>
      <text x="36" y="78" font-size="12" class="mono"><tspan fill="#7dd3fc">"focus"</tspan><tspan fill="#94a3b8">: </tspan><tspan fill="#fde68a">"Local-First AI Agents &amp; GPU Tools"</tspan><tspan fill="#64748b">,</tspan></text>
      <text x="36" y="102" font-size="12" class="mono"><tspan fill="#7dd3fc">"flagship"</tspan><tspan fill="#94a3b8">: </tspan><tspan fill="#6ee7b7">["Pisper", "AssetStudio", "MCP Harbor"]</tspan><tspan fill="#64748b">,</tspan></text>
      <text x="36" y="126" font-size="12" class="mono"><tspan fill="#7dd3fc">"impact"</tspan><tspan fill="#94a3b8">: </tspan><tspan fill="#c4b5fd">"{stars} stars · {forks} forks · {repos} repos"</tspan><tspan fill="#64748b">,</tspan></text>
      <text x="36" y="150" font-size="12" class="mono"><tspan fill="#7dd3fc">"motto"</tspan><tspan fill="#94a3b8">: </tspan><tspan fill="#e2e8f0">"Zero cloud lock-in. Ship fast."</tspan></text>
      <text x="20" y="172" fill="#64748b" font-size="12" class="mono">}}</text>
      <text x="20" y="193" fill="#34d399" font-size="12" font-weight="700" class="mono">❯</text>
      <rect x="34" y="182" width="7.5" height="13" rx="1.5" fill="#38bdf8" class="cur"/>
    </g>
  </g>
</svg>
'''


def render_project_card(theme_name, item, repo_stat):
    t = THEMES[theme_name]
    acc = item['accent_light'] if theme_name == 'light' else item['accent_dark']
    soft = item['soft_light'] if theme_name == 'light' else item['soft_dark']
    stars = repo_stat['stars']
    forks = repo_stat['forks']

    # Build clean tech tag pills along bottom
    tags_svg = []
    tx = 22
    for tag in item['tags']:
        w = max(54, len(tag) * 7 + 20)
        tags_svg.append(
            f'<rect x="{tx}" y="136" width="{w}" height="24" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_bd"]}"/>'
            f'<text x="{tx + w / 2:.1f}" y="152" text-anchor="middle" fill="{t["pill_txt"]}" font-size="11" font-weight="600" class="mono">{html.escape(tag)}</text>'
        )
        tx += w + 8

    fork_svg = ''
    if forks > 0:
        fork_svg = f'''<rect x="428" y="22" width="64" height="24" rx="12" fill="{t['pill_bg']}" stroke="{t['pill_bd']}"/>
  <g transform="translate(440, 28) scale(0.5)" fill="none" stroke="{t['mut']}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><path d="M18 9v1a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V9"/><path d="M12 12v3"/></g>
  <text x="470" y="38" text-anchor="middle" fill="{t['mut']}" font-size="11" font-weight="600" class="mono">{forks}</text>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 584 180" width="584" height="180" role="img" aria-label="{html.escape(item['title'])} — {stars} stars">
  <defs>
    <linearGradient id="cbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card']}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, Menlo, monospace; }}
      @keyframes glowPulse {{ 0%, 100% {{ opacity: 0.9; }} 50% {{ opacity: 0.4; }} }}
      .p-dot {{ animation: glowPulse 2.6s ease-in-out infinite; }}
    </style>
  </defs>

  <rect x="1.5" y="1.5" width="581" height="177" rx="15" fill="url(#cbg)" stroke="{t['border']}" stroke-width="1.4"/>
  <!-- Top subtle colored accent bar -->
  <rect x="22" y="1.5" width="76" height="3" rx="1.5" fill="{acc}"/>

  <!-- Icon Box -->
  <rect x="22" y="20" width="38" height="38" rx="10" fill="{soft}" stroke="{acc}" stroke-opacity="0.38"/>
  <g transform="translate(31, 29) scale(0.83)" fill="none" stroke="{acc}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
    {item['icon']}
  </g>

  <!-- Title & Category -->
  <text x="72" y="36" fill="{t['ink']}" font-size="17" font-weight="800" letter-spacing="-0.2" class="sans">{html.escape(item['title'])}</text>
  <text x="72" y="53" fill="{acc}" font-size="10.5" font-weight="700" letter-spacing="0.8" class="mono">{html.escape(item['badge'])}</text>

  <!-- Live Star & Fork Badges -->
  {fork_svg}
  <rect x="498" y="22" width="64" height="24" rx="12" fill="{soft}" stroke="{acc}" stroke-opacity="0.4"/>
  <text x="530" y="38" text-anchor="middle" fill="{acc}" font-size="11.5" font-weight="700" class="mono">★ {stars}</text>

  <!-- Descriptions -->
  <text x="22" y="88" fill="{t['ink']}" font-size="13" font-weight="500" class="sans">{html.escape(item['en'])}</text>
  <text x="22" y="112" fill="{t['sub']}" font-size="12.5" class="sans">{html.escape(item['zh'])}</text>

  <!-- Tags -->
  {''.join(tags_svg)}

  <!-- Subtle Right Arrow Indicator -->
  <circle cx="556" cy="148" r="4" fill="{acc}" class="p-dot"/>
</svg>
'''


def render_stats_bar(theme_name, stats):
    t = THEMES[theme_name]
    langs = stats['langs']
    bar_x = 768
    bar_w = 396
    segs = []
    cur_x = bar_x
    for idx, lg in enumerate(langs):
        seg_w = round(bar_w * lg['pct'] / 100)
        if idx == len(langs) - 1:
            seg_w = max(8, bar_x + bar_w - cur_x)
        segs.append(f'<rect x="{cur_x}" y="46" width="{max(4, seg_w - 2)}" height="10" rx="5" fill="{lg["color"]}"/>')
        cur_x += seg_w

    legend = []
    lx = bar_x
    for lg in langs:
        lbl = f"{lg['name'][:10]} {lg['pct']}%"
        legend.append(
            f'<circle cx="{lx + 4}" cy="76" r="4" fill="{lg["color"]}"/>'
            f'<text x="{lx + 13}" y="80" fill="{t["sub"]}" font-size="11" font-weight="600" class="mono">{html.escape(lbl)}</text>'
        )
        lx += max(88, len(lbl) * 7 + 22)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 108" width="1200" height="108" role="img" aria-label="Live GitHub Telemetry">
  <defs>
    <style>
      .sans {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, Menlo, monospace; }}
    </style>
  </defs>

  <rect x="1.5" y="1.5" width="1197" height="105" rx="15" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.4"/>

  <!-- KPI 1: Total Stars -->
  <text x="34" y="34" fill="{t['mut']}" font-size="10.5" font-weight="700" letter-spacing="0.8" class="mono">TOTAL STARS</text>
  <text x="34" y="72" font-size="30" font-weight="800" class="sans"><tspan fill="{t['ink']}">{stats['total_stars']}</tspan><tspan dx="8" dy="-3" fill="#f59e0b" font-size="16" font-weight="700" class="mono">★</tspan></text>
  <line x1="230" y1="22" x2="230" y2="86" stroke="{t['border']}" stroke-width="1"/>

  <!-- KPI 2: Forks -->
  <text x="262" y="34" fill="{t['mut']}" font-size="10.5" font-weight="700" letter-spacing="0.8" class="mono">TOTAL FORKS</text>
  <text x="262" y="72" font-size="30" font-weight="800" class="sans"><tspan fill="{t['ink']}">{stats['total_forks']}</tspan><tspan dx="8" dy="-3" fill="#38bdf8" font-size="11.5" font-weight="700" class="mono">FORKS</tspan></text>
  <line x1="454" y1="22" x2="454" y2="86" stroke="{t['border']}" stroke-width="1"/>

  <!-- KPI 3: Original Repos -->
  <text x="486" y="34" fill="{t['mut']}" font-size="10.5" font-weight="700" letter-spacing="0.8" class="mono">ORIGINAL REPOS</text>
  <text x="486" y="72" font-size="30" font-weight="800" class="sans"><tspan fill="{t['ink']}">{stats['orig_repos']}</tspan><tspan dx="8" dy="-3" fill="#10b981" font-size="11.5" font-weight="700" class="mono">PUBLIC</tspan></text>
  <line x1="734" y1="22" x2="734" y2="86" stroke="{t['border']}" stroke-width="1"/>

  <!-- KPI 4: Language Distribution -->
  <text x="{bar_x}" y="34" fill="{t['mut']}" font-size="10.5" font-weight="700" letter-spacing="0.8" class="mono">LANGUAGE MIX (AUTO-UPDATED DAILY)</text>
  <rect x="{bar_x}" y="46" width="{bar_w}" height="10" rx="5" fill="{t['track']}"/>
  {''.join(segs)}
  {''.join(legend)}
</svg>
'''


def main():
    out_dir = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'dist')
    out_dir.mkdir(parents=True, exist_ok=True)
    stats = fetch_github_stats()

    for theme in ('light', 'dark'):
        (out_dir / f'banner-{theme}.svg').write_text(render_banner(theme, stats), encoding='utf-8')
        (out_dir / f'stats-{theme}.svg').write_text(render_stats_bar(theme, stats), encoding='utf-8')
        for item in FLAGSHIP:
            (out_dir / f'{item["file"]}-{theme}.svg').write_text(
                render_project_card(theme, item, stats['flagship'][item['repo']]),
                encoding='utf-8',
            )
    print(f'Generated 12 dual-theme profile SVGs in {out_dir} (stars={stats["total_stars"]}, forks={stats["total_forks"]}, repos={stats["orig_repos"]})')


if __name__ == '__main__':
    main()
