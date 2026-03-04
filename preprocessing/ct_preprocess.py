import SimpleITK as sitk
import numpy as np


def load_medical_image(file_path):
    """
    第一步：读取医学图像 (支持 .mhd, .nii.gz, 或者 DICOM 序列文件夹)
    """
    print(f"正在读取文件: {file_path}")
    image = sitk.ReadImage(file_path)
    return image


def window_transform(image, window_width=1500, window_level=-600):
    """
    第二步：窗宽窗位调整 (肺窗) + 归一化
    根据开题报告：设置肺窗(WW=1500, WL=-600)以突出肺实质结构，并将像素值映射至[0, 1]区间。
    """
    print(f"执行窗宽窗位调整... WW={window_width}, WL={window_level}")
    # 计算实际的 HU 值上下限
    min_hu = window_level - window_width / 2.0  # -1350
    max_hu = window_level + window_width / 2.0  # +150

    # 使用 SimpleITK 的 IntensityWindowing 滤波器截断并归一化
    windowed_img = sitk.IntensityWindowing(
        image,
        windowMinimum=min_hu,
        windowMaximum=max_hu,
        outputMinimum=0.0,  # 归一化下限
        outputMaximum=1.0  # 归一化上限
    )
    return windowed_img


def resample_image(image, out_spacing=(1.0, 1.0, 1.0), is_label=False):
    """
    第三步：统一重采样 (Resampling)
    """
    print(f"执行重采样... 目标间距={out_spacing}")
    original_spacing = image.GetSpacing()
    original_size = image.GetSize()

    # 根据旧间距和新间距，计算出新的图像尺寸
    out_size = [
        int(np.round(original_size[0] * (original_spacing[0] / out_spacing[0]))),
        int(np.round(original_size[1] * (original_spacing[1] / out_spacing[1]))),
        int(np.round(original_size[2] * (original_spacing[2] / out_spacing[2])))
    ]

    resample = sitk.ResampleImageFilter()
    resample.SetOutputSpacing(out_spacing)
    resample.SetSize(out_size)
    resample.SetOutputDirection(image.GetDirection())
    resample.SetOutputOrigin(image.GetOrigin())
    resample.SetTransform(sitk.Transform())
    resample.SetDefaultPixelValue(image.GetPixelIDValue())

    if is_label:
        resample.SetInterpolator(sitk.sitkNearestNeighbor)
    else:
        resample.SetInterpolator(sitk.sitkLinear)

    return resample.Execute(image)


if __name__ == "__main__":
    test_file_path = r"D:\CtLungDetect\dataset\test_patient.mhd"

    try:
        # 1. 读取
        raw_img = load_medical_image(test_file_path)
        print(f"原始尺寸: {raw_img.GetSize()}, 原始间距: {raw_img.GetSpacing()}")

        # 2. 窗宽窗位调整 & 归一化
        windowed_img = window_transform(raw_img)

        # 3. 重采样
        resampled_img = resample_image(windowed_img)
        print(f"处理后尺寸: {resampled_img.GetSize()}, 处理后间距: {resampled_img.GetSpacing()}")

        print("✅ 预处理模块测试成功！")

    except Exception as e:
        print(f"❌ 运行出错，请检查是否放置了测试文件。错误信息: {e}")