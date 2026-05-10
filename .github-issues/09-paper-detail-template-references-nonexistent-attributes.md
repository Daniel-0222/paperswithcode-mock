### 描述

论文详情页的模板引用了数据模型上不存在的属性，导致页面渲染时出错。

### 复现步骤

1. 打开任意论文的详情页
2. 观察页面渲染结果

### 期望行为

论文详情页应正确显示论文的日期、作者列表、代码实现数量、以及星标状态等信息。

### 实际行为

模板中使用了 `paper.date`、`paper.authors_list`、`paper.code_count`、`paper.implementations`、`paper.is_starred`、`paper.arxiv_url` 等属性，但数据模型中对应的属性名为 `paper.published_date`、`paper.authors`（字符串）、`paper.code_implementations`，且 `is_starred` 和 `arxiv_url` 完全不存在。这会导致 `UndefinedError` 或显示为空。

### 补充信息

- 影响所有论文的详情页
- 即使修复了路由问题，页面也无法正确渲染
