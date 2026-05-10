### 描述

`routes.py` 中使用了相对导入（`from .models import ...`），但 `app.py` 中使用绝对导入（`from models import db`、`from routes import main_bp`），两者不兼容导致导入失败。

### 复现步骤

1. 在 `site_sim/` 目录下运行 `python app.py`
2. 观察导入错误

### 期望行为

应用应正常导入所有模块并启动。

### 实际行为

由于 `routes.py` 使用 `from .models import ...`（包级别相对导入），直接运行 `python app.py` 会报错 `ImportError: attempted relative import with no known parent package`。反之如果作为包运行，`app.py` 中的 `from models import db` 又会找不到模块。

### 补充信息

- 每次都能复现
- 需要统一使用一种导入风格（全部相对或全部绝对）
