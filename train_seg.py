import os
import glob
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import albumentations as A

from model_seg.attention_unet import AttentionUNet


class DiceBCELoss(nn.Module):
    def __init__(self, weight=None, size_average=True):
        super(DiceBCELoss, self).__init__()

    def forward(self, inputs, targets, smooth=1):

        inputs = inputs.view(-1)
        targets = targets.view(-1)

        # 计算交集 (只有同时为1的地方相乘才不为0)
        intersection = (inputs * targets).sum()
        dice_loss = 1 - (2. * intersection + smooth) / (inputs.sum() + targets.sum() + smooth)

        # 结合传统的 BCE Loss
        BCE = nn.BCELoss()(inputs, targets)
        Dice_BCE = BCE + dice_loss

        return Dice_BCE


# ================= 1. 定义数据集加载器 (加入数据增强) =================
class LUNADataset(Dataset):
    def __init__(self, image_dir, mask_dir, is_train=True):
        self.image_paths = sorted(glob.glob(os.path.join(image_dir, "*_img.npy")))
        self.mask_paths = sorted(glob.glob(os.path.join(mask_dir, "*_mask.npy")))
        assert len(self.image_paths) == len(self.mask_paths), "图片和Mask的数量不一致！"

        self.is_train = is_train

        if self.is_train:
            self.transform = A.Compose([
                A.HorizontalFlip(p=0.5),
                A.VerticalFlip(p=0.5),
                A.RandomRotate90(p=0.5),
                A.ShiftScaleRotate(shift_limit=0.0625, scale_limit=0.1, rotate_limit=45, p=0.5),
                A.ElasticTransform(alpha=1, sigma=50, p=0.2),  # 删除了 alpha_affine 修复警告
                A.GaussNoise(var_limit=(10.0, 50.0), p=0.2),
            ])
        else:
            self.transform = None

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        # 强制转换为 float32 格式
        img = np.load(self.image_paths[idx]).astype(np.float32)
        mask = np.load(self.mask_paths[idx]).astype(np.float32)

        # 让图片和 Mask 同步发生形变
        if self.is_train and self.transform is not None:
            augmented = self.transform(image=img, mask=mask)
            img = augmented['image']
            mask = augmented['mask']

        # 转换为 PyTorch 需要的格式 (1, H, W)
        img_tensor = torch.from_numpy(img).float().unsqueeze(0)
        mask_tensor = torch.from_numpy(mask).float().unsqueeze(0)

        return img_tensor, mask_tensor



# ================= 2. 训练主函数 =================
def train_model():
    print("🚀 准备开始训练 Attention U-Net...")

    # --- 各种路径和超参数配置 ---
    train_image_dir = r"dataset/train_2d/images"
    train_mask_dir = r"dataset/train_2d/masks"

    batch_size = 2  # 每次喂给模型几张图 (显存小就填2或4，服务器上可以填8或16)
    epochs = 100  # 训练总轮数
    learning_rate = 3e-4

    # 自动检测是否可以使用 GPU 算力
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"🖥️ 当前使用的计算设备: {device}")

    # --- 准备数据 ---
    try:
        train_dataset = LUNADataset(train_image_dir, train_mask_dir, is_train=True)
        print(f"📦 成功加载数据集，共 {len(train_dataset)} 张切片。")
    except AssertionError as e:
        print(f"❌ 数据加载失败: {e}")
        return

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)

    # --- 初始化模型、损失函数、优化器 ---
    model = AttentionUNet(img_ch=1, output_ch=1).to(device)

    #  Dice + BCE 混合损失
    criterion = DiceBCELoss()
    # Adam 优化器，负责更新权重
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # --- 开始训练循环 ---
    best_loss = float('inf')  # 记录最小误差

    for epoch in range(epochs):
        model.train()  # 开启训练模式
        running_loss = 0.0

        for batch_idx, (images, masks) in enumerate(train_loader):
            # 将数据搬运到 GPU (如果有的话)
            images = images.to(device)
            masks = masks.to(device)

            # 1. 梯度清零
            optimizer.zero_grad()

            # 2. 前向传播 (让模型猜一猜 Mask 是什么样的)
            outputs = model(images)

            # 3. 计算误差 (对比猜的 Mask 和真实的 Mask)
            loss = criterion(outputs, masks)

            # 4. 反向传播 (计算该怎么修正大脑权重)
            loss.backward()

            # 5. 更新权重
            optimizer.step()

            running_loss += loss.item()

        # 打印这一轮的平均误差
        epoch_loss = running_loss / len(train_loader)
        print(f"Epoch [{epoch + 1}/{epochs}] - Loss: {epoch_loss:.4f}")

        # 保存表现最好的一次模型权重
        if epoch_loss < best_loss:
            best_loss = epoch_loss
            os.makedirs("model_seg/weights", exist_ok=True)
            torch.save(model.state_dict(), "model_seg/weights/best_unet_model.pth")
            print("   🌟 发现更小的Loss，已保存最新模型权重: best_unet_model.pth")

    print("🎉 训练全部完成！")


if __name__ == '__main__':
    train_model()