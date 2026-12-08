"""Compact CNN classifier for 32x32 grayscale chess figurines: ['N', 'B', 'R', 'Q', 'K', 'OTHER']."""

from __future__ import annotations

import copy
import torch
import torch.nn as nn


class FigurineNet(nn.Module):
    """Lightweight 6-layer CNN (~70k params, ~280 KB fp32 ONNX) with 2x2 spatial quadrant pooling."""

    def __init__(self, num_classes: int = 6, dropout: float = 0.15) -> None:
        super().__init__()
        self.features = nn.Sequential(
            # 32x32 -> 32x32
            nn.Conv2d(1, 20, kernel_size=3, stride=1, padding=1, bias=False),
            nn.BatchNorm2d(20),
            nn.ReLU(inplace=True),
            # 32x32 -> 16x16
            nn.Conv2d(20, 24, kernel_size=3, stride=2, padding=1, bias=False),
            nn.BatchNorm2d(24),
            nn.ReLU(inplace=True),
            # 16x16 -> 16x16
            nn.Conv2d(24, 40, kernel_size=3, stride=1, padding=1, bias=False),
            nn.BatchNorm2d(40),
            nn.ReLU(inplace=True),
            # 16x16 -> 8x8
            nn.Conv2d(40, 40, kernel_size=3, stride=2, padding=1, bias=False),
            nn.BatchNorm2d(40),
            nn.ReLU(inplace=True),
            # 8x8 -> 8x8
            nn.Conv2d(40, 64, kernel_size=3, stride=1, padding=1, bias=False),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            # 8x8 -> 4x4
            nn.Conv2d(64, 64, kernel_size=3, stride=2, padding=1, groups=2, bias=False),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
        )
        # Preserve top/bottom & left/right spatial quadrants (4x4 -> 2x2)
        self.pool = nn.AvgPool2d(kernel_size=2, stride=2)
        self.drop = nn.Dropout(p=dropout)
        self.head = nn.Linear(64 * 2 * 2, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        x = self.pool(x)
        x = torch.flatten(x, 1)
        x = self.drop(x)
        return self.head(x)


def fuse_conv_bn(model: FigurineNet) -> nn.Module:
    """Fold BatchNorm2d into preceding Conv2d layers for faster, smaller ONNX inference."""
    m = copy.deepcopy(model).eval()
    fused_layers: list[nn.Module] = []
    layers = list(m.features.children())
    i = 0
    while i < len(layers):
        layer = layers[i]
        if isinstance(layer, nn.Conv2d) and i + 1 < len(layers) and isinstance(layers[i + 1], nn.BatchNorm2d):
            bn = layers[i + 1]
            conv = nn.Conv2d(
                layer.in_channels,
                layer.out_channels,
                layer.kernel_size,
                stride=layer.stride,
                padding=layer.padding,
                dilation=layer.dilation,
                groups=layer.groups,
                bias=True,
            )
            w = layer.weight.detach()
            b = torch.zeros(layer.out_channels, device=w.device, dtype=w.dtype) if layer.bias is None else layer.bias.detach()
            scale = bn.weight.detach() / torch.sqrt(bn.running_var.detach() + bn.eps)
            conv.weight.data.copy_(w * scale.view(-1, 1, 1, 1))
            conv.bias.data.copy_((b - bn.running_mean.detach()) * scale + bn.bias.detach())
            fused_layers.append(conv)
            i += 2
        else:
            fused_layers.append(layer)
            i += 1

    class InferenceNet(nn.Module):
        def __init__(self, feats: nn.Sequential, pool: nn.Module, head: nn.Linear) -> None:
            super().__init__()
            self.features = feats
            self.pool = pool
            self.head = head

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            x = self.features(x)
            x = self.pool(x)
            x = torch.flatten(x, 1)
            return self.head(x)

    return InferenceNet(nn.Sequential(*fused_layers), m.pool, m.head).eval()
