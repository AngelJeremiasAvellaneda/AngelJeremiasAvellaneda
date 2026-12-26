#!/usr/bin/env python3
"""Generate preview.html — local dark-mode render of README.md."""
import pathlib

ROOT = pathlib.Path(__file__).parent.parent
DEST = ROOT / "preview.html"

PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="color-scheme" content="dark">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Preview — AngelJeremiasAvellaneda</title>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:     #0d1117;
  --bg1:    #161b22;
  --bg2:    #1c2128;
  --bdr:    #30363d;
  --pur:    #a78bfa;
  --pur2:   #7c5cbf;
  --pur3:   #2d1b69;
  --text:   #c9d1d9;
  --bright: #e6edf3;
  --muted:  #6e7681;
  --green:  #3fb950;
  --mono:   ui-monospace, SFMono-Regular, Consolas, monospace;
}

html { scroll-behavior: smooth; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  font-size: 15px;
  line-height: 1.7;
  max-width: 980px;
  margin: 0 auto;
  padding: 0 0 0;
}

/* ── notice ── */
.notice {
  background: var(--bg1);
  border-left: 3px solid var(--pur);
  color: var(--muted);
  font-size: 12px;
  padding: 8px 14px;
  margin: 0 24px 20px;
  border-radius: 0 4px 4px 0;
}

/* ── wave header ── */
.wave-top img,
.wave-bot img { width: 100%; display: block; }

/* ── banner ── */
.banner { padding: 0 0; }
.banner img { width: 100%; display: block; }

/* ── hero center block ── */
.hero {
  text-align: center;
  padding: 28px 24px 8px;
  background: linear-gradient(180deg, #1c1c2e08, transparent);
}
.hero .cat { margin-bottom: 14px; }
.hero .cat img {
  width: 140px;
  border-radius: 50%;
  border: 2px solid var(--pur2);
  box-shadow: 0 0 18px #a78bfa22;
  animation: float 4s ease-in-out infinite;
}
@keyframes float {
  0%,100% { transform: translateY(0); }
  50%      { transform: translateY(-7px); }
}
.hero img.typing { max-width: 100%; }
.badges {
  display: flex; flex-wrap: wrap;
  justify-content: center; gap: 7px;
  margin: 14px 0 10px;
}
.badges img { transition: transform .15s; cursor: pointer; }
.badges img:hover { transform: scale(1.07); }
.hero .meta { margin-top: 10px; display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }

/* ── content padding wrapper ── */
.content { padding: 0 28px; }

/* ── section headings ── */
h2 {
  font-family: var(--mono);
  font-size: .95rem;
  color: var(--pur);
  margin: 36px 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
}
h2::before { content: ''; display: inline-block; width: 3px; height: 1em; background: var(--pur2); border-radius: 2px; }
h2::after  { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, var(--pur2) 0%, transparent 100%); }

/* ── about two-col ── */
.about-grid {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 20px;
  align-items: start;
  margin-bottom: 24px;
}
.about-grid blockquote {
  border-left: 3px solid var(--pur2);
  padding: 8px 14px;
  color: var(--muted);
  font-style: italic;
  margin: 12px 0;
  background: var(--bg1);
  border-radius: 0 6px 6px 0;
}
.about-table {
  width: 100%; border-collapse: separate; border-spacing: 0 4px; margin-top: 12px;
}
.about-table td {
  background: var(--bg1); padding: 8px 12px;
  border: 1px solid var(--bdr); border-radius: 6px;
}
.about-table td:first-child { width: 36px; text-align: center; border-right: 1px solid var(--bdr); }
.about-table td img { vertical-align: middle; }

