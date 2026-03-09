# **🏥 CtLungDetect**

## **CT肿瘤医学影像AI智能诊断系统**

系统以医学影像分析为核心，利用人工智能技术完成肺结节的自动识别、分割与良恶性鉴别。系统具备完整的**模型构建、后端架设和前端访问**功能。

医生只需通过web上传CT影像文件，后台就会使用训练好的深度学习模型进行肿瘤区域的分割，然后将勾画好肿瘤区域的图像返回，提取肿瘤区域的特征（如纹理、形状、灰度等），并且结合SVM分类器进行良恶性预测，提供可视化图表辅助医生诊断。

## **✨ 主要特性**

* **AI精准分割**：使用Attention U-Net深度学习模型自动识别并精准勾画微小肺结节区域  
* **良恶性分类**：基于SVM（支持向量机）的影像组学分析，融合高维特征提供恶性概率预测  
* **批量处理引擎**：支持DICOM/NPY序列的批量上传与并发检测，实时展示处理进度  
* **诊断历史记录**：基于MySQL持久化存储并展示患者历次诊断结果，方便跟踪病情变化  
* **响应式设计**：适配不同尺寸的屏幕，支持赛博/医疗双重主题 (Dark/Light Mode) 切换，提供良好的用户体验

## **📸 系统截图**
* **登录界面**
![img.png](img.png)
* **首页检测**
![img_1.png](img_1.png)
![img_2.png](img_2.png)

* **历史记录**
![img_3.png](img_3.png)

* **实现原理**
![img_4.png](img_4.png)

## **🔍 项目结构**

CtLungDetect  
├── app.py                  \# \[后端\] Flask 服务端入口，API 调度中心  
├── pipeline.py             \# \[核心\] 深度学习推理流水线 (Preprocess \-\> Seg \-\> Cls)  
├── train\_seg.py            \# \[训练\] Attention U-Net 分割网络训练脚本  
├── test\_visualize.py       \# \[测试\] 算法可视化与验证脚本  
├── frontend/               \# \[前端\] Vue 3 \+ Vite 工程目录  
│   ├── src/                \# 核心源码 (Views, Components, API)  
│   ├── public/             \# 静态资源  
│   └── vite.config.js      \# 构建配置  
├── model\_seg/              \# \[分割模块\] 深度学习分割  
│   ├── attention\_unet.py   \# 网络结构定义  
│   └── weights/            \# 训练好的模型权重 (.pth/.h5)  
├── model\_cls/              \# \[分类模块\] 影像组学分类  
│   ├── svm\_classifier.py   \# SVM 分类器逻辑  
│   ├── batch\_extract.py    \# 特征提取脚本  
│   └── svm\_model.pkl       \# 训练好的 SVM 模型  
├── preprocessing/          \# \[预处理\] 数据清洗模块  
│   ├── ct\_preprocess.py    \# 窗宽窗位调整 (-1000HU \~ 400HU)  
│   └── prepare\_luna16.py   \# LUNA16 数据集处理  
├── dataset/                \# \[数据\] 训练与测试数据仓库  
├── uploads/                \# \[存储\] 用户上传的临时影像  
└── requirements.txt        \# \[依赖\] Python 依赖列表

## **🚀 快速开始**

### **1\. 环境准备**

确保本地已安装 Python 3.8+、Node.js 16+ 以及 MySQL 8.0 数据库。

### 安装 PyTorch 1.10.0
- CUDA 11.1
```bash
pip install torch==1.10.0+cu111 torchvision==0.11.0+cu111 torchaudio==0.10.0 -f https://download.pytorch.org/whl/torch_stable.html
```

- CUDA 10.2
```bash
pip install torch==1.10.0+cu102 torchvision==0.11.0+cu102 torchaudio==0.10.0 -f https://download.pytorch.org/whl/torch_stable.html
```
- CPU only
```bash
pip install torch==1.10.0+cpu torchvision==0.11.0+cpu torchaudio==0.10.0 -f https://download.pytorch.org/whl/torch_stable.html
```
### 安装Node环境

