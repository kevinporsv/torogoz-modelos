"""Uso: python preparar.py origen.onnx destino.onnx diccionario.txt   (diccionario "-" para el que encuentra renglones)

Quita del lector PP-OCRv6 los caracteres que no se usan (chino, etc.) y guarda los pesos en 16 bits.
El cálculo sigue en 32 bits: cada peso lleva un Cast que ONNX Runtime resuelve al cargar."""
import onnx,sys,numpy as np
from onnx import numpy_helper as nh, helper as h, TensorProto as T
import onnxslim
ABC=" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz°ÁÉÍÓÚÑÜÇÃÕáéíóúñüçãõ"
def podar(m,dic):
    ix=[0]+[dic.index(c)+1 for c in ABC]
    for t in list(m.graph.initializer):
        a=nh.to_array(t)
        if a.ndim and a.shape[-1]==len(dic)+1:
            t.CopyFrom(nh.from_array(a[...,ix].copy(),t.name)); print('podado',t.name,a.shape,'→',len(ix))
def f16(m):
    nuevos=[]
    for t in m.graph.initializer:
        if t.data_type==T.FLOAT and np.prod(t.dims)>=256:
            a=nh.to_array(t); b=a.astype(np.float16); assert np.isfinite(b).all(),t.name
            n=t.name; t.CopyFrom(nh.from_array(b,n+'_16')); nuevos.append(h.make_node('Cast',[n+'_16'],[n],to=T.FLOAT,name='c16_'+n))
    k=list(m.graph.node); del m.graph.node[:]; m.graph.node.extend(nuevos+k)
src,dst,dicf=sys.argv[1:4]
m=onnxslim.slim(onnx.load(src))
if dicf!='-':
    dic=open(dicf,encoding='utf-8').read().split('\n'); podar(m,dic)
f16(m)
del m.metadata_props[:]; del m.graph.value_info[:]   # las medidas guardadas ya no valen
if dicf!='-': m.graph.output[0].type.tensor_type.shape.dim[2].dim_value=len(ABC)+1
if dicf!='-': e=m.metadata_props.add(); e.key='character'; e.value=ABC
onnx.checker.check_model(m); onnx.save(m,dst)
