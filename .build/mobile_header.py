from pathlib import Path
import re

index = Path(__file__).resolve().parents[1] / 'index.html'
start = '<!-- skyguard:mobile-header:start -->'
end = '<!-- skyguard:mobile-header:end -->'
style = '''<style>
@media (max-width: 1020px) {
  .header .navwrap { gap: 12px; padding-inline: 16px; }
  .header .logo { flex: 0 1 224px; min-width: 0; }
  .header .logo img { width: 100%; }
  .header .nav { display: flex; align-items: center; gap: clamp(8px, 1.7vw, 18px); }
  .header .nav a { display: flex; align-items: center; justify-content: center; min-height: 44px; }
}
@media (max-width: 800px) {
  html { scroll-padding-top: 114px; }
  .header { position: sticky; top: 0; height: auto; }
  .header .navwrap { display: grid; grid-template-columns: minmax(0, 1fr); justify-items: center; gap: 2px; padding: 3px 8px 4px; }
  .header .logo { display: grid; place-items: center; width: min(100%, 186px); min-height: 44px; }
  .header .nav { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.24fr) minmax(0, 1.13fr) minmax(0, 1fr); width: min(100%, 540px); gap: 2px; }
  .header .nav a { min-width: 0; padding: 2px; font-size: clamp(.625rem, 3vw, .75rem); line-height: 1.2; letter-spacing: 0; text-align: center; overflow-wrap: anywhere; }
  .header .nav a:last-child { padding: 2px; border-radius: 4px; }
}
</style>'''
source = index.read_text(encoding='utf-8')
source = re.sub(re.escape(start) + r'.*?' + re.escape(end) + r'\n?', '', source, flags=re.S)
assert source.count('</head>') == 1, 'Expected one homepage head'
index.write_text(source.replace('</head>', f'{start}\n{style}\n{end}\n</head>', 1), encoding='utf-8')
