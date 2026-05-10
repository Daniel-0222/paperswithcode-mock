### 描述

导航栏的汉堡菜单按钮在移动端无法展开/收起菜单。

### 复现步骤

1. 在移动设备或窄浏览器窗口（宽度 < 768px）中打开应用
2. 点击右侧的三条横线（汉堡菜单）图标

### 期望行为

点击后应展开一个下拉菜单，显示 Papers、Methods、Datasets、Tasks、SOTA、Libraries 等导航链接。

### 实际行为

JavaScript 中的 `initMobileNav()` 函数查找 `.nav-toggle` 类名的元素，但模板中使用的是 `.navbar-toggle` 类名（id 为 `navbarToggle`）。同样，JS 查找 `.navbar-nav` 来切换 `open` 类，但模板中移动菜单的类名是 `.navbar-mobile`。因此点击汉堡按钮没有任何反应。

### 补充信息

- 仅在移动端视图（< 768px 宽度）下复现
- 原始网站在移动端有完整的响应式导航
