"""Minimal NEC V810 disassembler for the Farland Story FX boot program."""
import struct
LOAD=0x8000; ISO_EXE=0x1000; EXE_LEN=384*2048
R=['r%d'%i for i in range(32)]; R[3]='sp'; R[4]='gp'; R[5]='tp'; R[31]='lp'
F1=['mov','add','sub','cmp','shl','shr','jmp','sar','mul','div','mulu','divu','or','and','xor','not']
F2=['mov','add','setf','cmp','shl','shr','cli','sar','trap','reti','halt',None,'ldsr','stsr','sei','bstr']
CC=['bv','bl','be','bnh','bn','br','blt','ble','bnv','bnl','bne','bh','bp','nop','bge','bgt']
F5={0x28:'movea',0x29:'addi3',0x2a:'jr',0x2b:'jal',0x2c:'ori',0x2d:'andi',0x2e:'xori',0x2f:'movhi'}
F6={0x30:'ld.b',0x31:'ld.h',0x33:'ld.w',0x34:'st.b',0x35:'st.h',0x37:'st.w',0x38:'in.b',0x39:'in.h',0x3a:'caxi',0x3b:'in.w',0x3c:'out.b',0x3d:'out.h',0x3f:'out.w'}
def sx(v,b): return v-(1<<b) if v>>(b-1)&1 else v
def decode(mem,off,pc):
    """-> (size, mnemonic, fields)"""
    h=struct.unpack_from('<H',mem,off)[0]; op=h>>10; r2=h>>5&31; r1=h&31
    if op<16: return 2,F1[op],(r1,r2)
    if op<32:
        n=F2[op-16]
        if n is None: return 2,'?',(h,)
        imm=r1 if n in('setf','shl','shr','sar','trap','ldsr','stsr','bstr') else sx(r1,5)
        return 2,n+'i' if n in('mov','add','cmp','shl','shr','sar') else n,(imm,r2)
    if op>>3==4:
        return 2,CC[h>>9&15],(pc+sx(h&0x1fe,9),)
    if off+4>len(mem): return 2,'?',(h,)
    h2=struct.unpack_from('<H',mem,off+2)[0]
    if op in(0x2a,0x2b): return 4,F5[op],((pc+(sx(((h&0x3ff)<<16)|h2,26)&~1))&0xffffffff,)
    if op in F5: return 4,F5[op],(h2 if op in(0x2c,0x2d,0x2e) else sx(h2,16),r1,r2)
    if op in F6: return 4,F6[op],(sx(h2,16),r1,r2)
    if op==0x3e: return 4,'fpu%x'%(h2>>10),(r1,r2)
    return 2,'?',(h,)
def fmt(n,f):
    if n in('jr','jal') or (n in CC and n!='nop'): return '%-6s 0x%x'%(n,f[0])
    if n=='nop' or n=='?': return n
    if n in('movea','addi3','ori','andi','xori','movhi'): return '%-6s 0x%x, %s, %s'%(n,f[0]&0xffff,R[f[1]],R[f[2]])
    if n[:3] in('ld.','in.','cax'): return '%-6s %d[%s], %s'%(n,f[0],R[f[1]],R[f[2]])
    if n[:3] in('st.','out'): return '%-6s %s, %d[%s]'%(n,R[f[2]],f[0],R[f[1]])
    if n=='jmp': return 'jmp    [%s]'%R[f[0]]
    if n.endswith('i') or n in('setf','trap','ldsr','stsr','bstr'): return '%-6s %d, %s'%(n,f[0],R[f[1]])
    return '%-6s %s, %s'%(n,R[f[0]],R[f[1]])
def disasm(exe,start,end):
    pc=start
    hi={}
    while pc<end:
        s,n,f=decode(exe,pc-LOAD,pc); note=''
        if n=='movhi': hi[f[2]]=(hi.get(f[1],0) if f[1] else 0)+((f[0]&0xffff)<<16)
        elif n in('movea','addi3') and f[1] in hi:
            v=(hi[f[1]]+f[0])&0xffffffff; hi[f[2]]=v; note='  ; =0x%x'%v
        elif (n[:3] in('ld.','st.')) and f[1] in hi:
            note='  ; @0x%x'%((hi[f[1]]+f[0])&0xffffffff)
            if n[0]=='l': hi.pop(f[2],None)
        elif len(f)==2 and n not in('cmp','cmpi'): hi.pop(f[1],None)
        yield pc,s,n,f,fmt(n,f)+note
        pc+=s
if __name__=='__main__':
    import sys
    d=open(sys.argv[1],'rb'); d.seek(ISO_EXE); exe=d.read(EXE_LEN)
    for pc,s,n,f,t in disasm(exe,int(sys.argv[2],16),int(sys.argv[3],16)): print('%06x  %s'%(pc,t))
