#!/usr/bin/env python3
"""Foreground, loopback-only Skydive lab. Requires Linux x86_64, Python 3.9+."""
import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import re
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import audit

BASE = Path(__file__).resolve().parent
URL = 'https://github.com/skydive-project/skydive/releases/download/v0.28.0/skydive'
SHA = 'a3366c2af07cdb2e8cf6e576c16199bc802f0eb7a489f152cfa18bb249fc73c3'
LOCAL = '127.0.0.1'


def verify(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError('Unexpected Skydive binary SHA256. Refusing to run.')


def binary():
    cache = Path.home()/'.cache'/'devlab-skydive'
    cache.mkdir(mode=0o700,parents=True,exist_ok=True)
    path = cache/'skydive-0.28.0'
    if not path.exists():
        print('Downloading pinned Linux amd64 release from GitHub...', flush=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            part = Path(tmp)/'download'
            with urllib.request.urlopen(URL, timeout=90) as src, part.open('xb') as dst:
                while chunk := src.read(1024 * 1024):
                    dst.write(chunk)
            verify(part)
            part.chmod(0o700)
            part.replace(path)
    verify(path)
    return path


def preflight(smoke):
    if os.geteuid()==0:
        raise ValueError('Use an unprivileged user, without sudo.')
    if platform.system()!='Linux' or platform.machine()!='x86_64':
        raise ValueError('This binary is pinned for x86_64 Linux.')
    for port,kind in [(8081,1),(8082,1),(8082,2),(12379,1),(12380,1)]:
        with socket.socket(socket.AF_INET,kind) as s:
            if kind==1:
                s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            try:
                s.bind((LOCAL,port))
                if kind==1:
                    s.listen()
            except OSError as exc:
                raise ValueError(f'Port {port} unavailable. No existing service will be stopped.') from exc
    if smoke:
        return '',set()
    return libvirt_connection()


def libvirt_connection():
    for name in ('libvirt-sock-ro','virtqemud-sock-ro'):
        sock = Path('/run/libvirt')/name
        if sock.is_socket() and os.access(sock,os.W_OK):
            break
    else:
        raise ValueError('No accessible read-only libvirt socket. Check libvirtd/virtqemud and user access.')
    uri = 'qemu+unix:///system?socket='+str(sock)
    result = subprocess.run(['virsh','--readonly','--connect',uri,'list','--name'],
                            capture_output=True,text=True,timeout=12,check=True)
    return str(sock),set(result.stdout.splitlines())-{''}


def get(path,pw=None):
    c=http.client.HTTPConnection(LOCAL,8082,timeout=3)
    headers={}
    if pw:
        headers['Authorization']='Basic '+base64.b64encode(('viewer:'+pw).encode()).decode()
    try:
        c.request('GET','/api/'+path,headers=headers)
        r=c.getresponse()
        return r.status,r.read()
    finally:
        c.close()


def health(pw,expected,smoke):
    code,body=get('topology',pw)
    if code!=200:
        return False,'Waiting for graph'
    nodes=json.loads(body)
    meta=[n['Metadata'] for n in nodes.get('Nodes',[]) or []]
    guests={n['Name'] for n in meta if n.get('Type')=='libvirt'}
    bridges=sum(n.get('Type')=='bridge' for n in meta)
    pairs=sum(e['Metadata'].get('RelationType')=='vlayer2' for e in nodes.get('Edges',[]) or [])
    msg=f'{len(meta)} nodes, {len(guests)} domains, {bridges} bridges, {pairs} virtual links, {len(expected-guests)} unseen running guests'
    connected=any(n.get('Type')=='host' for n in meta)
    return connected and (smoke or bool(guests and pairs and not expected-guests)),msg


def run(args):
    os.umask(0o077)
    if args.inventory:
        if os.geteuid() == 0:
            raise ValueError('Use an unprivileged user, without sudo.')
        sock, active = libvirt_connection()
        print(json.dumps(audit.inventory(sock, active)))
        return
    sock,expected=preflight(args.smoke)
    print('Preflight OK.',sock or 'Smoke test only',len(expected),'running domains reported')
    if args.check:
        return
    exe=binary()
    pw,internal=secrets.token_hex(12),secrets.token_hex(24)
    host=re.sub('[^a-zA-Z0-9._-]','-',socket.gethostname())
    cfg=(BASE/'skydive.yml.in').read_text().replace('@HOST@',host).replace('@VIEWER@',pw).replace('@INTERNAL@',internal).replace('@SOCKET@',sock)
    if args.smoke:
        cfg=cfg.replace('probes: [libvirt]','probes: []')
    with tempfile.TemporaryDirectory(prefix='devlab-sky-') as tmp:
        folder=Path(tmp)
        children=[]
        def start(role):
            path=folder/(role+'.yml')
            path.write_text(cfg+("analyzers: ['127.0.0.1:8082']\n" if role=='agent' else ''))
            env={'HOME':tmp,'PATH':'/usr/bin:/bin','LANG':'C','GOMAXPROCS':'2'}
            with (folder/(role+'.log')).open('wb') as log:
                children.append(subprocess.Popen([exe,role,'-c',path],cwd=tmp,env=env,
                                                 stdout=log,stderr=subprocess.STDOUT))
        def check():
            if any(p.poll() is not None for p in children):
                raise RuntimeError('Skydive exited unexpectedly. Check the temporary logs during startup.')
        try:
            print('Private runtime directory:',tmp,flush=True)
            start('analyzer')
            for _ in range(60):
                check()
                try:
                    if get('topology',pw)[0]==200:
                        break
                except OSError:
                    pass
                time.sleep(.25)
            else:
                raise RuntimeError('Analyzer failed to become ready')
            if get('topology')[0] not in (401,403) or any(get(x,pw)[0] not in (403,405) for x in ('capture','injectpacket')):
                raise RuntimeError('Unexpected guest access policy')
            start('agent')
            for _ in range(45):
                check()
                ready,msg=health(pw,expected,args.smoke)
                if ready:
                    break
                time.sleep(.5)
            print(msg,flush=True)
            if args.smoke:
                if not ready:
                    raise RuntimeError('No host node from agent')
                print('Smoke test passed. No libvirt check performed.')
                return
            if not ready:
                print('PARTIAL: agent has not confirmed all running domains.')
            def report():
                try:
                    interfaces, masters = audit.inspect_host(sock)
                    status, payload = get('topology',pw)
                    if status != 200:
                        raise ValueError('Graph unavailable')
                    result = audit.compare(json.loads(payload),interfaces,masters)
                except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError,
                        http.client.HTTPException) as exc:
                    result = dict(result='PENDING', reason=type(exc).__name__)
                print('C8000V audit',json.dumps(result),flush=True)

            report()
            print('Open http://127.0.0.1:18082 via SSH. User viewer. Session password:',pw,flush=True)
            print('Press Enter to repeat the audit or Ctrl+C to stop.',flush=True)
            while True:
                check()
                if sys.stdin.isatty():
                    import select
                    if select.select([sys.stdin],[],[],2)[0]:
                        if not sys.stdin.readline():
                            return
                        report()
                else:
                    time.sleep(2)
        finally:
            for p in reversed(children):
                if p.poll() is None:
                    p.terminate()
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        p.kill()
                        p.wait()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--inventory',action='store_true',help='compare persistent NICs without starting Skydive')
    mode.add_argument('--check',action='store_true',help='local checks only, no download')
    mode.add_argument('--smoke',action='store_true',help='test agent and analyzer without libvirt')
    mode.add_argument('--live',action='store_true',help='start the viewer for this session')
    args=parser.parse_args()
    args.check=not (args.live or args.smoke or args.inventory)
    def interrupt(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,interrupt)
    try:
        run(args)
    except KeyboardInterrupt:
        print('Stopped.')
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as err:
        sys.exit(str(err))
