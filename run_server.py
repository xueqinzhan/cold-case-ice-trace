# -*- coding: utf-8 -*-
"""单端口启动入口：从 PORT 环境变量读取端口，绑定 0.0.0.0。"""
import os
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8099"))
    uvicorn.run("app:app", host="0.0.0.0", port=port, log_level="warning")
