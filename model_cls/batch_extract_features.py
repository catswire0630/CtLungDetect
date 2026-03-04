import os
import glob
import numpy as np
import pandas as pd
import SimpleITK as sitk
from radiomics import featureextractor
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image


# ================= 初始化预训练的 ResNet 特征提取器 =================
def init_resnet():
    # 使用轻量级的 ResNet18
    resnet = models.resnet18(pretrained=True)
    resnet = torch.nn.Sequential(*list(resnet.children())[:-1])
    resnet.eval()
    return resnet


# 定义图像预处理 (缩放、转 RGB、归一化)
resnet_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])


def extract_deep_features(img_np, mask_np, resnet_model):
    # 根据 mask 提取 ROI (把非结节区域涂黑)
    roi_img = img_np * (mask_np > 0)

    # 归一化到 0-255 并转为 PIL 图像
    roi_img = ((roi_img - roi_img.min()) / (roi_img.max() - roi_img.min() + 1e-8) * 255).astype(np.uint8)
    roi_pil = Image.fromarray(roi_img).convert("RGB")

    # 转换并送入模型
    input_tensor = resnet_transforms(roi_pil).unsqueeze(0)
    with torch.no_grad():
        features = resnet_model(input_tensor)

    # 将输出张量展平为一维数组
    return features.squeeze().numpy()


def batch_extract():
    print("🚀 开始批量提取 [Pyradiomics组学特征] + [ResNet深度特征]...")

    # 修复路径：加上 ../ 退回根目录去寻找 dataset
    image_dir = r"../dataset/train_2d/images"
    mask_dir = r"../dataset/train_2d/masks"

    image_paths = sorted(glob.glob(os.path.join(image_dir, "*_img.npy")))
    mask_paths = sorted(glob.glob(os.path.join(mask_dir, "*_mask.npy")))

    if not image_paths:
        print(f"❌ 找不到图片数据！请检查路径: {image_dir}")
        return
    else:
        print(f"📦 成功找到 {len(image_paths)} 张切片，准备开始提取...")

    # 初始化提取器
    pyradiomics_extractor = featureextractor.RadiomicsFeatureExtractor()
    pyradiomics_extractor.enableFeatureClassByName('shape2D')
    pyradiomics_extractor.enableFeatureClassByName('firstorder')
    pyradiomics_extractor.enableFeatureClassByName('glcm')
    pyradiomics_extractor.settings['force2D'] = True
    pyradiomics_extractor.settings['label'] = 1

    resnet_model = init_resnet()
    features_list = []
    success_count = 0

    for i in range(len(image_paths)):
        img_path = image_paths[i]
        mask_path = mask_paths[i]

        try:
            img_np = np.load(img_path).astype(np.float32)
            mask_np = np.load(mask_path).astype(np.uint8)

            img_sitk = sitk.GetImageFromArray(img_np)
            mask_sitk = sitk.GetImageFromArray(mask_np)
            img_sitk.SetSpacing((1.0, 1.0, 1.0))
            mask_sitk.SetSpacing((1.0, 1.0, 1.0))

            # 1. 提取影像组学特征
            result = pyradiomics_extractor.execute(img_sitk, mask_sitk)
            filtered_result = {'Sample_ID': os.path.basename(img_path)}
            for key, value in result.items():
                if key.startswith("original_"):
                    filtered_result[key] = float(value)

            # 打临床标签 (>=8mm为恶性1，否则0)
            diameter = filtered_result.get('original_shape2D_MaximumDiameter', 0)
            filtered_result['Label'] = 1 if diameter >= 8.0 else 0

            # 2. 提取 ResNet 深度特征
            deep_features = extract_deep_features(img_np, mask_np, resnet_model)

            # 将 512 维深度特征加入字典
            for j, val in enumerate(deep_features):
                filtered_result[f'resnet_feature_{j}'] = float(val)

            features_list.append(filtered_result)
            success_count += 1

            if success_count % 50 == 0:
                print(f" -> 已成功提取 {success_count}/{len(image_paths)} 个样本...")

        except Exception as e:
            print(f"⚠️ 提取第 {i} 个样本 ({os.path.basename(img_path)}) 时出错: {e}")

    # 保存 CSV
    if features_list:
        df = pd.DataFrame(features_list)
        output_csv = "fusion_features.csv"
        df.to_csv(output_csv, index=False)
        print(f"\n🎉 混合特征提取成功！共提取 {success_count} 个样本。")
        print(f"文件已保存至: {output_csv}")
        print("\n📊 标签分布统计：")
        print(df['Label'].value_counts())
    else:
        print("\n❌ 提取失败，特征列表为空。请检查上面的报错信息！")


if __name__ == '__main__':
    batch_extract()