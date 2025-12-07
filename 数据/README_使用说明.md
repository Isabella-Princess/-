# 数据可视化交互系统 - 使用说明

## 方式一：本地运行（推荐用于演示）

### 方法1：双击启动（最简单）
1. 双击 `启动应用.bat` 文件
2. 等待浏览器自动打开
3. 如果没有自动打开，手动访问：http://localhost:8501

### 方法2：命令行启动
```powershell
cd "D:\plot\数据可视化实践课\小组展示\数据"
D:/Anaconda/envs/MyPytorch_env/python.exe -m streamlit run "交互页面代码.py"
```

## 方式二：部署到云端（推荐用于分享）

### 使用 Streamlit Cloud（免费，最简单）

#### 步骤1：准备代码
1. 确保所有文件都在同一个文件夹中：
   - `交互页面代码.py`
   - 所有 CSV 数据文件
   - `requirements.txt`（需要创建）

#### 步骤2：创建 requirements.txt
在文件夹中创建 `requirements.txt` 文件，内容如下：
```
streamlit>=1.28.0
pandas>=1.5.0
numpy>=1.23.0
matplotlib>=3.6.0
seaborn>=0.12.0
plotly>=5.14.0
scipy>=1.9.0
scikit-learn>=1.1.0
chardet>=5.0.0
statsmodels>=0.13.0
```

#### 步骤3：上传到 GitHub
1. 在 GitHub 上创建一个新仓库
2. 将所有文件上传到仓库
3. 确保仓库是公开的（Public）

#### 步骤4：部署到 Streamlit Cloud
1. 访问 https://share.streamlit.io/
2. 点击 "Sign in" 使用 GitHub 账号登录
3. 点击 "New app"
4. 选择你的仓库和主文件（`交互页面代码.py`）
5. 点击 "Deploy"
6. 等待部署完成，会生成一个类似 `https://xxx.streamlit.app` 的链接
7. 将这个链接分享给其他人即可

### 使用其他云平台

#### Heroku（需要信用卡验证）
- 需要创建 `Procfile` 和 `setup.sh`
- 相对复杂

#### PythonAnywhere（免费版有限制）
- 可以部署但功能有限

## 方式三：局域网分享（同一WiFi下）

如果其他人和你连接在同一个WiFi网络：

1. 运行应用后，Streamlit 会显示：
   ```
   Network URL: http://192.168.x.x:8501
   ```
2. 将这个 Network URL 分享给同一网络下的其他人
3. 他们可以直接在浏览器中访问

**注意**：需要关闭防火墙或允许8501端口

## 方式四：打包成独立程序（复杂，不推荐）

Streamlit 应用打包成 exe 比较复杂，需要：
- PyInstaller
- 大量配置
- 文件体积很大（几百MB）

不推荐这种方式。

## 推荐方案

**最佳方案**：使用 Streamlit Cloud
- ✅ 完全免费
- ✅ 自动生成链接，方便分享
- ✅ 无需配置服务器
- ✅ 24/7 在线访问
- ✅ 支持多人同时访问

**次选方案**：使用启动脚本 + 局域网分享
- ✅ 简单快速
- ✅ 适合本地演示
- ❌ 需要同一网络
- ❌ 需要你的电脑一直运行

## 故障排除

### 如果启动脚本无法运行
1. 检查 Python 路径是否正确
2. 右键点击 `启动应用.bat` → 编辑
3. 修改第10行的 Python 路径为你的实际路径

### 如果端口被占用
修改启动命令，使用其他端口：
```powershell
D:/Anaconda/envs/MyPytorch_env/python.exe -m streamlit run "交互页面代码.py" --server.port 8502
```

### 如果浏览器没有自动打开
手动访问：http://localhost:8501

