# Windows EXE 打包说明

## 车辆人口驾证分析系统 - Windows 部署指南

---

## 方法一：直接运行（推荐开发阶段使用）

### 前置要求

1. **安装 Python 3.10 或更高版本**
   - 下载地址：https://www.python.org/downloads/
   - 安装时勾选 "Add Python to PATH"

2. **安装依赖**
   ```bash
   cd code/backend
   pip install -r requirements.txt
   ```

3. **构建前端（可选）**
   ```bash
   cd code/frontend
   npm install
   npm run build
   ```

### 运行方式

**方式 A：使用批处理脚本（推荐）**

双击运行 `run.bat`，或在命令行执行：
```bash
run.bat
```

**方式 B：直接命令**
```bash
python main.py
```

访问地址：
- 前端界面：http://127.0.0.1:8000
- API 文档：http://127.0.0.1:8000/docs

---

## 方法二：打包为独立 EXE（推荐生产环境使用）

### 前置要求

1. **安装 Python 3.10 或更高版本**
   - 下载地址：https://www.python.org/downloads/
   - 安装时勾选 "Add Python to PATH"

2. **安装 PyInstaller**
   ```bash
   pip install pyinstaller
   ```

3. **构建前端（可选但推荐）**
   ```bash
   cd code/frontend
   npm install
   npm run build
   ```

### 打包步骤

**方式 A：使用打包脚本（推荐）**

双击运行 `package.bat`，或在命令行执行：
```bash
package.bat
```

**方式 B：手动打包**
```bash
python build_exe.py
```

### 打包完成后

打包完成后，可执行文件位于：
```
code/backend/dist/车辆人口驾证分析系统/车辆人口驾证分析系统.exe
```

将整个 `车辆人口驾证分析系统` 文件夹复制到目标 Windows 机器即可运行。

### 运行 EXE

双击 `车辆人口驾证分析系统.exe` 或在命令行执行：
```bash
车辆人口驾证分析系统.exe
```

应用将在 http://127.0.0.1:8000 启动服务。

---

## 常见问题

### Q1: 打包后运行没有界面？

A: 这是一个后台服务应用，启动后需要打开浏览器访问 http://127.0.0.1:8000

### Q2: 打包体积过大？

A: 正常现象。PyInstaller 会打包 Python 运行时和所有依赖库。
   - 可使用 `upx` 进一步压缩
   - 或使用虚拟环境仅包含必要依赖

### Q3: 杀毒软件报毒？

A: PyInstaller 打包的文件可能被误报。可：
   - 添加到杀毒软件白名单
   - 使用代码签名证书签名
   - 使用方法一直接运行

### Q4: 前端页面无法显示？

A: 确保前端已构建：
   ```bash
   cd code/frontend
   npm run build
   ```
   然后重新打包。

### Q5: 数据库文件在哪里？

A: 数据库文件位于 `data/analysis.db`，首次运行时会自动创建。

---

## 目录结构

```
code/backend/
├── main.py              # 主应用入口
├── build_exe.py         # 打包脚本
├── run.bat              # 一键运行脚本
├── package.bat          # 一键打包脚本
├── requirements.txt     # Python 依赖
├── dist/                # 打包输出目录
└── data/                # 数据库目录
```

---

## 技术支持

如遇问题，请检查：
1. Python 版本 >= 3.10
2. 所有依赖已正确安装
3. 端口 8000 未被其他程序占用
