### 描述

数据集和方法列表页的卡片中显示的论文数量和基准数量引用了不存在的模板属性。

### 复现步骤

1. 打开 Datasets 列表页
2. 观察每个数据集卡片底部的统计信息
3. 同样检查 Methods 列表页和 Tasks 列表页

### 期望行为

每个数据集卡片应显示关联的论文数量和基准测试数量；方法卡片应显示使用该方法的论文数量；任务卡片应显示论文和基准测试数量。

### 实际行为

模板中使用 `dataset.paper_count` 和 `dataset.benchmark_count`，但数据模型上的属性名为 `dataset.num_papers` 和 `dataset.num_benchmarks`。同样，`method.paper_count` 和 `task.paper_count`/`task.benchmark_count` 也不存在。这些值会显示为空或导致渲染错误。

### 补充信息

- 影响 Datasets、Methods 和 Tasks 三个列表页
