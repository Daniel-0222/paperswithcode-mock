### 描述

论文列表页和其他列表页的分页功能无法工作，因为模板使用的分页对象 API 与后端实际返回的数据结构不兼容。

### 复现步骤

1. 打开论文列表页 `/papers`
2. 如果数据超过一页，尝试点击分页按钮

### 期望行为

应显示分页导航（上一页/下一页、页码），点击后切换到对应页面的内容。

### 实际行为

模板中使用了 `pagination.iter_pages()`、`pagination.has_prev`、`pagination.prev_num`、`pagination.has_next`、`pagination.next_num` 等方法（这是 Flask-SQLAlchemy 分页对象的接口），但路由返回的是自定义字典（包含 `page`、`total_pages`、`has_prev`、`has_next` 等键），没有 `iter_pages()` 方法也没有 `prev_num`/`next_num` 属性。这会导致模板渲染失败。

### 补充信息

- 影响所有带分页的页面：Papers、Methods、Datasets、Libraries