/* terminal card */
.terminal {
  background: var(--bg1);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  overflow: hidden;
}
.terminal-bar {
  background: var(--bg2);
  padding: 8px 14px;
  display: flex;
  align-items: center;
  gap: 6px;
  border-bottom: 1px solid var(--bdr);
}
.terminal-bar span {
  width: 11px; height: 11px; border-radius: 50%;
  display: inline-block;
}
.terminal-bar .r { background: #ff5f57; }
.terminal-bar .y { background: #febc2e; }
.terminal-bar .g { background: #28c840; }
.terminal-bar .title {
  flex: 1; text-align: center;
  font-family: var(--mono); font-size: 11px; color: var(--muted);
}
.terminal pre {
  font-family: var(--mono);
  font-size: 13px;
  padding: 16px 18px;
  line-height: 1.8;
  color: var(--text);
}
.terminal pre .prompt  { color: var(--pur); font-weight: 700; }
.terminal pre .cmd     { color: var(--bright); }
.terminal pre .key     { color: var(--pur); }
.terminal pre .val     { color: var(--green); }
.terminal .cat-wrap    { text-align: center; padding: 12px 0 16px; }
.terminal .cat-wrap img { width: 170px; border-radius: 8px; }

/* ── stack ── */
.stack { text-align: center; margin-bottom: 24px; }
.stack .label {
  display: inline-block;
  font-family: var(--mono); font-size: 11px;
  color: var(--muted); text-transform: uppercase; letter-spacing: .1em;
  margin: 20px 0 8px;
  padding: 2px 10px;
  border: 1px solid var(--bdr);
  border-radius: 20px;
}
.stack .label::before { content: '# '; color: var(--pur2); }
.stack img { max-width: 100%; }

/* ── areas grid ── */
.areas {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 24px;
}
.area-card {
  background: var(--bg1);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  padding: 16px 16px 14px;
  transition: border-color .2s, box-shadow .2s;
}
.area-card:hover {
  border-color: var(--pur2);
  box-shadow: 0 0 10px #a78bfa14;
}
.area-card .icon { text-align: center; margin-bottom: 8px; }
.area-card .icon img { width: 32px; }
.area-card .title {
  font-size: .88rem; font-weight: 700;
  color: var(--bright);
  font-family: var(--mono);
  text-align: center;
  margin-bottom: 10px;
}
.area-card ul { padding-left: 16px; font-size: 13px; color: var(--text); }
.area-card li { margin: 3px 0; }

/* ── radars ── */
.radars {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 24px;
}
.radar-card {
  background: var(--bg1);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  padding: 14px;
  text-align: center;
}
.radar-card .label {
  font-family: var(--mono); font-size: 12px;
  color: var(--pur); font-weight: 700;
  margin-bottom: 10px;
  letter-spacing: .05em;
}
.radar-card img { max-width: 100%; border-radius: 6px; }

/* ── stats ── */
.stats { text-align: center; margin-bottom: 24px; }
.stats img { border-radius: 8px; margin: 5px; max-width: 100%; }
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3,1fr);
  gap: 8px;
  margin-bottom: 10px;
}
.stats-grid img { width: 100%; border-radius: 8px; }
.stats-wide {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.stats-wide img { width: 100%; border-radius: 8px; }

/* ── footer ── */
.footer-center {
  text-align: center;
  padding: 28px 24px 8px;
  color: var(--muted);
  font-size: 13px;
}
.footer-center samp { color: var(--pur); font-size: 14px; letter-spacing: .05em; }
.footer-center .badges { margin: 16px 0 0; }

/* ── utils ── */
hr { border: none; border-top: 1px solid var(--bdr); margin: 28px 0; }
p  { margin: 8px 0; }
strong { color: var(--bright); }
a  { color: var(--pur); text-decoration: none; }
a:hover { color: var(--bright); text-decoration: underline; }

section { animation: fadeUp .45s ease both; }
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}
</style>
</head>
<body>

<!-- wave top -->
<div class="wave-top">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=140&color=0:0d1117,50:1c1c2e,100:2d1b69&text=Angel%20Jeremias%20Avellaneda&fontColor=c9d1d9&fontSize=32&fontAlignY=52&desc=Software%20Dev%20%C2%B7%20XR%20%C2%B7%20Game%20Dev%20%C2%B7%20AI&descColor=a78bfa&descSize=15&descAlignY=72&animation=fadeIn" alt="header">
</div>

<!-- notice -->
<div class="notice">⚡ Preview local — capsule-render, badges y stats requieren internet. Banner SVG y radares son locales y siempre cargan.</div>

<!-- animated banner -->
<section class="banner">
  <img src="assets/banner-dark.svg" alt="banner animado">
</section>

<!-- hero -->
<section class="hero">
  <div class="cat">
    <img src="https://imgur.com/zeuHIk9.gif" alt="cat">
  </div>
  <img class="typing"
    src="https://readme-typing-svg.demolab.com?font=Iosevka&size=19&duration=2600&pause=800&color=A78BFA&center=true&vCenter=true&width=820&lines=Full+Stack+Developer;AI+%26+Machine+Learning+Enthusiast;Extended+Reality+%7C+VR+%26+MR+Developer;XR+%26+Game+Development;Building+Scalable+Web+Solutions;Turning+Ideas+Into+Code"
    alt="typing">
  <div class="badges">
    <a href="https://www.linkedin.com/in/angel-addair-jeremias-avellaneda/">
      <img src="https://img.shields.io/badge/LinkedIn-161b22?style=for-the-badge&logo=linkedin&logoColor=a78bfa" alt="LinkedIn">
    </a>
    <a href="https://www.instagram.com/angeljeremias05/">
      <img src="https://img.shields.io/badge/Instagram-161b22?style=for-the-badge&logo=instagram&logoColor=a78bfa" alt="Instagram">
    </a>
    <a href="https://www.youtube.com/@ANGELADDAIRJEREMIASAVELLANEDA">
      <img src="https://img.shields.io/badge/YouTube-161b22?style=for-the-badge&logo=youtube&logoColor=a78bfa" alt="YouTube">
    </a>
  </div>
  <div class="meta">
    <img src="https://komarev.com/ghpvc/?username=AngelJeremiasAvellaneda&style=flat-square&color=7c3aed&label=profile+views" alt="views">
  </div>
</section>

<div class="content">

<hr>

<!-- ABOUT -->
<section>
  <h2>cat sobre_mi.txt</h2>
  <div class="about-grid">
    <div>
      <p>Soy <strong>Angel</strong>, estudiante de Ingeniería de Sistemas en la <strong>Universidad Continental</strong> 🇵🇪. Me apasiona transformar ideas en software real — desde apps móviles y webs hasta <strong>Realidad Virtual</strong>, videojuegos e IA.</p>
      <blockquote>La tecnología no se trata solo de escribir código, sino de crear impacto.</blockquote>
      <table class="about-table">
        <tr><td><img src="https://skillicons.dev/icons?i=github" width="18"></td><td><strong>Universidad Continental</strong> · Ing. Sistemas · Huancayo</td></tr>
        <tr><td><img src="https://skillicons.dev/icons?i=git" width="18"></td><td><strong>Delegado de carrera</strong> · 2026</td></tr>
        <tr><td><img src="https://skillicons.dev/icons?i=unity" width="18"></td><td><strong>XDC Developer Club</strong> · comunidad XR</td></tr>
        <tr><td><img src="https://skillicons.dev/icons?i=tensorflow" width="18"></td><td><strong>PICO Build with AI</strong> · innovación IA + XR</td></tr>
        <tr><td><img src="https://skillicons.dev/icons?i=aws" width="18"></td><td><strong>AWS Entrena Perú</strong> · De Cero a Builder ✓</td></tr>
        <tr><td><img src="https://skillicons.dev/icons?i=azure" width="18"></td><td><strong>Microsoft Student Ambassadors</strong> · postulante</td></tr>
      </table>
    </div>
    <div class="terminal">
      <div class="terminal-bar">
        <span class="r"></span><span class="y"></span><span class="g"></span>
        <div class="title">~/profile.sh</div>
      </div>
      <pre><span class="prompt">avellaneda@uc</span>:<span class="val">~</span>$ <span class="cmd">cat profile.json</span>

<span class="key">"name"</span>    : <span class="val">"Angel Jeremias"</span>
<span class="key">"uni"</span>     : <span class="val">"Univ. Continental"</span>
<span class="key">"role"</span>    : <span class="val">"Software Dev"</span>
<span class="key">"xr"</span>      : <span class="val">"Unity · OpenXR"</span>
<span class="key">"ai"</span>      : <span class="val">"TF · PyTorch"</span>
<span class="key">"status"</span>  : <span class="val">"building..."</span>
<span class="key">"open"</span>    : <span class="val">true</span> <span style="color:#6e7681">// hiring?</span></pre>
      <div class="cat-wrap">
        <img src="https://imgur.com/zeuHIk9.gif" alt="cat coding">
      </div>
    </div>
  </div>
</section>

<hr>

<!-- STACK -->
<section>
  <h2>ls stack/</h2>
  <div class="stack">
    <div class="label">Languages</div><br>
    <img src="https://skillicons.dev/icons?i=python,java,cs,cpp,js,ts,kotlin&perline=7" alt="languages">
    <br><div class="label">Web &amp; Mobile</div><br>
    <img src="https://skillicons.dev/icons?i=react,nextjs,html,css,tailwind,nodejs,spring&perline=7" alt="web">
    <br><div class="label">XR · Game Dev · AI</div><br>
    <img src="https://skillicons.dev/icons?i=unity,blender,tensorflow,pytorch,opencv&perline=5" alt="xr ai">
    <br><div class="label">Cloud · Infra · Tools</div><br>
    <img src="https://skillicons.dev/icons?i=docker,aws,linux,git,postgresql,mongodb,postman&perline=7" alt="infra">
  </div>
</section>

<hr>

<!-- AREAS -->
<section>
  <h2>tree areas/</h2>
  <div class="areas">
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=react"></div>
      <div class="title">Web Development</div>
      <ul><li>React · Next.js · Node.js</li><li>Spring Boot · APIs REST</li><li>Tailwind CSS · UI/UX</li><li>Full Stack</li></ul>
    </div>
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=androidstudio"></div>
      <div class="title">Mobile Development</div>
      <ul><li>Android · Kotlin</li><li>Android Studio</li><li>Integración de APIs</li><li>Apps multiplataforma</li></ul>
    </div>
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=unity"></div>
      <div class="title">Extended Reality</div>
      <ul><li>VR · MR · Meta Quest</li><li>Unity · OpenXR</li><li>Hand Tracking</li><li>Apps educativas</li></ul>
    </div>
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=cs"></div>
      <div class="title">Game Development</div>
      <ul><li>Unity · C# · 2D/3D</li><li>Mecánicas de juego</li><li>Entornos interactivos</li><li>Blender · 3D</li></ul>
    </div>
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=tensorflow"></div>
      <div class="title">AI &amp; Machine Learning</div>
      <ul><li>Python · Scikit-learn</li><li>TensorFlow · PyTorch</li><li>Análisis de datos</li><li>APIs de IA · OpenAI</li></ul>
    </div>
    <div class="area-card">
      <div class="icon"><img src="https://skillicons.dev/icons?i=docker"></div>
      <div class="title">Cloud &amp; Infra</div>
      <ul><li>AWS · Docker</li><li>Linux · Windows Server</li><li>VMware · Virtualización</li><li>Redes y servidores</li></ul>
    </div>
  </div>
</section>

<hr>

<!-- RADARS -->
<section>
  <h2>./signals --radar</h2>
  <div class="radars">
    <div class="radar-card">
      <div class="label">Skill Radar</div>
      <img src="assets/radar-dark.svg" alt="Skill Radar">
    </div>
    <div class="radar-card">
      <div class="label">Language Mix</div>
      <img src="assets/radar-langs-dark.svg" alt="Language Mix">
    </div>
  </div>
</section>

<hr>

<!-- STATS -->
<section>
  <h2>git log --stat</h2>
  <div class="stats">
    <div class="stats-grid">
      <img src="http://github-profile-summary-cards.vercel.app/api/cards/stats?username=AngelJeremiasAvellaneda&theme=github_dark" alt="stats">
      <img src="http://github-profile-summary-cards.vercel.app/api/cards/repos-per-language?username=AngelJeremiasAvellaneda&theme=github_dark" alt="langs">
      <img src="http://github-profile-summary-cards.vercel.app/api/cards/productive-time?username=AngelJeremiasAvellaneda&theme=github_dark&utcOffset=-5" alt="time">
    </div>
    <div class="stats-wide">
      <img src="http://github-profile-summary-cards.vercel.app/api/cards/profile-details?username=AngelJeremiasAvellaneda&theme=github_dark" alt="details">
      <img src="https://github-readme-streak-stats.herokuapp.com?user=AngelJeremiasAvellaneda&theme=github-dark&hide_border=true" alt="streak">
    </div>
  </div>
</section>

</div><!-- /content -->

<!-- footer center -->
<div class="footer-center">
  <samp>「 Code · Learn · Build · Evolve 」</samp>
  <div class="badges">
    <a href="https://www.linkedin.com/in/angel-addair-jeremias-avellaneda/">
      <img src="https://img.shields.io/badge/LinkedIn-161b22?style=for-the-badge&logo=linkedin&logoColor=a78bfa">
    </a>
    <a href="https://www.instagram.com/angeljeremias05/">
      <img src="https://img.shields.io/badge/Instagram-161b22?style=for-the-badge&logo=instagram&logoColor=a78bfa">
    </a>
    <a href="https://www.youtube.com/@ANGELADDAIRJEREMIASAVELLANEDA">
      <img src="https://img.shields.io/badge/YouTube-161b22?style=for-the-badge&logo=youtube&logoColor=a78bfa">
    </a>
  </div>
</div>

<!-- wave footer -->
<div class="wave-bot" style="margin-top:20px">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=100&color=0:2d1b69,50:1c1c2e,100:0d1117&section=footer&text=Learn%20%C2%B7%20Create%20%C2%B7%20Explore%20%C2%B7%20Innovate%20%C2%B7%20Evolve&fontColor=a78bfa&fontSize=13&fontAlignY=65&animation=fadeIn" alt="footer">
</div>

</body>
</html>
"""

DEST.write_text(PAGE, encoding="utf-8")
print(f"wrote {DEST}")
