# 第 8 节：模型序列化与版本管理

## 学习目标

能把训练产物作为可管理、可审计、可部署的版本化模型文件。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. joblib 与 ONNX 序列化

joblib 适合 Python/sklearn 内部交付，ONNX 更适合跨平台部署。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 模型注册表

注册表需要保存版本、路径、指标和创建时间等元数据。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 模型元数据与安全边界

加载不可信 pickle/joblib 文件有安全风险。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：实现模型序列化器和模型注册表，支持保存、加载、列版本和获取最新版本。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 覆盖同名模型文件导致线上版本不可追溯。
- 只保存二进制模型，不保存输入签名和评估指标。

## 本节工程要点速记

- joblib 适合 Python/sklearn 内部交付，ONNX 更适合跨平台部署。
- 注册表需要保存版本、路径、指标和创建时间等元数据。
- 加载不可信 pickle/joblib 文件有安全风险。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

掌握模型的持久化存储、多格式序列化（joblib/ONNX）和版本管理。

---

## 📚 知识讲解

### 1. 序列化格式对比

| 格式 | 速度 | 跨语言 | 文件大小 | 适用场景 |
|------|------|--------|---------|----------|
| pickle | 快 | ❌ | 中 | 快速原型 |
| joblib | 最快 | ❌ | 小(压缩) | sklearn 模型 |
| ONNX | 中 | ✅ | 小 | 跨平台部署 |

### 2. joblib 序列化

```python
import joblib

# 保存
joblib.dump(model, "model.joblib")

# 加载
model = joblib.load("model.joblib")
```

### 3. ONNX 导出

```python
from skl2onnx import to_onnx
import numpy as np

# 导出
onnx_model = to_onnx(sklearn_model, X_sample.astype(np.float32))
with open("model.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())
```

### 4. 模型版本管理

```python
class ModelRegistry:
    """模型版本管理器。"""
    def register(self, model, version, metadata): ...
    def load(self, version): ...
    def list_versions(self): ...
    def get_latest(self): ...
```

---

## 📖 补充阅读

### ONNX 生态系统

ONNX（Open Neural Network Exchange）是一个跨框架的模型格式标准。它的价值在于：
- 用 PyTorch 训练的模型，可以用 TensorRT 部署
- 用 sklearn 训练的模型，可以用 ONNX Runtime 在 C++ 中推理
- 用 Python 训练模型，可以在移动端/嵌入式设备运行

ONNX 配套工具链：
- **onnxmltools**：将传统 ML 模型转为 ONNX
- **skl2onnx**：sklearn 模型到 ONNX 的转换器
- **ONNX Runtime**：高性能推理引擎（Day 11 会用到）
- **Netron**：ONNX 模型可视化工具

推荐阅读：
- [ONNX 规范文档](https://onnx.ai/onnx/intro/) — 了解 ONNX 的设计理念
- [Netron 可视化工具](https://netron.app/) — 在线查看模型结构
- [skl2onnx 转换教程](https://onnx.ai/sklearn-onnx/) — sklearn 转 ONNX 实战

### 模型版本管理的真实挑战

在实际项目中，模型版本管理远比今天作业复杂：
- **模型+数据联合版本**：模型和训练数据需要关联
- **AB 测试多版本共存**：线上可能同时跑 3-4 个模型版本
- **回滚机制**：新模型效果差时一键切回旧版
- **审计追踪**：谁在什么时候部署了什么版本

业界方案：
- **MLflow Model Registry**：开源方案，集成实验和注册
- **SageMaker Model Registry**：AWS 原生方案
- **Vertex AI Model Registry**：Google Cloud 方案

推荐阅读：
- [MLflow Model Registry 文档](https://mlflow.org/docs/latest/model-registry.html) — 企业级模型管理
- [DVC 模型版本控制](https://dvc.org/doc/use-cases/versioning-data-and-models) — Git 思维管理模型

### pickle 的安全风险

⚠️ `pickle.load()` 可以执行任意代码！在生产环境中加载不受信任的 pickle 文件等同于执行一个来源不明的脚本。ONNX 和 safetensors 等格式是更安全的替代。

推荐阅读：
- [Python pickle 安全警告](https://docs.python.org/3/library/pickle.html#restricting-globals) — 官方安全提示
- [safetensors](https://huggingface.co/docs/safetensors/) — HuggingFace 的安全模型格式

---

## 📖 参考资源

- [ONNX 规范](https://onnx.ai/)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
