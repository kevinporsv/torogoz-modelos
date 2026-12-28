# Como ppocrv6/preparar.py, pero acepta diccionarios a los que les faltan letras raras (quedan apagadas)
import onnx,sys,numpy as np
from onnx import numpy_helper as nh, helper as h, TensorProto as T
import onnxslim
ABC=" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz°ÁÉÍÓÚÑÜÇÃÕáéíóúñüçãõ"
src,dst,dicf=sys.argv[1:4]
dic=open(dicf,encoding='utf-8').read().split('\n')+[' ']
m=onnxslim.slim(onnx.load(src))
ix=[0]+[dic.index(c)+1 if c in dic else -1 for c in ABC]; falt=[i for i,v in enumerate(ix) if v<0]; print('apagadas',[ABC[i-1] for i in falt])
for t in list(m.graph.initializer):
    a=nh.to_array(t)
    if a.ndim and a.shape[-1]==len(dic)+1:
        b=a[...,[max(v,0) for v in ix]].copy()
        if b.ndim==1: b[falt]=-1e4
        else: b[...,falt]=0
        t.CopyFrom(nh.from_array(b,t.name)); print('podado',t.name,a.shape,'→',b.shape)
nuevos=[]
for t in m.graph.initializer:
    if t.data_type==T.FLOAT and np.prod(t.dims)>=256:
        a=nh.to_array(t); b=a.astype(np.float16); assert np.isfinite(b).all(),t.name
        n=t.name; t.CopyFrom(nh.from_array(b,n+'_16')); nuevos.append(h.make_node('Cast',[n+'_16'],[n],to=T.FLOAT,name='c16_'+n))
k=list(m.graph.node); del m.graph.node[:]; m.graph.node.extend(nuevos+k)
del m.metadata_props[:]; del m.graph.value_info[:]
m.graph.output[0].type.tensor_type.shape.dim[2].dim_value=len(ABC)+1
e=m.metadata_props.add(); e.key='character'; e.value=ABC
onnx.checker.check_model(m); onnx.save(m,dst)
