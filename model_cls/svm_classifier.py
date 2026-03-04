import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score, roc_auc_score

def train_and_evaluate_svm():
    print("🚀 启动特征降维与 SVM 分类引擎...")

    # 1. 读取提取的融合特征库
    csv_path = "fusion_features_clinical.csv"
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"❌ 找不到 {csv_path}，请确认路径。")
        return

    # 填补可能存在的空值
    df = df.fillna(0)

    # 2. 分离特征 (X) 和标签 (y)
    y = df['Label'].values
    X = df.drop(columns=['Sample_ID', 'Label']).values

    print(f"📦 原始数据装载完毕: 共 {X.shape[0]} 个样本，每个样本 {X.shape[1]} 维高阶特征。")

    # 3. 划分训练集和测试集 (80% 训练，20% 测试)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 4. 数据标准化 (Standardization)
    # SVM 和 PCA 对数据的量纲极其敏感，必须把所有特征缩放到均值为0，方差为1
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 5. 主成分分析 (PCA) 降维
    # 魔法指令：n_components=0.95 表示自动保留 95% 的核心信息量
    pca = PCA(n_components=0.95, random_state=42)
    X_train_pca = pca.fit_transform(X_train_scaled)
    X_test_pca = pca.transform(X_test_scaled)

    print(f"📉 PCA 降维大缩水: 特征从 {X.shape[1]} 维降到了 {X_train_pca.shape[1]} 维！(保留了95%的方差信息)")

    # 6. 召唤支持向量机 (SVM) 进行训练
    print("🧠 正在训练 SVM 分类器 (RBF核函数)...")

    svm_model = SVC(kernel='rbf', C=1.0, probability=True, class_weight='balanced', random_state=42)
    svm_model.fit(X_train_pca, y_train)

    y_pred = svm_model.predict(X_test_pca)
    y_prob = svm_model.predict_proba(X_test_pca)[:, 1] # 获取预测为恶性的概率

    acc = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)

    print("\n" + "="*40)
    print("🏆 测试集最终评估报告 🏆")
    print("="*40)
    print(f"🎯 准确率 (Accuracy) : {acc * 100:.2f}%")
    print(f"📈 AUC 面积值        : {auc:.4f}")
    print("-" * 40)
    print("📝 详细分类指标 (Precision/Recall/F1):")
    print(classification_report(y_test, y_pred, target_names=['良性 (0)', '恶性 (1)'], zero_division=0))
    print("="*40)

    # 9. 保存训练好的 Pipeline 组件到本地
    joblib.dump(scaler, 'scaler.pkl')
    joblib.dump(pca, 'pca.pkl')
    joblib.dump(svm_model, 'svm_model.pkl')
    print("💾 降维器和 SVM 模型已成功保存至 model_cls/ 目录下！")

if __name__ == '__main__':
    train_and_evaluate_svm()