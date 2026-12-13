"""Offline UI integration smoke test. Requires playwright and Chromium."""
import os, sys, subprocess, tempfile, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
port=8765
url=f'http://127.0.0.1:{port}'
with tempfile.TemporaryDirectory() as d:
    env={**os.environ,'AI_MODE':'demo','SERVE_OFFLINE_UI':'1','DATABASE_URL':f'sqlite:///{d}/smoke.db'}
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(port)],cwd=root/'backend',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(url+'/api/health',timeout=1).close();break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('Server did not start')
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or (str(Path('/usr/bin/chromium')) if Path('/usr/bin/chromium').exists() else None),headless=True,args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':1440,'height':1000}); errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/offline.html');page.get_by_role('button',name='New to SkillPath? Create an account').click();page.get_by_label('Email').fill('smoke@example.com');page.get_by_label('Password').fill('password-123');page.get_by_role('button',name='Create account',exact=True).click();page.get_by_role('heading',name='What do you want to learn?').wait_for();print('PASS: register and intake')
            page.get_by_label('Target skill').fill('Machine Learning');page.get_by_label('What do you already know?').fill('Python, basic Statistics');page.get_by_label('Available learning time').fill('2 hours on weekdays and 5 hours on Sunday');page.screenshot(path=str(root/'docs'/'intake.png'),full_page=True);page.get_by_role('button',name='Generate my roadmap').click();page.get_by_role('heading',name='Machine Learning',exact=True).wait_for();page.get_by_role('heading',name='Learning stages').wait_for();page.screenshot(path=str(root/'docs'/'roadmap.png'),full_page=True);print('PASS: generate and render roadmap')
            page.get_by_role('button',name='Dependency graph',exact=True).click();page.get_by_role('button',name='Regression',exact=True).click();page.get_by_text('Locked until you complete:',exact=False).wait_for();page.screenshot(path=str(root/'docs'/'dependency-graph.png'),full_page=True);print('PASS: graph and locked detail')
            page.get_by_role('button',name='Statistics',exact=True).click();page.get_by_role('button',name='Mark complete',exact=True).click();page.get_by_text('New topics unlocked:',exact=False).wait_for();page.get_by_role('button',name='Linear algebra',exact=True).click();page.get_by_role('button',name='Mark complete',exact=True).click();page.get_by_text('New topics unlocked:',exact=False).wait_for();page.get_by_role('button',name='Regression',exact=True).click();page.get_by_role('button',name='Start / resume').click();page.get_by_text('Progress saved.',exact=True).wait_for();page.get_by_label('Minutes studied').fill('30');page.get_by_label('Study notes').fill('Practised regression');page.get_by_role('button',name='Save study activity').click();page.get_by_text('Progress saved.',exact=True).wait_for();page.get_by_role('button',name='Study history').click();page.get_by_text('Practised regression',exact=True).wait_for();print('PASS: unlocking, tracking and history')
            page.reload();page.get_by_role('button',name='Machine Learning',exact=False).first.click();page.get_by_role('heading',name='Machine Learning',exact=True).wait_for();page.get_by_role('button',name='Study history').click();page.get_by_text('Practised regression',exact=True).wait_for();print('PASS: persisted roadmap after reload')
            assert not errors,errors
            browser.close()
        print('Browser smoke test passed (offline SVG graph, not React Flow production build).')
    finally:
        proc.terminate()
        try:proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.communicate()
