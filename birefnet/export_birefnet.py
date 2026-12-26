import sys, torch
sys.path.insert(0, '/home/claude/zhengpeng7/birefnet')
from models.birefnet import BiRefNet
from safetensors.torch import load_file
from torch.onnx import register_custom_op_symbolic
from torch.onnx.symbolic_helper import _get_const
def sym(g, input, weight, offset, mask, bias, stride_h, stride_w, pad_h, pad_w, dil_h, dil_w, n_weight_grps, n_offset_grps, use_mask):
    sh, sw, ph, pw, dh, dw = [_get_const(v, 'i', '') for v in (stride_h, stride_w, pad_h, pad_w, dil_h, dil_w)]
    um = _get_const(use_mask, 'b', '')
    return g.op('DeformConv', *([input, weight, offset, bias] + ([mask] if um else [])), strides_i=[sh, sw], pads_i=[ph, pw, ph, pw], dilations_i=[dh, dw], group_i=_get_const(n_weight_grps, 'i', ''), offset_group_i=_get_const(n_offset_grps, 'i', ''))
register_custom_op_symbolic('torchvision::deform_conv2d', sym, 19)
R = int(sys.argv[1])
m = BiRefNet(bb_pretrained=False); m.load_state_dict(load_file('/tmp/bir/lite.safetensors')); m.eval()
class W(torch.nn.Module):
    def __init__(s, m): super().__init__(); s.m = m
    def forward(s, x): return s.m(x)[-1].sigmoid()
x = torch.rand(1, 3, R, R)
torch.onnx.export(W(m).eval(), x, f'/tmp/bir/birefnet_lite_{R}.onnx', input_names=['image'], output_names=['mask'], opset_version=19, do_constant_folding=True, dynamo=False)
print('exportado', R)
