"""Name the fields that differ between two tile sets.

usage: fields.py <tile dir a> <tile dir b> < list of tiles
A changed bike network shows up as bike_network (the flag) and edgeinfo (the mask).
"""
import collections, struct, sys
F3=[('forwardaccess',12),('reverseaccess',12),('up',5),('down',5),('sac',3),('cyclelane',2),('bike_network',1),('sidepath',1),('dismount',1),('sl',1),('sr',1),('shoulder',1),('lane_conn',1),('turnlanes',1),('sign',1),('internal',1),('tunnel',1),('bridge',1),('traffic_signal',1),('spare1',1),('deadend',1),('bss',1),('stop_sign',1),('yield_sign',1),('hov',1),('indoor',1),('lit',1),('dohgv',1),('eihi',1),('spare4',2)]
def name3(bit):
    for n,w in F3:
        if bit<w: return n
        bit-=w
def parse(a):
    c=struct.unpack_from('<Q',a,40)[0]; n,e=c&0x1fffff,(c>>21)&0x1fffff; t,tl=struct.unpack_from('<2I',a,48); t&=0x3fffff; tl&=0x1fffff
    w64,w72=struct.unpack_from('<2Q',a,64); signs=(w64>>24)&0xffffff; acc=w72&0xffffff
    e0=272+32*n+8*t; e1=e0+48*e; s0=e1+16*acc; t0=s0+8*signs; t1=t0+8*tl
    fw,rv,ei,tx=struct.unpack_from('<4I',a,96)
    return dict(n=n,e=e,e0=e0,e1=e1,s0=s0,t0=t0,t1=t1,fw=fw,ei=ei,tx=tx)
def norm(b):
    b=bytearray(b); p=parse(b); b[88:96]=bytes(8); b[112:116]=bytes(4); o=p['fw']
    while o<p['ei']:
        w=list(struct.unpack_from('<3Q',b,o)); via=(w[2]>>16)&31; w[2]&=(1<<47)-1
        if not (w[0]>>46)&1: w[0]&=(1<<47)-1; w[1]&=(1<<46)-1; w[2]&=~(((1<<19)-1)<<21)
        struct.pack_into('<3Q',b,o,*w); o+=24+8*via
    return bytes(b)
def diff(a,b):
    a,b=norm(a),norm(b); c=collections.Counter()
    if len(a)!=len(b): return {'size':1}
    p=parse(a); assert parse(b)==p
    for i in range(len(a)):
        if a[i]==b[i]: continue
        x=a[i]^b[i]
        if i<272: c['header']+=1
        elif p['e0']<=i<p['e1']:
            o=(i-p['e0'])%48
            for k in range(8):
                if x>>k&1:
                    if 24<=o<32: c[name3((o-24)*8+k)]+=1
                    elif 40<=o<43: c['stopimpact']+=1
                    else: c[f'edge byte {o}']+=1
        elif p['t0']<=i<p['t1']: c['turn lane text offset' if (i-p['t0'])%8>=4 else 'turn lane index']+=1
        else: c['node' if i<p['e0'] else 'sign' if p['s0']<=i<p['t0'] else 'access' if i<p['s0'] else 'bins' if i<p['fw'] else 'edgeinfo' if p['ei']<=i<p['tx'] else 'text']+=1
    return dict(c)
if __name__ == '__main__':
    a, b = sys.argv[1:3]
    tot = collections.Counter()
    for f in sys.stdin.read().split():
        x = diff(open(f'{a}/{f}', 'rb').read(), open(f'{b}/{f}', 'rb').read())
        tot.update(x)
        print(f, x)
    print('all:', dict(tot))
