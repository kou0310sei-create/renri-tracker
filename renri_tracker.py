"""連理 tracker: public display only, no voting or login automation."""
import argparse, csv, json, re, time, webbrowser
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
END = datetime(2026, 12, 25, 0, 0, tzinfo=JST)
URL = 'https://digitaljewelry.ai/contest/wedding/work.php?id=JMTDD6V5'
ROOT = Path(__file__).resolve().parent
CSV = ROOT / 'renri_history.csv'
HTML = ROOT / 'renri_dashboard.html'
FIELDS = ['timestamp', 'likes', 'rank', 'source']
NUM = r'[0-9][0-9,]*'

def number(s):
    return int(s.replace(',', ''))

def parse_count(s):
    # Explicit count labels only; never take numbers from prizes or the date.
    matches = re.findall(r'(?:いいね(?:数)?|♡|♥|❤(?:️)?)\s*[：:]?\s*('+NUM+r')(?=\s|$|件|票|人|いいね|[）)])', s)
    matches += re.findall(r'(?<![0-9,])('+NUM+r')\s*(?:件の)?\s*いいね(?:\s|$|[）)])', s)
    vals = {number(v) for v in matches}
    return next(iter(vals)) if len(vals) == 1 else None

def parse_rank(s):
    m = re.search(r'いま\s*('+NUM+r')\s*位', s)
    return number(m.group(1)) if m else None

def read_history():
    if not CSV.exists(): return []
    with CSV.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def append(likes, rank, source):
    new = not CSV.exists() or CSV.stat().st_size == 0
    with CSV.open('a', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new: w.writeheader()
        w.writerow(dict(timestamp=datetime.now(JST).isoformat(timespec='seconds'), likes=likes, rank='' if rank is None else rank, source=source))
    dashboard()


def dashboard():
    data = json.dumps(read_history(), ensure_ascii=False).replace('<', '\\u003c')
    temp = HTML.with_suffix('.tmp')
    template = (ROOT / 'dashboard_template.html').read_text(encoding='utf-8')
    temp.write_text(template.replace('__DATA__', data).replace('__URL__', URL), encoding='utf-8')
    temp.replace(HTML)

def collect(page, selector):
    page.goto(URL, wait_until='domcontentloaded', timeout=30000)
    page.wait_for_timeout(2000)
    body = page.locator('body').inner_text(timeout=10000)
    if '連理' not in body: raise RuntimeError('作品「連理」の公開表示を確認できません。')
    if selector:
        loc = page.locator(selector)
        if loc.count() != 1: raise RuntimeError('指定した要素が1件に特定できません。')
        s = loc.inner_text().strip()
        likes = number(s) if re.fullmatch(NUM, s) else parse_count(s)
    else:
        likes = parse_count(body)
    if likes is None: raise RuntimeError('いいね数を安全に特定できません。実際の表示を確認し、--selector または --add を利用してください。')
    return likes, parse_rank(body)

def main():
    p = argparse.ArgumentParser(description='連理の公開いいね数を記録')
    p.add_argument('--interval', type=int, default=30, help='取得間隔（分、最短30分）')
    p.add_argument('--selector', help='いいね数が表示される要素のCSSセレクタ')
    p.add_argument('--once', action='store_true', help='1回だけ自動取得')
    p.add_argument('--add', type=int, help='いいね数を手入力で記録')
    p.add_argument('--rank', type=int, help='手入力時の順位')
    p.add_argument('--dashboard', action='store_true', help='グラフだけを開く')
    args = p.parse_args()
    dashboard()
    if args.add is not None:
        if args.add < 0 or (args.rank is not None and args.rank < 1): p.error('いいね数は0以上、順位は1以上')
        append(args.add, args.rank, 'manual'); webbrowser.open(HTML.as_uri()); return
    if args.dashboard: webbrowser.open(HTML.as_uri()); return
    if args.interval < 30: p.error('取得間隔は30分以上にしてください')
    if datetime.now(JST) >= END: print('設定した投票締切を過ぎています。'); return
    try: from playwright.sync_api import sync_playwright
    except ImportError: p.error('自動取得には Playwright が必要です。README を確認してください。')
    webbrowser.open(HTML.as_uri())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            while datetime.now(JST) < END:
                started = time.monotonic()
                try:
                    likes, rank = collect(page, args.selector)
                    append(likes, rank, 'auto')
                    print(f'{datetime.now(JST):%m/%d %H:%M}  {likes}いいね  順位:{rank}', flush=True)
                except Exception as e:
                    print(f'取得失敗（記録なし）：{e}', flush=True)
                if args.once: break
                time.sleep(min(max(0, args.interval*60-(time.monotonic()-started)), max(0, (END-datetime.now(JST)).total_seconds())))
        except KeyboardInterrupt: print('記録を終了しました。')
        finally: browser.close()

if __name__ == '__main__': main()