- Windows:  
 
  [官网下载安装](https://nodejs.org/)

- Linux: 

  ```bash
  # 使用nvm管理Node版本
  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
  nvm install 16
  nvm use 16
  ````

### **2\. 数据库配置 (Database Setup)**

请先登录本地 MySQL，创建一个名为 lung\_db 的数据库，并执行以下 SQL 语句创建必要的表结构：

\-- 创建数据库  
CREATE DATABASE IF NOT EXISTS lung\_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4\_unicode\_ci;  
USE lung\_db;

\-- 创建用户表  
CREATE TABLE IF NOT EXISTS users (  
    id INT AUTO\_INCREMENT PRIMARY KEY,  
    username VARCHAR(50) NOT NULL UNIQUE,  
    password VARCHAR(255) NOT NULL,  
    created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP  
);

\-- 创建历史记录表  
CREATE TABLE IF NOT EXISTS history (  
    id INT AUTO\_INCREMENT PRIMARY KEY,  
    user\_id INT NOT NULL,  
    filename VARCHAR(255) NOT NULL,  
    diagnosis VARCHAR(50) NOT NULL,  
    probability FLOAT NOT NULL,  
    report\_url VARCHAR(255),  
    created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP,  
    FOREIGN KEY (user\_id) REFERENCES users(id) ON DELETE CASCADE  
);

*(注意：请打开 app.py，找到数据库连接配置部分，将账号和密码修改为你本机的 MySQL 配置)*

### **3\. 后端部署**

\# 1\. 进入项目根目录  
cd CtLungDetect

\# 2\. 安装 Python 依赖  
pip install \-r requirements.txt

\# 3\. 启动服务  
python app.py

服务默认运行在 http://127.0.0.1:5000

### 项目功能如有报错请检查本地路径

### **4\. 前端部署**

\# 1\. 进入前端目录  
cd frontend

\# 2\. 安装 NPM 依赖  
npm install

\# 3\. 启动开发服务器  
npm run dev

页面默认运行在 http://localhost:5173

## **🔧 模型说明**

本项目使用 **Attention U-Net** 架构进行肿瘤分割。在标准 U-Net 的跳跃连接（Skip Connections）中加入 Attention Gates，抑制背景噪声（如血管、气管），使模型聚焦于结节区域。

随后通过 **PyRadiomics** 提取特征，经 **PCA降维** 后送入 **SVM分类器** 预测良恶性。

### **训练参数**

* **损失函数**: Dice Loss \+ BCE Loss  
* **优化器**: AdamW  
* **学习率**: 0.001 (配合 Cosine Annealing 策略)  
* **分类器**: SVM (RBF kernel)


* 项目包含完整模型训练和测试代码，模型位置CtLungDetect\model_seg\weights\best_unet_model.pth

## **📦 资源下载**

* [测试数据](https://luna16.grand-challenge.org/Download/)
* [模型资源](https://pan.baidu.com/s/1BIUQRTr_T1T-_E5MZzQccA?pwd=avmc)（提取码：avmc）

## **🏃‍♂️ 模型训练全流程 (Training Workflow)**

如果您希望从零开始复现模型的训练过程，请严格按照以下顺序执行代码脚本：

### **第一阶段：数据准备与预处理**

1. **解析公开数据集**：运行 preprocessing/prepare\_luna16.py。该脚本负责读取 LUNA16 的原始 3D 序列（请网络下载LUNA16数据集，且手动修改该代码最下方的LUNA16数据集地址)及标注文件 (annotations.csv)，提取 ROI 并转化为 2D 切片。  
2. **影像增强与清洗**：运行 preprocessing/ct\_preprocess.py。对生成的切片进行医学标准的窗宽窗位截断（如 \-1000HU \~ 400HU）、归一化及去噪处理，生成最终的 dataset/ 训练集。

### **第二阶段：病灶分割网络训练**

3. **训练 Attention U-Net**：运行根目录下的 train\_seg.py。  
   * 脚本会自动加载预处理好的训练集与验证集。  
   * 训练完成后，表现最优的权重文件会自动保存在 model\_seg/weights/ 目录下（如 attention\_unet.pth）。

### **第三阶段：影像组学特征提取**

4. **批量提取特征**：运行 model\_cls/batch\_extract.py。  
   * 该脚本将调用刚刚训练好的分割模型权重，对所有数据集切片生成结节的二值掩膜 (Mask)。  
   * 结合原图与 Mask，利用 PyRadiomics 提取形状、纹理 (GLCM/GLRLM) 等上百维高阶组学特征。  
   * 提取结果汇总保存为 model\_cls/fusion\_features.csv。

### **第四阶段：良恶性分类器训练**

5. **训练 SVM 分类器**：运行 model\_cls/svm\_classifier.py。  
   * 脚本读取 fusion\_features.csv 中的数据。  
   * 进行数据标准化 (Scaler) 和 PCA 主成分分析降维，去除冗余特征。  
   * 训练 SVM 分类模型，最终导出 svm\_model.pkl、pca.pkl 和 scaler.pkl 供后端推理阶段使用。

### **第五阶段：模型测试与部署集成**

6. **算法可视化验证**：运行 test\_visualize.py。验证单张 CT 切片的分割热力图效果和分类准确度。  
7. **端到端部署**：Web 端的 pipeline.py 脚本会将上述训练好的所有 .pth 和 .pkl 权重文件无缝串联，形成“影像上传 \-\> 预处理 \-\> 分割 \-\> 提取特征 \-\> 诊断输出”的完整业务闭环。


## **👤 作者信息**

* **作者**: catswire3 
* **邮箱**: 1392725391@qq.com  
* **GitHub**: [catswire0630](https://www.google.com/search?q=https://github.com/catswire0630)

## **📄 版权说明**

本资源仅供学术研究与交流使用，遵循 MIT License。