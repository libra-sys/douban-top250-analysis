#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆瓣电影Top250数据分析系统 - 完整演示
"""

import os
import sys
import json
import time
import webbrowser
from datetime import datetime

def show_banner():
    """显示系统横幅"""
    print("=" * 60)
    print("🎬 豆瓣电影Top250数据分析系统")
    print("=" * 60)
    print()

def show_system_status():
    """显示系统状态"""
    print("📊 系统状态检查:")
    
    # 检查数据文件
    if os.path.exists("douban_top250_clean.csv"):
        print("✅ 电影数据文件存在")
    else:
        print("❌ 电影数据文件缺失")
        return False
        
    # 检查Web文件
    web_files = ["web/dashboard.html", "web/dashboard.js", "web/douban_data.json"]
    for file_path in web_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} 存在")
        else:
            print(f"❌ {file_path} 缺失")
            return False
            
    # 检查JSON数据
    try:
        with open("web/douban_data.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ API数据加载成功: {data['total_movies']}部电影")
        print(f"📈 平均评分: {data['avg_rating']}分")
        print(f"🌍 主要地区: {data['main_region']}")
    except:
        print("❌ API数据加载失败")
        return False
        
    return True

def show_usage_guide():
    """显示使用指南"""
    print("\n🚀 使用指南:")
    print("1. 启动Web服务器:")
    print("   python -m http.server 8000")
    print()
    print("2. 访问系统:")
    print("   📊 数据大屏: http://localhost:8000/web/dashboard.html")
    print("   🏠 系统首页: http://localhost:8000/web/index.html")
    print()
    print("3. 运行测试:")
    print("   python integration_test.py")
    print()
    print("4. 数据更新:")
    print("   - 更新CSV数据文件")
    print("   - 运行: python generate_api_data.py")
    print("   - 重启Web服务器")

def start_demo_server():
    """启动演示服务器"""
    print("\n🌐 启动演示服务器...")
    print("服务器地址: http://localhost:8000")
    print("数据大屏: http://localhost:8000/web/dashboard.html")
    print("按 Ctrl+C 停止服务器")
    print()
    
    # 询问是否打开浏览器
    choice = input("是否自动打开浏览器? (y/n): ").lower().strip()
    if choice in ['y', 'yes', '是']:
        print("正在打开浏览器...")
        time.sleep(1)
        try:
            webbrowser.open("http://localhost:8000/web/dashboard.html")
        except:
            print("无法自动打开浏览器，请手动访问")

def show_data_insights():
    """显示数据洞察"""
    print("\n📊 数据洞察:")
    
    try:
        with open("web/douban_data.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        print(f"🎬 总计: {data['total_movies']}部电影")
        print(f"⭐ 平均评分: {data['avg_rating']}分")
        print(f"🌍 主要地区: {data['main_region']}")
        print(f"📅 最后更新: {data['last_update']}")
        print()
        
        print("🎭 评分分布:")
        for i, label in enumerate(data['rating_distribution']['labels']):
            count = data['rating_distribution']['values'][i]
            print(f"   {label}分: {count}部")
            
        print()
        print("🎨 主要类型:")
        for i, genre in enumerate(data['genre_distribution']['labels'][:5]):
            count = data['genre_distribution']['values'][i]
            print(f"   {genre}: {count}部")
            
    except Exception as e:
        print(f"❌ 数据加载失败: {e}")

def main():
    """主演示函数"""
    show_banner()
    
    # 检查系统状态
    if not show_system_status():
        print("\n❌ 系统检查失败，请确保所有文件存在")
        return
        
    print("\n✅ 系统检查通过！")
    
    # 显示数据洞察
    show_data_insights()
    
    # 显示使用指南
    show_usage_guide()
    
    # 询问是否启动服务器
    print("\n" + "=" * 60)
    choice = input("是否启动Web服务器进行演示? (y/n): ").lower().strip()
    
    if choice in ['y', 'yes', '是']:
        start_demo_server()
        
        # 启动服务器
        try:
            import subprocess
            print("\n🚀 正在启动服务器...")
            subprocess.run([sys.executable, "-m", "http.server", "8000"])
        except KeyboardInterrupt:
            print("\n\n👋 演示结束，谢谢使用！")
        except Exception as e:
            print(f"\n❌ 服务器启动失败: {e}")
    else:
        print("\n💡 您可以随时运行以下命令启动系统:")
        print("   python -m http.server 8000")

if __name__ == "__main__":
    main()