#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Pet Planet 打包脚本
使用PyInstaller将项目打包成Windows可执行文件
"""

import os
import shutil
import subprocess
import sys

def clean_build():
    """清理之前的构建文件"""
    print("正在清理旧文件...")
    dirs_to_remove = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            try:
                shutil.rmtree(dir_name)
                print(f"已删除: {dir_name}")
            except PermissionError:
                print(f"⚠️  跳过 {dir_name} (文件被占用，请关闭 Pet-Planet.exe 后重试)")
            except Exception as e:
                print(f"⚠️  无法删除 {dir_name}: {e}")
    
    # 删除.spec文件
    if os.path.exists('Pet-Planet.spec'):
        try:
            os.remove('Pet-Planet.spec')
            print("已删除: Pet-Planet.spec")
        except Exception as e:
            print(f"⚠️  无法删除 Pet-Planet.spec: {e}")

def build_exe():
    """构建可执行文件"""
    print("\n开始打包...")
    
    # PyInstaller命令
    cmd = [
        'pyinstaller',
        '--name=Pet-Planet',  # 程序名称
        '--onefile',  # 打包成单个文件
        '--windowed',  # 不显示控制台窗口
        '--add-data=assets;assets',  # 添加资源文件夹
        '--add-data=config;config',  # 添加配置文件夹
        '--hidden-import=PyQt5',
        '--hidden-import=PIL',
        '--noconsole',  # 不显示控制台
        'main.py'
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✅ 打包成功！")
        print(f"可执行文件位置: {os.path.abspath('dist/Pet-Planet.exe')}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败: {e}")
        return False
    except FileNotFoundError:
        print("\n❌ 错误: 未找到PyInstaller")
        print("请先安装: pip install pyinstaller")
        return False

def create_readme():
    """创建发布说明文件"""
    print("\n创建发布说明...")
    
    readme_content = """# Pet Planet - 蜡笔小新桌面宠物

## 使用说明

1. 双击 `Pet-Planet.exe` 运行程序
2. 小新会出现在桌面上
3. 可以拖拽移动小新
4. 双击小新可以切换动作
5. 右键点击显示菜单，可以退出程序

## 功能特性

- ✅ 透明桌面宠物
- ✅ 多种动画状态（待机、行走、睡觉）
- ✅ 随机行为系统
- ✅ 气泡对话（经典台词 + 实时信息）
- ✅ 日期、时间、星期提醒
- ✅ 天气信息（需配置API Key）
- ✅ 系统托盘支持

## 自定义图片

如需使用自定义图片，请将图片放入 `assets/images/` 文件夹。

## 天气功能配置

如需启用天气功能：
1. 访问 https://openweathermap.org/api 注册免费账号
2. 获取API Key
3. 编辑 [src/bubble.py](cci:7://file:///d:/Pet-Planet/src/bubble.py:0:0-0:0) 文件，替换API Key

## 注意事项

- Windows 10/11 系统
- 首次运行可能需要管理员权限
- 防火墙可能会询问是否允许运行

## 联系作者

如有问题或建议，欢迎反馈！
"""
    
    os.makedirs('dist', exist_ok=True)
    with open('dist/使用说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ 已创建: dist/使用说明.txt")

def copy_assets():
    """复制资源文件到dist目录"""
    print("\n复制资源文件...")
    
    # 复制assets文件夹
    if os.path.exists('assets'):
        if os.path.exists('dist/assets'):
            shutil.rmtree('dist/assets')
        shutil.copytree('assets', 'dist/assets')
        print("✅ 已复制: assets")
    
    # 复制config文件夹
    if os.path.exists('config'):
        if os.path.exists('dist/config'):
            shutil.rmtree('dist/config')
        shutil.copytree('config', 'dist/config')
        print("✅ 已复制: config")

def main():
    print("="*50)
    print("Pet Planet 打包工具")
    print("="*50)
    
    # 1. 清理旧文件
    clean_build()
    
    # 2. 构建可执行文件
    if not build_exe():
        sys.exit(1)
    
    # 3. 复制资源文件
    copy_assets()
    
    # 4. 创建说明文件
    create_readme()
    
    print("\n" + "="*50)
    print("✅ 所有任务完成！")
    print("="*50)
    print(f"\n发布文件位于: {os.path.abspath('dist')}")
    print("\n可以将 dist 文件夹内的所有文件打包分发给用户。")

if __name__ == '__main__':
    main()