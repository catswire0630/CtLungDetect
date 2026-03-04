import os
import glob
import numpy as np
import torch
import matplotlib.pyplot as plt
import random

from model_seg.attention_unet import AttentionUNet


def visualize_prediction():
    print("🔍 正在唤醒 AI 大脑并加载测试数据...")

    image_paths = sorted(glob.glob("dataset/train_2d/images/*_img.npy"))
    mask_paths = sorted(glob.glob("dataset/train_2d/masks/*_mask.npy"))

    if not image_paths:
        print("❌ 找不到图像，请检查 dataset/train_2d/ 路径！")
        return

    test_idx = random.randint(0, len(image_paths) - 1)
    print(f"🎲 随机抽中了第 {test_idx} 张切片进行测试！")
    img_path = image_paths[test_idx]
    mask_path = mask_paths[test_idx]

    # 2. 读取 numpy 数据
    img_np = np.load(img_path).astype(np.float32)
    mask_np = np.load(mask_path).astype(np.float32)

    # 转换为 PyTorch 认识的 Tensor 格式 (1, 1, H, W)
    img_tensor = torch.from_numpy(img_np).unsqueeze(0).unsqueeze(0)

    # 3. 初始化模型并加载
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AttentionUNet(img_ch=1, output_ch=1).to(device)

    weight_path = "model_seg/weights/best_unet_model.pth"
    model.load_state_dict(torch.load(weight_path, map_location=device))

    # 设置为测试模式，关闭 Dropout 和 BatchNorm 的随机性
    model.eval()

    # 4. 让 AI 进行预测
    img_tensor = img_tensor.to(device)
    with torch.no_grad():
        pred_tensor = model(img_tensor)

    # 提取预测结果并二值化 (概率 > 0.5 就认为是肿瘤)
    pred_np = pred_tensor.cpu().numpy()[0, 0, :, :]
    pred_binary = (pred_np > 0.5).astype(np.float32)

    plt.figure(figsize=(15, 5))

    # 第一张图：原始 CT 切片
    plt.subplot(1, 3, 1)
    plt.title("1. Original CT Image")
    plt.imshow(img_np, cmap='gray')
    plt.axis('off')

    # 第二张图：医生手工标注的真实 Mask (Ground Truth)
    plt.subplot(1, 3, 2)
    plt.title("2. Ground Truth (Doctor)")
    plt.imshow(mask_np, cmap='gray')
    plt.axis('off')

    # 第三张图：你的 AI 预测的 Mask
    plt.subplot(1, 3, 3)
    plt.title("3. AI Prediction (Attention U-Net)")
    plt.imshow(pred_binary, cmap='gray')
    plt.axis('off')

    # 保存图片到当前目录
    save_path = "prediction_result.png"
    plt.savefig(save_path, bbox_inches='tight', dpi=300)
    print(f"🎉 预测完成！结果已高清保存为: {save_path}")
    print("👉 请在左侧文件浏览器中双击打开该图片查看效果！")


if __name__ == '__main__':
    visualize_prediction()