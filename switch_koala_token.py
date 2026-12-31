#!/usr/bin/env python3
import sys, os, json, base64, time, subprocess, re

FRIDA_SERVER = '/data/local/tmp/frida17-server'

def adb(cmd, su=False, timeout=60):
    full = f"su -c {shq(cmd)}" if su else cmd
    return subprocess.run(['adb', 'shell', full], capture_output=True, text=True, timeout=timeout)

def shq(s):
    return "'" + str(s).replace("'", "'\\''") + "'"

def main():
    if len(sys.argv) < 2:
        print("Usage: switch_koala_token.py <token or path to a token file> [--no-restart] [--keep-env]"); sys.exit(1)
    tok_arg = sys.argv[1]
    do_restart = '--no-restart' not in sys.argv
    keep_env = '--keep-env' in sys.argv

    token = open(tok_arg).read().strip() if os.path.isfile(tok_arg) else tok_arg.strip()
    assert len(token) == 326, f"abnormal token length: {len(token)}"
    inner = base64.b64decode(token + '=' * (-len(token) % 4))
    payload = json.loads(base64.urlsafe_b64decode(inner.split(b'.')[1] + b'=='))
    uid = payload['userId']
    print(f"[1/6] token Decoded: userId={uid}, exp={time.strftime('%Y-%m-%d', time.localtime(payload['exp']))}")

    sys.path.insert(0, '/tmp')
    import koala_api
    koala_api.TOKEN = token
    r = koala_api.call("GET", "/v2/user/master/getUserCenter", params={"language": "zh"})
    j = r.json()
    assert j.get('code') == 200, f"server-side validation failed: {j}"
    res = j['result']
    show = res.get('showName')
    print(f"[1/6] server side validation OK: showName={show}, masterId={res.get('masterId')}, koalaCount={res.get('koalaCount')}, invitationCode={res.get('invitationCode')}")

    se = adb('getenforce', su=True).stdout.strip()
    if se == 'Enforcing':
        adb('setenforce 0', su=True)
        print("[2/6] SELinux: Enforcing -> Permissive")
    fr = adb('ps -A -o USER,PID,NAME | grep -i frida17 | grep -v grep', su=True).stdout.strip()
    if fr and fr.startswith('root'):
        print(f"[2/6] frida-server already running(root): pid={fr.split()[1]}")
    else:
        if fr:  
            adb(f'kill -9 {fr.split()[1]}', su=True)
        subprocess.Popen(['adb', 'shell', f'su -c {shq(f"nohup {FRIDA_SERVER} -D > /dev/null 2>&1 &")}'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        fr = adb('ps -A -o USER,PID,NAME | grep -i frida17 | grep -v grep', su=True).stdout.strip()
        assert fr.startswith('root'), f"frida-server startup failed: {fr}"
        print(f"[2/6] frida-server started(root): pid={fr.split()[1]}")

    pid = adb('pidof com.koala.remit').stdout.strip()
    if not pid:
        adb('am start -n com.koala.remit/.MainActivity')
        time.sleep(10)
        pid = adb('pidof com.koala.remit').stdout.strip()
    assert pid, "App unable to start"
    print(f"[3/6] App pid={pid}")

    user = dict(res)
    user['username'] = ''
    user['token'] = token
    user_json = json.dumps(user, ensure_ascii=False, separators=(',', ':'))
    b64u = base64.b64encode(user_json.encode()).decode()
    b64t = base64.b64encode(token.encode()).decode()

    js = f"""
Java.perform(function() {{
    var Base64 = Java.use('android.util.Base64');
    var Str = Java.use('java.lang.String');
    var userStr = Str.$new(Base64.decode('{b64u}', 0), 'UTF-8');
    var langStr = Str.$new(Base64.decode('emg=', 0), 'UTF-8');
    var tokStr = Str.$new(Base64.decode('{b64t}', 0), 'UTF-8');
    Java.choose('com.emeraldsanto.encryptedstorage.RNEncryptedStorageModule', {{
        onMatch: function(m) {{
            var prefs = m.sharedPreferences.value;
            var editor = prefs.edit();
            editor.putString('token', tokStr);
            editor.putString('user', userStr);
            editor.putString('language', langStr);
            console.log('COMMIT=' + editor.commit());
            console.log('RB-TOKEN len=' + String(prefs.getString('token','')).length);
            console.log('RB-USER len=' + String(prefs.getString('user','')).length);
            console.log('RB-LANG=' + String(prefs.getString('language','')));
        }},
        onComplete: function() {{}}
    }});
}});
"""
    open('/tmp/_switch_once.js', 'w').write(js)
    out = subprocess.run(['frida', '-U', '-p', pid, '-l', '/tmp/_switch_once.js'],
                         input='sleep 15\n', capture_output=True, text=True, timeout=90)
    o = out.stdout + out.stderr
    commit = re.search(r'COMMIT=(\w+)', o)
    assert commit and commit.group(1) == 'true', f"frida write failed:\n{o[-500:]}"
    print(f"[4/6] frida write successfully: token=326, user={len(user_json)} strings, language=zh")

    if do_restart:
        adb('am force-stop com.koala.remit')
        time.sleep(2)
        adb('am start -n com.koala.remit/.MainActivity')
        time.sleep(14)
        pid2 = adb('pidof com.koala.remit').stdout.strip()
        print(f"[5/6] App cold reboot performed pid={pid2}")
        print(f"[6/6] restarted; please manually verify your login status, identity: {show}")
    else:
        print("[5/6] --no-restart")

    if not keep_env:
        adb('kill -9 ' + fr.split()[1], su=True)
        adb('setenforce 1', su=True)
        print("frida-server has been stopped, and selinux has been restored to enforcing mode.")
    else:
        print("--keep-env")
    print("done")

if __name__ == '__main__':
    main()
