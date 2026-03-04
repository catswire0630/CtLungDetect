import torch
import torch.nn as nn


class ConvBlock(nn.Module):
    """标准的连续两次卷积块 (Conv -> BatchNorm -> ReLU)"""

    def __init__(self, in_ch, out_ch):
        super(ConvBlock, self).__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, kernel_size=3, stride=1, padding=1, bias=True),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, kernel_size=3, stride=1, padding=1, bias=True),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.conv(x)


class UpConv(nn.Module):
    """上采样块 (转置卷积)"""

    def __init__(self, in_ch, out_ch):
        super(UpConv, self).__init__()
        self.up = nn.Sequential(
            nn.Upsample(scale_factor=2),
            nn.Conv2d(in_ch, out_ch, kernel_size=3, stride=1, padding=1, bias=True),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.up(x)


class AttentionBlock(nn.Module):


    def __init__(self, F_g, F_l, F_int):
        super(AttentionBlock, self).__init__()
        self.W_g = nn.Sequential(
            nn.Conv2d(F_g, F_int, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(F_int)
        )
        self.W_x = nn.Sequential(
            nn.Conv2d(F_l, F_int, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(F_int)
        )
        self.psi = nn.Sequential(
            nn.Conv2d(F_int, 1, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(1),
            nn.Sigmoid()  # 输出 0~1 的权重矩阵
        )
        self.relu = nn.ReLU(inplace=True)

    def forward(self, g, x):
        g1 = self.W_g(g)
        x1 = self.W_x(x)
        psi = self.relu(g1 + x1)
        psi = self.psi(psi)

        # 将注意力权重矩阵与原始特征图相乘，高亮病灶，抑制背景
        return x * psi


class AttentionUNet(nn.Module):
    """完整的 Attention U-Net 架构"""

    def __init__(self, img_ch=1, output_ch=1):
        super(AttentionUNet, self).__init__()

        # 最大池化层 (下采样)
        self.Maxpool = nn.MaxPool2d(kernel_size=2, stride=2)

        # 编码器部分 (Encoder)
        self.Conv1 = ConvBlock(in_ch=img_ch, out_ch=64)
        self.Conv2 = ConvBlock(in_ch=64, out_ch=128)
        self.Conv3 = ConvBlock(in_ch=128, out_ch=256)
        self.Conv4 = ConvBlock(in_ch=256, out_ch=512)
        self.Conv5 = ConvBlock(in_ch=512, out_ch=1024)

        # 解码器部分 (Decoder)
        self.Up5 = UpConv(in_ch=1024, out_ch=512)
        self.Att5 = AttentionBlock(F_g=512, F_l=512, F_int=256)  # 加入注意力
        self.Up_conv5 = ConvBlock(in_ch=1024, out_ch=512)

        self.Up4 = UpConv(in_ch=512, out_ch=256)
        self.Att4 = AttentionBlock(F_g=256, F_l=256, F_int=128)  # 加入注意力
        self.Up_conv4 = ConvBlock(in_ch=512, out_ch=256)

        self.Up3 = UpConv(in_ch=256, out_ch=128)
        self.Att3 = AttentionBlock(F_g=128, F_l=128, F_int=64)  # 加入注意力
        self.Up_conv3 = ConvBlock(in_ch=256, out_ch=128)

        self.Up2 = UpConv(in_ch=128, out_ch=64)
        self.Att2 = AttentionBlock(F_g=64, F_l=64, F_int=32)  # 加入注意力
        self.Up_conv2 = ConvBlock(in_ch=128, out_ch=64)

        # 最后的输出层，用 1x1 卷积将通道数降为类别数 (二分类就是 1)
        self.Conv_1x1 = nn.Conv2d(64, output_ch, kernel_size=1, stride=1, padding=0)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # ------ 编码器 (下采样) ------
        e1 = self.Conv1(x)

        e2 = self.Maxpool(e1)
        e2 = self.Conv2(e2)

        e3 = self.Maxpool(e2)
        e3 = self.Conv3(e3)

        e4 = self.Maxpool(e3)
        e4 = self.Conv4(e4)

        e5 = self.Maxpool(e4)
        e5 = self.Conv5(e5)

        # ------ 解码器 (上采样 + 注意力 + 拼接) ------
        d5 = self.Up5(e5)
        x4 = self.Att5(g=d5, x=e4)  # 注意力门控
        d5 = torch.cat((x4, d5), dim=1)  # 跳跃连接拼接
        d5 = self.Up_conv5(d5)

        d4 = self.Up4(d5)
        x3 = self.Att4(g=d4, x=e3)
        d4 = torch.cat((x3, d4), dim=1)
        d4 = self.Up_conv4(d4)

        d3 = self.Up3(d4)
        x2 = self.Att3(g=d3, x=e2)
        d3 = torch.cat((x2, d3), dim=1)
        d3 = self.Up_conv3(d3)

        d2 = self.Up2(d3)
        x1 = self.Att2(g=d2, x=e1)
        d2 = torch.cat((x1, d2), dim=1)
        d2 = self.Up_conv2(d2)

        # ------ 输出层 ------
        out = self.Conv_1x1(d2)
        out = self.sigmoid(out)  # 将输出压缩到 0~1 的概率值

        return out


if __name__ == '__main__':
    print("正在实例化 Attention U-Net 模型...")
    # 假设输入是单通道的医学图像 (CT 黑白图)，输出是单通道的掩膜 (Mask)
    model = AttentionUNet(img_ch=1, output_ch=1)

    dummy_input = torch.randn(1, 1, 512, 512)
    print(f"模拟输入图像形状: {dummy_input.shape}")

    output = model(dummy_input)
    print(f"模型输出掩膜形状: {output.shape}")

    if output.shape == dummy_input.shape:
        print("✅ 模型结构测试通过！输入输出尺寸一致。")