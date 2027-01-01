import sys,re;sys.path.insert(0,'tools');import pine;from cs import U2C
m=pine.mem();open('ram.bin','wb').write(m)
for w in sys.argv[1:]:
    p=b''.join(re.escape(bytes([U2C[c]&255]))+b'['+b''.join(re.escape(bytes([U2C[c]>>8|k<<5])) for k in range(8))+b']' for c in w)
    print(w,[hex(x.start()+0x100000) for x in re.finditer(p,m,re.S)][:10])
