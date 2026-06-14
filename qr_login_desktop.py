"""扫码登录 — 二维码保存桌面，无需导入项目模块"""
import time
import json
import os
from urllib.parse import quote
import requests
import qrcode

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36'

desktop = os.path.join(os.path.expanduser("~"), "Desktop")
qr_path = os.path.join(desktop, "xianyu_login.png")

s = requests.Session()
s.headers.update({'User-Agent': UA})

# 1. 基础 cookie
s.get('https://log.mmstat.com/eg.js', timeout=10)
cna = s.cookies.get('cna', domain='.mmstat.com')
if cna:
    s.cookies.set('cna', cna, domain='.goofish.com', path='/')

headers_mtop = {
    'User-Agent': UA, 'Accept': 'application/json',
    'Origin': 'https://www.goofish.com', 'Referer': 'https://www.goofish.com/',
    'Content-Type': 'application/x-www-form-urlencoded',
}
for api in ['mtop.taobao.idlehome.home.webpc.feed',
            'mtop.gaia.nodejs.gaia.idle.data.gw.v2.index.get']:
    s.post(
        f'https://h5api.m.goofish.com/h5/{api}/1.0/',
        params={'jsv': '2.7.2', 'appKey': '34839810',
                't': str(int(time.time() * 1000)), 'sign': '', 'v': '1.0',
                'type': 'originaljson', 'dataType': 'json', 'timeout': '20000',
                'api': api, 'sessionOption': 'AutoLoginOnly'},
        data='data=%7B%7D', headers=headers_mtop, timeout=10)

cookie2 = s.cookies.get('cookie2', domain='.goofish.com') or ''

# 2. passport 页面
headers_passport = {
    'User-Agent': UA, 'Accept': 'application/json, text/plain, */*',
}
s.get('https://passport.goofish.com/mini_login.htm',
      params={'lang': 'zh_cn', 'appName': 'xianyu', 'appEntrance': 'web',
              'styleType': 'vertical', 'bizParams': '',
              'notLoadSsoView': 'false', 'notKeepLogin': 'false',
              'isMobile': 'false', 'qrCodeFirst': 'false',
              'stie': '77', 'rnd': '0.6842814084442211'},
      headers={**headers_passport, 'Referer': 'https://www.goofish.com/'},
      timeout=15)

csrf_token = s.cookies.get('XSRF-TOKEN', domain='passport.goofish.com') or ''

# 3. 生成二维码 URL
gen_resp = s.get(
    'https://passport.goofish.com/newlogin/qrcode/generate.do',
    params={
        'appName': 'xianyu', 'fromSite': '77', 'appEntrance': 'web',
        '_csrf_token': csrf_token, 'umidToken': '', 'hsiz': cookie2,
        'bizParams': f'taobaoBizLoginFrom=web&renderRefer={quote("https://www.goofish.com/")}',
        'mainPage': 'false', 'isMobile': 'false',
        'lang': 'zh_CN', 'returnUrl': '', 'umidTag': 'SERVER',
    },
    headers={**headers_passport, 'Referer': 'https://passport.goofish.com/mini_login.htm'},
    timeout=10).json()

gen_data = gen_resp['content']['data']
qr_url = gen_data['codeContent']
qr_t = gen_data['t']
qr_ck = gen_data['ck']

# 4. 生成二维码图片到桌面
img = qrcode.make(qr_url)
img.save(qr_path)
print(f"\n二维码已保存: {qr_path}")
print("打开桌面上的 xianyu_login.png，用闲鱼 APP 扫一扫\n")

# 5. 轮询登录
deadline = time.time() + 120
last_status = ''

while time.time() < deadline:
    resp = s.post(
        'https://passport.goofish.com/newlogin/qrcode/query.do?appName=xianyu&fromSite=77',
        data={
            'appName': 'xianyu', 'fromSite': '77', 'appEntrance': 'web',
            '_csrf_token': csrf_token, 'umidToken': '', 'hsiz': cookie2,
            'bizParams': f'taobaoBizLoginFrom=web&renderRefer={quote("https://www.goofish.com/")}',
            'mainPage': 'false', 'isMobile': 'false',
            'lang': 'zh_CN', 'returnUrl': '', 'umidTag': 'SERVER',
            't': str(qr_t), 'ck': qr_ck,
            'navlanguage': 'en', 'navUserAgent': UA, 'navPlatform': 'Win32',
            'isIframe': 'true', 'documentReferer': 'https://www.goofish.com/',
            'defaultView': 'sms', 'deviceId': cna,
        },
        headers={**headers_passport,
                 'Content-Type': 'application/x-www-form-urlencoded',
                 'Origin': 'https://passport.goofish.com',
                 'Referer': 'https://passport.goofish.com/mini_login.htm'},
        timeout=10)

    qdata = resp.json()['content']['data']
    status = qdata.get('qrCodeStatus', '')

    if status != last_status:
        remaining = int(deadline - time.time())
        m = {'NEW': '等待扫码...', 'SCANNED': '已扫描！请在手机上确认登录',
             'CONFIRMED': '已确认！'}
        print(f'  [{status}] {m.get(status, status)} ({remaining}s)')
        last_status = status

    if status == 'CONFIRMED':
        login_token = qdata.get('token') or qdata.get('lgToken')
        break
    elif status == 'EXPIRED':
        print('二维码过期，重新运行')
        os.remove(qr_path)
        exit(1)

    time.sleep(3)
else:
    print('超时未扫码')
    os.remove(qr_path)
    exit(1)

# 6. 完成登录
if login_token:
    s.post(
        'https://passport.goofish.com/login_token/login.do',
        params={'token': login_token, 'subFlow': 'DIALOG_CHECK_LOGIN_RPC',
                'nextCode': '0018', 'bizScene': 'qrcode', 'confirm': 'true'},
        data={'deviceId': cna},
        headers={**headers_passport,
                 'Content-Type': 'application/x-www-form-urlencoded',
                 'Origin': 'https://passport.goofish.com',
                 'Referer': 'https://passport.goofish.com/mini_login.htm'},
        timeout=10)

# 7. 刷新 mtop
s.post(
    'https://h5api.m.goofish.com/h5/mtop.idle.web.user.page.nav/1.0/',
    params={'jsv': '2.7.2', 'appKey': '34839810',
            't': str(int(time.time() * 1000)), 'sign': '', 'v': '1.0',
            'type': 'originaljson', 'dataType': 'json', 'timeout': '20000',
            'api': 'mtop.idle.web.user.page.nav',
            'sessionOption': 'AutoLoginOnly', 'spm_cnt': 'a21ybx.home.0.0'},
    data='data=%7B%7D', headers=headers_mtop, timeout=10)

# 8. 保存 Cookie
cookies_dict = {}
for c in s.cookies:
    if c.domain and '.goofish.com' in c.domain:
        cookies_dict[c.name] = c.value

cookies_str = '; '.join(f'{k}={v}' for k, v in cookies_dict.items())
with open('.cookies.txt', 'w') as f:
    f.write(cookies_str)

tracknick = cookies_dict.get('tracknick', '未知')
print(f'\n登录成功！用户: {tracknick}')
print('Cookie 已缓存，现在可以启动自动回复了')

os.remove(qr_path)
