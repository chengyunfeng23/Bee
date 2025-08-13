# 简单鸢尾花分类模型
# 功能：根据花萼长度、宽度等特征，预测鸢尾花品种

import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

# 1. 加载数据（内置数据集，无需额外下载）
iris = load_iris()
X = iris.data  # 特征：花萼长度、花萼宽度、花瓣长度、花瓣宽度
y = iris.target  # 标签：0/1/2 代表三种鸢尾花品种

# 2. 数据预处理（简单划分训练集和测试集）
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42  # 80% 训练，20% 测试
)

# 3. 定义模型（决策树分类器）
model = DecisionTreeClassifier(max_depth=3)  # 限制树深度，避免过拟合

# 4. 训练模型
model.fit(X_train, y_train)

# 5. 模型评估
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"模型准确率：{accuracy:.2f}")
print("\n分类报告：")
print(classification_report(y_test, y_pred, target_names=iris.target_names))

# 6. 实际预测示例
# 假设一朵花的特征：花萼长5.1，宽3.5，花瓣长1.4，宽0.2
new_sample = np.array([[5.1, 3.5, 1.4, 0.2]])
predicted_class = model.predict(new_sample)
print(f"\n预测结果：{iris.target_names[predicted_class][0]}")
