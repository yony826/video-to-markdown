# Windows FFmpeg 安装指南

## 方法1：使用预编译二进制文件（推荐）

1. 访问 https://www.gyan.dev/ffmpeg/builds/
2. 下载 "ffmpeg-git-full.7z" 或类似的完整构建版
3. 解压到某个目录，例如 `C:\ffmpeg`
4. 将 `C:\ffmpeg\bin` 添加到系统环境变量 PATH

## 方法2：使用包管理器

### 使用Chocolatey:
```bash
choco install ffmpeg
```

### 使用Scoop:
```bash
scoop install ffmpeg
```

## 验证安装

安装完成后，在命令行中运行：

```bash
ffmpeg -version
```

如果显示版本信息，说明安装成功。

## 在项目中使用

安装FFmpeg后，重新运行项目：

```bash
python main.py --url "your_bilibili_url" --output output.md
```

## 常见问题

如果在Windows上仍然遇到FFmpeg相关错误，请确保：
1. FFmpeg已正确安装
2. FFmpeg路径已添加到系统PATH环境变量
3. 重启命令行或IDE以使环境变量生效