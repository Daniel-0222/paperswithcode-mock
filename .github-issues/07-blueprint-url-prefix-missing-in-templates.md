### 描述

由于使用了 Blueprint 但模板中的 `url_for()` 调用没有加上蓝图前缀，整个应用的导航链接都无法正确生成。

### 复现步骤

1. 启动应用（假设 seed_data 问题已修复）
2. 尝试加载任何页面
3. 观察模板渲染错误

### 期望行为

所有页面的导航链接（Papers、Methods、Datasets 等）应正确渲染并可点击。

### 实际行为

模板中所有 `url_for('papers')`、`url_for('methods')` 等调用失败，因为这些路由注册在 `main_bp` 蓝图下，正确的调用应为 `url_for('main.papers')`、`url_for('main.methods')` 等。

### 补充信息

- 所有页面均受影响
- 导航栏、页脚、面包屑导航等处的链接全部无法工作
