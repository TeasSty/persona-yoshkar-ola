"""Build the static, no-JS-safe photo content from photos.json."""
import json,re
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / "photos.json").read_text(encoding="utf-8"))
gallery = data["gallery"]
if not gallery:
    raise SystemExit("Set at least one approved gallery image")
items = [data["cover"],*gallery,data["process"]]
ids = set()
for p in items:
    if not re.fullmatch(r"[a-z0-9-]+",p["id"]) or p["id"] in ids:
        raise SystemExit("Each image needs a unique safe ID")
    ids.add(p["id"])
    if p["kind"] not in {"stock","salon"} or p["rights"] != "confirmed":
        raise SystemExit("Image rights must be confirmed: "+p["id"])
    if not all(p.get(k) for k in ("alt","author","source","license")):
        raise SystemExit("Missing photo evidence: "+p["id"])
    for w in (640,1280):
        if not (root/f'assets/photo/{p["id"]}-{w}.webp').is_file():
            raise SystemExit("Missing local asset: "+p["id"])

def t(s): return escape(s,quote=True)
def asset(p,w=1280): return f'assets/photo/{p["id"]}-{w}.webp'
def label(p):
    return "Стоковое фото · не работа салона" if p["kind"]=="stock" else "Фото салона «Персона»"
def pic(p, sizes, hero=False):
    mode='fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    return f'<img src="{asset(p,640)}" srcset="{asset(p,640)} 640w, {asset(p)} 1280w" sizes="{sizes}" alt="{t(p["alt"])}" {mode}>'
def card(p,i):
    caption=f'{p["title"]} · {label(p)}'
    short = "Стоковое фото" if p["kind"]=="stock" else "Фото салона «Персона»"
    return f"""<figure class="frame f{i}">
<a class="frame-image" href="{asset(p)}" data-work data-src="{asset(p)}" data-alt="{t(p["alt"])}" data-caption="{t(caption)}" aria-label="Увеличить фото: {t(p["title"])}">
{pic(p,'(max-width: 700px) 90vw, 42vw')}<span class="zoom" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/></svg></span></a>
<figcaption><div class="frame-index"><span>{i:02} /</span><small>{short}</small></div>
<h3>{t(p["title"])}</h3><p>{t(p["note"])}</p></figcaption></figure>"""
cover=data["cover"]
process=data["process"]
cover_note = "Демонстрационное фото. Не работа салона «Персона»." if cover["kind"]=="stock" else "Работа салона «Персона»."
process_note = "Демонстрационное фото. Не мастер и не интерьер салона «Персона»." if process["kind"]=="stock" else "Фото салона «Персона»."
album_note = "Стоковые фотографии для демонстрации дизайна. Это не работы салона «Персона»." if all(p["kind"]=="stock" for p in gallery) else "Подпись к каждому кадру указывает, работа ли это салона или демонстрационная фотография."
repl={
 "@@COVER@@":pic(cover,'(max-width: 700px) 100vw, 60vw',True),
 "@@COVER_NOTE@@":cover_note,
 "@@ALBUM_NOTE@@":album_note,
 "@@GALLERY@@":''.join(card(p,i) for i,p in enumerate(gallery,1)),
 "@@PROCESS@@":pic(process,'(max-width: 700px) 100vw, 55vw'),
 "@@PROCESS_NOTE@@":process_note,
}
html=(root/"index.template.html").read_text(encoding="utf-8")
for mark,value in repl.items():
    if html.count(mark)!=1:
        raise SystemExit("Missing/duplicate template marker: "+mark)
    html=html.replace(mark,value)
(root/"index.html").write_text(html,encoding="utf-8")
