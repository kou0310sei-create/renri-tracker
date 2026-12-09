import csv, json, os, html
from pathlib import Path
from datetime import datetime
from renri_tracker import JST, END, URL, FIELDS, collect

ROOT=Path(__file__).resolve().parent
HISTORY=ROOT/'data/history.csv'
STATUS=ROOT/'data/status.json'
SITE=ROOT/'site'

def main():
    HISTORY.parent.mkdir(exist_ok=True)
    SITE.mkdir(exist_ok=True)
    if not HISTORY.exists():
        HISTORY.write_text(','.join(FIELDS)+'\n',encoding='utf-8')
    now=datetime.now(JST)
    stamp=now.isoformat(timespec='seconds')
    state={'attempt':stamp,'status':'終了','message':'設定した締切に到達しました。'}
    if now < END:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                try:
                    page=browser.new_page()
                    likes, rank=collect(page,os.environ.get('LIKES_SELECTOR') or None)
                    stamp=datetime.now(JST).isoformat(timespec='seconds')
                finally:
                    browser.close()
            with HISTORY.open('a',encoding='utf-8',newline='') as f:
                csv.DictWriter(f,fieldnames=FIELDS).writerow({'timestamp':stamp,'likes':likes,'rank':rank if rank is not None else '', 'source':'auto'})
            state={'attempt':stamp,'status':'取得成功','message':f'{likes}いいね'}
        except Exception as exc:
            print('取得失敗:', str(exc),flush=True)
            state={'attempt':stamp,'status':'取得失敗','message':'公開ページの数値を確認できませんでした。Actionsの実行ログを確認してください。'}
    STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with HISTORY.open(encoding='utf-8-sig',newline='') as f:
        data=json.dumps(list(csv.DictReader(f)),ensure_ascii=False).replace('<','\\u003c')
    status=html.escape(f"クラウド最新確認：{state['attempt']} ｜ {state['status']} ｜ {state['message']}")
    template=(ROOT/'dashboard_template.html').read_text(encoding='utf-8')
    (SITE/'index.html').write_text(template.replace('__DATA__',data).replace('__URL__',URL).replace('__STATUS__',status),encoding='utf-8')
    (SITE/'history.csv').write_bytes(HISTORY.read_bytes())
    print(state,flush=True)

if __name__=='__main__': main()
