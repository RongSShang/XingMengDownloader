import os
import sys
import shutil
from PIL import Image
import subprocess

def build_clean():
    # --- 1. 清理旧的构建残留 ---
    print("正在清理旧的构建文件...")
    if os.path.exists("build"):
        shutil.rmtree("build")
    if os.path.exists("dist"):
        shutil.rmtree("dist")
    if os.path.exists("RongShangDownloader.spec"):
        os.remove("RongShangDownloader.spec")

    # --- 2. 检查并转换图标 ---
    if not os.path.exists("icon.png"):
        print("错误: 未找到 icon.png")
        return

    print("正在生成 icon.ico ...")
    try:
        img = Image.open("icon.png")
        img.save("icon.ico", format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    except Exception as e:
        print(f"图标转换失败: {e}")
        return

    # --- 3. 执行打包 (新增 --add-data 参数) ---
    # 定义资源路径。'./icon.png' 是源文件，'.' 是目标文件夹（在打包后会在根目录）
    # Windows 用 ; 分隔，Linux/macOS 用 : 分隔
    resource_path = "icon.png;." 

    cmd = [
        "pyinstaller",
        "--noconsole",
        "--onefile",
        "--clean",
        "--windowed",
        f"--icon=icon.ico",       # EXE 文件图标
        f"--add-data={resource_path}", # 关键：将 icon.png 打包进程序
        "--name=RongShangDownloader",
        "main.py"
    ]
    
    print(f"开始强力打包... \n命令: {' '.join(cmd)}")
    subprocess.call(cmd)
    
    print("\n打包完成！请查看 dist 文件夹。")
    print("现在运行 EXE 应该不需要单独放置 icon.png 了。")

if __name__ == "__main__":
    build_clean()