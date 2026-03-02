# Day 08: 模型序列化与版本管理 💾

![Day08 Assignment](assets/day08_assignment.png)


## 📝 作业要求

### 场景说明

模型训练好了，但如何持久化保存？如何管理多个版本？今天你将实现一个模型存储系统，支持多格式序列化（joblib/ONNX）和版本管理（注册、加载、列表、校验），为后续的部署和回滚奠定基础。

---

### 任务 1：`src/model_store/serializer.py` — 序列化器

实现 `ModelSerializer` 类，支持 joblib 格式的模型保存和加载：

```python
class ModelSerializer:
    """模型序列化器。支持格式: "joblib", "onnx"。"""

    def save(self, model: Any, path: str | Path, fmt: str = "joblib") -> None:
        """保存模型到指定路径。"""

    def load(self, path: str | Path, fmt: str = "joblib") -> Any:
        """从指定路径加载模型。"""
```

> 💡 **提示**：
> - joblib 格式最简单：`joblib.dump(model, path)` 和 `joblib.load(path)`
> - ONNX 格式（可选，进阶）：使用 `skl2onnx.to_onnx` 导出 sklearn 模型
> - 建议先实现 joblib 格式通过测试，再考虑 ONNX

**验收**：保存后加载的模型，对同一数据的预测结果应与原模型完全一致。

---

### 任务 2：`src/model_store/registry.py` — 模型注册表

已提供 `ModelVersion` 数据类和 `ModelRegistry` 类骨架。

#### `ModelVersion` 数据类（已提供，无需修改）

```python
@dataclass
class ModelVersion:
    version: str                              # 版本号，如 "1.0.0"
    model_path: str                           # 模型文件路径
    created_at: str = ""                      # 创建时间
    md5_checksum: str = ""                    # 文件 MD5 校验和
    metrics: dict[str, float] = field(...)    # 评估指标
    metadata: dict[str, Any] = field(...)     # 其他元数据
```

#### `ModelRegistry` 类

```python
class ModelRegistry:
    def __init__(self, registry_dir: str | Path) -> None:
        """初始化注册表，创建目录结构。"""

    def register(self, model: Any, version: str, metrics: dict | None = None) -> ModelVersion:
        """注册新模型版本：保存模型文件 + 记录元数据 + 计算 MD5。"""

    def load(self, version: str) -> Any:
        """加载指定版本的模型。"""

    def list_versions(self) -> list[ModelVersion]:
        """列出所有已注册的版本。"""

    def get_latest(self) -> ModelVersion:
        """获取最新注册的版本。"""
```

> 💡 **实现思路**：
> 1. `register`：在 `registry_dir` 下为每个版本创建子目录，保存模型文件和 JSON 元数据
>    ```python
>    version_dir = Path(self.registry_dir) / version
>    version_dir.mkdir(parents=True, exist_ok=True)
>    model_path = version_dir / "model.joblib"
>    joblib.dump(model, model_path)
>    # 计算 MD5
>    md5 = hashlib.md5(model_path.read_bytes()).hexdigest()
>    ```
> 2. `load`：根据版本号找到目录，加载模型
> 3. `list_versions`：遍历 `registry_dir` 下的子目录，读取元数据
> 4. `get_latest`：按创建时间排序，返回最新的

**验收**：
- `registry.register(model, "1.0.0", metrics={"accuracy": 0.95})` 返回 `ModelVersion` 对象，`version == "1.0.0"`
- `registry.load("1.0.0")` 返回可用的模型对象
- 注册两个版本后 `list_versions()` 返回长度为 2
- `get_latest()` 返回最后注册的版本

---

### 任务 3：`src/model_store/signature.py` — 模型签名（可选）

自动记录模型的输入/输出 schema（特征名、数据类型、形状），便于部署时验证请求格式。

---

## ✅ 最终验收

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 实现 ONNX 格式的序列化和反序列化
2. 在 `load` 方法中验证 MD5 校验和，防止文件被篡改
3. 实现版本比较功能：对比两个版本的指标差异
