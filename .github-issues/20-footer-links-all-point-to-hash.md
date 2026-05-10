### 描述

页脚中的 "About"、"API"、"Contribute"、"FAQ"、"Contact"、"GitHub"、"Twitter"、"Discord"、"Newsletter" 等链接全部指向 `#`，点击后没有任何效果。

### 复现步骤

1. 打开应用任意页面
2. 滚动到页面底部的页脚区域
3. 点击 "Resources" 或 "Community" 栏目下的任何链接

### 期望行为

在原始网站中，这些链接指向实际的页面：
- About 页面介绍网站使命和团队
- API 页面提供开发者文档
- FAQ 回答常见问题
- 社交媒体链接跳转到对应平台的官方账号

### 实际行为

所有这些链接的 href 都是 `#`，点击后页面跳回顶部，没有对应的目标页面。

### 补充信息

- 影响 "Resources" 和 "Community" 两个栏目下的全部 9 个链接
