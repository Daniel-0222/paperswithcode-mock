### 描述

应用启动时崩溃，因为缺少 `seed_data` 模块。`app.py` 中导入了 `import seed_data` 并调用 `seed_data.seed(db)`，但仓库中不存在对应的 `seed_data.py` 文件。

### 复现步骤

1. 克隆仓库并安装依赖
2. 运行 `python app.py` 启动应用
3. 观察启动日志

### 期望行为

应用应正常启动，数据库应被正确初始化并填充示例数据。

### 实际行为

应用抛出 `ModuleNotFoundError: No module named 'seed_data'` 错误并无法启动。

### 补充信息

- 每次启动都能复现
- 这是一个阻塞性问题，导致整个应用完全无法运行
