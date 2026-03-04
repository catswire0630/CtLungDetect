import os
import numpy as np
import torch
import joblib
import pydicom
import nibabel as nib
import cv2
import matplotlib.pyplot as plt
import SimpleITK as sitk
from radiomics import featureextractor
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import warnings

warnings.filterwarnings("ignore")

from model_seg.attention_unet import AttentionUNet

# ================= 1. 初始化所有组件 =================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 加载 U-Net
unet = AttentionUNet(img_ch=1, output_ch=1).to(device)
unet.load_state_dict(torch.load("model_seg/weights/best_unet_model.pth", map_location=device))
unet.eval()

# 加载 ResNet
resnet = models.resnet18(pretrained=True)
resnet = torch.nn.Sequential(*list(resnet.children())[:-1]).eval()
resnet_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# 加载 Pyradiomics
extractor = featureextractor.RadiomicsFeatureExtractor()
extractor.enableFeatureClassByName('shape2D')
extractor.enableFeatureClassByName('firstorder')
extractor.enableFeatureClassByName('glcm')
extractor.settings['force2D'] = True
extractor.settings['label'] = 1

# 加载机器学习决策组件
scaler = joblib.load('model_cls/scaler.pkl')
pca = joblib.load('model_cls/pca.pkl')
svm = joblib.load('model_cls/svm_model.pkl')


# ================= 2. 核心 API 逻辑 =================
def run_pipeline_api(image_path):
    """
    支持 .npy, .jpg, .png, .jpeg, .bmp 的通用诊断接口
    """
    filename = os.path.basename(image_path)
    ext = filename.split('.')[-1].lower()

    # --- [Step 1: 图像加载与预处理 (方案 A 核心)] ---
    try:
        if ext == 'npy':
            img_np = np.load(image_path).astype(np.float32)
        elif ext == 'dcm':
            # 1. 读取 DICOM
            ds = pydicom.dcmread(image_path)
            # 2. 获取原始像素并强制转为 float32 防止后续运算错误
            img_raw = ds.pixel_array.astype(np.float32)

            # 3. 应用 Rescale (临床标准步骤)
            if hasattr(ds, 'RescaleIntercept') and hasattr(ds, 'RescaleSlope'):
                img_raw = img_raw * float(ds.RescaleSlope) + float(ds.RescaleIntercept)

            # 4. 安全的窗口化 (Windowing)
            # 使用肺窗标准：Center=-600, Width=1500
            win_center, win_width = -600.0, 1500.0
            img_min = win_center - win_width / 2
            img_max = win_center + win_width / 2

            # 裁剪并归一化
            img_np = np.clip(img_raw, img_min, img_max)
            img_np = (img_np - img_min) / win_width

            # 5. 尺寸检查
            if img_np.shape != (512, 512):
                img_np = cv2.resize(img_np, (512, 512))

            # 6. 最后检查：确保没有任何 NaN 存在
            if np.isnan(img_np).any():
                img_np = np.nan_to_num(img_np)  # 强制把 NaN 变成 0
        elif ext in ['jpg', 'jpeg', 'png', 'bmp']:
            # 1. 灰度模式读取
            img_raw = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img_raw is None:
                return {"success": False, "error": "图片格式受损或无法读取"}
            # 2. 缩放到模型要求的 512x512
            img_resized = cv2.resize(img_raw, (512, 512))
            # 3. 归一化到 0.0 - 1.0 (关键：匹配训练分布)
            img_np = img_resized.astype(np.float32) / 255.0
        else:
            return {"success": False, "error": f"暂不支持 {ext} 格式"}
    except Exception as e:
        return {"success": False, "error": f"加载失败: {str(e)}"}

    # --- [Step 2: U-Net 分割] ---
    img_tensor = torch.from_numpy(img_np).unsqueeze(0).unsqueeze(0).to(device)
    with torch.no_grad():
        pred_tensor = unet(img_tensor)
    mask_np = (pred_tensor.cpu().numpy()[0, 0, :, :] > 0.5).astype(np.uint8)

    if mask_np.max() == 0:
        return {
            "success": True,
            "has_nodule": False,
            "diagnosis": "未发现明显结节",
            "probability": 0.0,
            "report_url": ""
        }

    # --- [Step 3: 特征提取] ---
    # 组学特征
    img_sitk = sitk.GetImageFromArray(img_np)
    mask_sitk = sitk.GetImageFromArray(mask_np)
    img_sitk.SetSpacing((1.0, 1.0, 1.0))
    mask_sitk.SetSpacing((1.0, 1.0, 1.0))

    rad_features = extractor.execute(img_sitk, mask_sitk)
    feature_vector = []
    for key, value in rad_features.items():
        if key.startswith("original_"):
            feature_vector.append(float(value))

    # ResNet 深度特征
    roi_img = img_np * (mask_np > 0)
    # 局部归一化以便 ResNet 处理
    roi_img_norm = ((roi_img - roi_img.min()) / (roi_img.max() - roi_img.min() + 1e-8) * 255).astype(np.uint8)
    roi_pil = Image.fromarray(roi_img_norm).convert("RGB")

    with torch.no_grad():
        deep_features = resnet(resnet_transforms(roi_pil).unsqueeze(0)).squeeze().numpy()

    feature_vector.extend(deep_features.tolist())
    X_input = np.array(feature_vector).reshape(1, -1)

    # --- [Step 4: 机器学习分类] ---
    X_scaled = scaler.transform(X_input)
    X_pca = pca.transform(X_scaled)
    prediction = svm.predict(X_pca)[0]
    probability = svm.predict_proba(X_pca)[0][1]

    # --- [Step 5: 生成报告图] ---
    if not os.path.exists('static'): os.makedirs('static')
    report_filename = f"report_{filename}.png"
    report_path = os.path.join('static', report_filename)

    plt.figure(figsize=(10, 5))
    plt.subplot(1, 2, 1)
    plt.title("Input Image")
    plt.imshow(img_np, cmap='gray');
    plt.axis('off')

    plt.subplot(1, 2, 2)
    plt.title("AI Analysis")
    plt.imshow(img_np, cmap='gray')
    plt.imshow(np.ma.masked_where(mask_np == 0, mask_np), cmap='autumn', alpha=0.6)
    plt.axis('off')

    plt.savefig(report_path, bbox_inches='tight', dpi=300)
    plt.close()

    return {
        "success": True,
        "has_nodule": True,
        "diagnosis": "恶性高风险" if prediction == 1 else "良性倾向",
        "probability": round(float(probability), 4),
        "report_url": f"http://localhost:5000/static/{report_filename}"
    }


# 保持对命令行测试的支持
if __name__ == '__main__':
    # 测试代码（如果你想直接在命令行运行测试）
    test_file = "dataset/test_2d/images/test_sample.npy"
    if os.path.exists(test_file):
        res = run_pipeline_api(test_file)
        print(res)