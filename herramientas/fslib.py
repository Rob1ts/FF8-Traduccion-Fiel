import struct, os

def lzss_decompress(data, out_size=None, max_out=None):
    i=0; out=bytearray(); n=len(data)
    while i<n:
        flags=data[i]; i+=1
        for bit in range(8):
            if i>=n: break
            if flags & (1<<bit):
                out.append(data[i]); i+=1
            else:
                if i+1>=n: i=n; break
                lo=data[i]; hi=data[i+1]; i+=2
                off = lo | ((hi & 0xF0)<<4)
                length = (hi & 0x0F)+3
                ref = len(out) - ((len(out)+0xFEE-off) & 0xFFF)
                for k in range(length):
                    out.append(out[ref] if ref>=0 else 0)
                    ref+=1
            if out_size and len(out)>=out_size:
                return bytes(out)
            if max_out and len(out)>=max_out:
                return bytes(out)
    return bytes(out)

def lz4_block_decompress(src, out_size):
    # LZ4 block format
    i=0; out=bytearray()
    n=len(src)
    while i<n:
        token=src[i]; i+=1
        lit=token>>4
        if lit==15:
            while True:
                if i>=n: raise ValueError('lz4: longitud de literales truncada')
                b=src[i]; i+=1; lit+=b
                if b!=255: break
        # el ultimo tramo de literales suele pasarse en 4 bytes (marcador de fin
        # recortado): se copia lo que quede y se sale, como hace el juego
        out += src[i:i+lit]; i+=lit
        if i>=n: break
        if i+2>n: raise ValueError('lz4: offset truncado')
        off=src[i]|(src[i+1]<<8); i+=2
        mlen=token&0xF
        if mlen==15:
            while True:
                if i>=n: raise ValueError('lz4: longitud de match truncada')
                b=src[i]; i+=1; mlen+=b
                if b!=255: break
        mlen+=4
        start=len(out)-off
        if off==0 or start<0: raise ValueError('lz4: offset invalido %d' % off)
        for k in range(mlen):
            out.append(out[start+k])
    if out_size and len(out)>out_size:
        out=out[:out_size]
    return bytes(out)

class Archive:
    def __init__(self, fi, fl, fs):
        self.fs=fs
        self.names=[l for l in fl.decode('cp1252','replace').split('\r\n') if l]
        self.entries=[]
        for i in range(0,len(fi)-11,12):
            usize,off,comp=struct.unpack_from('<III',fi,i)
            self.entries.append((usize,off,comp))
        self.by_name={os.path.basename(n.replace('\\','/')).lower():i for i,n in enumerate(self.names)}
    def __len__(self): return len(self.entries)
    def raw(self,i):
        usize,off,comp=self.entries[i]
        if comp==0:
            return self.fs[off:off+usize]
        elif comp==1:
            csize=struct.unpack_from('<I',self.fs,off)[0]
            return lzss_decompress(self.fs[off+4:off+4+csize], out_size=usize)
        elif comp==2:
            sec,=struct.unpack_from('<I',self.fs,off)
            magic=self.fs[off+4:off+8]
            usize2,=struct.unpack_from('<I',self.fs,off+8)
            return lz4_block_decompress(self.fs[off+12:off+sec], usize2)
        else:
            raise ValueError('comp %d'%comp)
    def get(self,name):
        return self.raw(self.by_name[name.lower()])
    def names_list(self):
        return self.names

def open_archive(base):
    with open(base+'.fi','rb') as f: fi=f.read()
    with open(base+'.fl','rb') as f: fl=f.read()
    with open(base+'.fs','rb') as f: fs=f.read()
    return Archive(fi,fl,fs)

if __name__=='__main__':
    import sys
    a=open_archive(sys.argv[1])
    print(len(a),'entries')
    for i,n in enumerate(a.names[:10]):
        print(i,n,a.entries[i])
