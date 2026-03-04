import os
import pandas as pd
import SimpleITK as sitk
import numpy as np
import cv2
import glob


def make_dirs(path):
    if not os.path.exists(path):
        os.makedirs(path)


def normalize_hu(image_array, min_hu=-600, max_hu=1500):
    """简单的窗宽窗位截断与归一化 (替代前面的版本，专门用于二维切片)"""
    # 肺窗设置： WL=-600, WW=1500 -> min=-1350, max=150
    MIN_BOUND = -1000.0
    MAX_BOUND = 400.0
    image_array = (image_array - MIN_BOUND) / (MAX_BOUND - MIN_BOUND)
    image_array[image_array > 1] = 1.
    image_array[image_array < 0] = 0.
    return image_array


def process_luna16(mhd_dir, csv_path, output_dir):
    print("开始处理 LUNA16 数据...")

    # 1. 创建输出文件夹 (存放 2D 训练数据)
    img_out_dir = os.path.join(output_dir, "images")
    mask_out_dir = os.path.join(output_dir, "masks")
    make_dirs(img_out_dir)
    make_dirs(mask_out_dir)

    # 2. 读取答案表格
    try:
        df_anno = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"❌ 找不到 {csv_path}！请务必先下载 annotations.csv！")
        return

    # 3. 找到 subset 里的所有 mhd 文件
    mhd_files = glob.glob(os.path.join(mhd_dir, "*.mhd"))
    print(f"在 {mhd_dir} 中找到了 {len(mhd_files)} 个 CT 扫描。")

    slice_count = 0  # 记录成功切了多少张图

    for mhd_file in mhd_files:
        # 获取文件的 UID (文件名去掉后缀)
        seriesuid = os.path.basename(mhd_file).replace(".mhd", "")

        # 去 CSV 里找这个病人有没有结节
        patient_nodules = df_anno[df_anno['seriesuid'] == seriesuid]

        if len(patient_nodules) == 0:
            continue  # 这个病人没有结节（在当前的表格里），跳过

        print(f"正在处理病人: {seriesuid}, 发现 {len(patient_nodules)} 个结节")

        # 读取 3D 图像
        itk_img = sitk.ReadImage(mhd_file)
        img_array = sitk.GetArrayFromImage(itk_img)  # 转换为 numpy 数组 (Z, Y, X)

        # 遍历该病人的每一个结节
        for index, row in patient_nodules.iterrows():
            world_coords = (row['coordX'], row['coordY'], row['coordZ'])
            diameter_mm = row['diameter_mm']

            voxel_coords = itk_img.TransformPhysicalPointToIndex(world_coords)
            v_x, v_y, v_z = voxel_coords

            # 计算在像素层面的半径
            spacing = itk_img.GetSpacing()  # (X_space, Y_space, Z_space)
            radius_pixel = int(np.round((diameter_mm / 2) / spacing[0]))

            if v_z >= img_array.shape[0] or v_z < 0:
                continue

            # 1. 切下这一层的 2D 原图
            img_slice = img_array[v_z, :, :]
            # 归一化
            img_slice_norm = normalize_hu(img_slice)

            # 2. 生成这一层的 2D Mask
            mask_slice = np.zeros_like(img_slice, dtype=np.uint8)
            # 用 OpenCV 在 mask 上画一个白色的实心圆 (代表肿瘤)
            cv2.circle(mask_slice, (v_x, v_y), radius_pixel, color=1, thickness=-1)

            save_name = f"{seriesuid}_slice{v_z}_nodule{index}"
            np.save(os.path.join(img_out_dir, save_name + "_img.npy"), img_slice_norm)
            np.save(os.path.join(mask_out_dir, save_name + "_mask.npy"), mask_slice)

            slice_count += 1

    print(f"🎉 处理完成！共成功切出 {slice_count} 对含有结节的 2D 训练图像与掩膜！")
    print(f"它们保存在了: {output_dir}")


# ================= 运行区 =================
if __name__ == '__main__':
    # 【请修改为你的实际路径】
    LUNA16_SUBSET_DIR = r"D:\modeltraining\LUNA16\subset2"
    ANNOTATIONS_CSV = r"D:\CtLungDetect\dataset\annotations.csv"

    # 最终切好的 2D 图片存放地
    OUTPUT_DIR = r"D:\CtLungDetect\dataset\train_2d"

    process_luna16(LUNA16_SUBSET_DIR, ANNOTATIONS_CSV, OUTPUT_DIR)