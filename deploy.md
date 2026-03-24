# 🚀 脑力训练中心 - 部署指南

## 本地运行

### 方法一：直接运行（推荐）
```bash
# 进入项目目录
cd brain_training

# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run app.py
```

### 方法二：使用Python虚拟环境
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run app.py
```

## GitHub + Streamlit Cloud 部署

### 步骤1：准备GitHub仓库

1. **在GitHub创建新仓库**
   - 仓库名：`brain-training-center`
   - 描述：基于科学验证的脑力训练网站
   - 选择公开或私有
   - 不添加README、.gitignore或许可证（我们已有）

2. **初始化本地Git仓库**
```bash
# 进入项目目录
cd brain_training

# 初始化Git
git init

# 添加所有文件
git add .

# 提交更改
git commit -m "初始提交：脑力训练中心MVP版本"

# 添加远程仓库
git remote add origin https://github.com/你的用户名/brain-training-center.git

# 推送代码
git branch -M main
git push -u origin main
```

### 步骤2：Streamlit Cloud部署

1. **访问Streamlit Cloud**
   - 打开 [https://share.streamlit.io/](https://share.streamlit.io/)
   - 使用GitHub账号登录

2. **创建新应用**
   - 点击 "New app"
   - 选择你的GitHub仓库：`brain-training-center`
   - 选择分支：`main`
   - 主文件路径：`app.py`
   - 点击 "Deploy!"

3. **等待部署完成**
   - Streamlit会自动安装依赖并部署应用
   - 部署完成后会提供公开访问链接

### 步骤3：验证部署

1. **访问你的应用**
   - 打开Streamlit提供的公开链接
   - 测试所有功能是否正常工作

2. **常见问题排查**
   - 如果出现依赖错误，检查`requirements.txt`格式
   - 如果出现导入错误，检查文件路径和模块结构
   - 查看Streamlit Cloud的日志输出进行调试

## 文件结构要求

确保以下文件存在于GitHub仓库根目录：

```
brain-training-center/
├── app.py                 # ✅ 必须存在
├── requirements.txt       # ✅ 必须存在
├── README.md              # ✅ 推荐存在
├── modules/               # ✅ 必须存在
│   ├── __init__.py
│   ├── schulte_table.py
│   └── ...
├── utils/                 # ✅ 必须存在
│   ├── __init__.py
│   ├── data_manager.py
│   └── ...
└── .streamlit/            # ✅ 推荐存在
    └── config.toml
```

## 部署后配置

### 数据持久化
- Streamlit Cloud应用重启后会丢失本地数据
- 建议定期导出训练数据备份
- 可以使用Streamlit Secrets存储配置信息

### 性能优化
- 首次加载可能较慢（依赖安装）
- 后续访问会缓存，速度更快
- 考虑使用CDN加速静态资源

## 更新部署

当代码有更新时：

```bash
# 本地修改代码后
git add .
git commit -m "更新描述"
git push origin main

# Streamlit Cloud会自动检测并重新部署
```

## 故障排除

### 常见问题

1. **模块导入错误**
   ```python
   # 确保所有模块都有 __init__.py 文件
   # 检查导入路径是否正确
   ```

2. **依赖版本冲突**
   ```bash
   # 清理并重新安装依赖
   pip uninstall -r requirements.txt -y
   pip install -r requirements.txt
   ```

3. **Streamlit版本问题**
   ```bash
   # 确保使用兼容的Streamlit版本
   pip install "streamlit>=1.23.0,<1.28.0"
   ```

### 获取帮助
- 查看Streamlit文档：https://docs.streamlit.io/
- 查看应用日志：Streamlit Cloud → 你的应用 → Logs
- 在GitHub Issues中报告问题

## 安全建议

1. **数据保护**
   - 训练数据存储在本地SQLite数据库
   - 定期导出备份重要数据
   - 不要提交包含个人数据的文件

2. **访问控制**
   - 如果应用包含敏感功能，考虑添加身份验证
   - 使用Streamlit Secrets存储API密钥等敏感信息

3. **代码安全**
   - 定期更新依赖包修复安全漏洞
   - 使用.gitignore忽略敏感文件

---

**🎉 恭喜！你的脑力训练中心已经可以部署使用了！**

部署完成后，你可以通过Streamlit Cloud提供的链接在任何设备上访问你的脑力训练应用。