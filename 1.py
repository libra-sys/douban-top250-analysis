"""
豆瓣电影Top250数据爬取与分析系统

该系统包含以下主要功能：
1. 爬取豆瓣电影Top250数据
2. 数据清洗与预处理
3. 数据可视化分析
4. 生成交互式和静态图表

主要输出文件：
- douban_top250_raw.csv: 原始数据
- douban_top250_clean.csv: 清洗后数据
- douban_movie_analysis.png: 主要分析图表
- douban_movie_genre_analysis.png: 类型分析图表
- douban_genre_wordcloud.png: 静态词云图
"""

import requests  # 发送HTTP请求获取网页内容
from bs4 import BeautifulSoup  # 解析HTML内容
import time  # 控制请求频率，避免被反爬
import pandas as pd  # 数据处理与分析
import matplotlib.pyplot as plt  # 基础绘图库
import numpy as np  # 数值计算
import seaborn as sns  # 统计数据可视化
from collections import Counter  # 统计元素出现次数
from wordcloud import WordCloud  # 生成词云图
import warnings
warnings.filterwarnings('ignore')  # 忽略警告信息

# 设置matplotlib的中文字体支持
# 这确保图表中的中文能够正确显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def crawl_douban_top250():
    """
    爬取豆瓣电影Top250数据
    
    通过HTTP请求获取豆瓣电影Top250页面的数据，解析出电影的基本信息，
    包括标题、评分、年份、类型和国家/地区信息。
    
    返回:
        list: 包含电影信息的列表，每个元素是一个字典
    """
    movies = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    print("正在爬取豆瓣电影Top250数据...")
    
    # 爬取完整的250部电影（10页数据）
    for start in range(0, 250, 25):
        try:
            url = f"https://movie.douban.com/top250?start={start}"
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.find_all("div", class_="item")
            print(f"第 {start//25 + 1} 页找到 {len(items)} 部电影")

            for item in items:
                try:
                    # 提取电影标题
                    title_elem = item.find("span", class_="title")
                    if not title_elem:
                        continue
                    title = title_elem.text.strip()
                    
                    # 提取评分
                    rating_elem = item.find("span", class_="rating_num")
                    if not rating_elem:
                        continue
                    rating = float(rating_elem.text.strip())
                    
                    # 提取评价人数
                    rating_spans = item.find_all("span")
                    rating_num = 0
                    for span in rating_spans:
                        text = span.text.strip()
                        if "人评价" in text:
                            rating_num = int(text.replace("人评价", "").replace("人评价", "").strip())
                            break
                    
                    # 提取电影信息（年份、国家、类型）
                    info_div = item.find("div", class_="bd")
                    if not info_div:
                        continue
                    
                    info_ps = info_div.find_all("p")
                    if len(info_ps) < 1:
                        continue
                    
                    # 使用第一个p标签（包含导演/主演信息的）
                    info_text = info_ps[0].text.strip()
                    
                    # 解析年份、国家、类型
                    year = 0
                    country = "未知"
                    genre = "未知"
                    
                    if info_text:
                        import re
                        
                        # 使用正则表达式更准确地提取年份/国家/类型
                        # 格式: "导演: xxx  主演: xxx  1994 / 美国 / 犯罪 剧情"
                        pattern = r'(\d{4})\s*/\s*([^/]+?)\s*/\s*(.+?)(?=\s*[\r\n]|$)'
                        match = re.search(pattern, info_text)
                        
                        if match:
                            year = int(match.group(1))
                            country = match.group(2).strip()
                            genre = match.group(3).strip()
                        else:
                            # 如果正则匹配失败，使用简单的字符串分割
                            if "/" in info_text:
                                lines = info_text.split("\n")
                                for line in lines:
                                    line = line.strip()
                                    if "/" in line:
                                        parts = [p.strip() for p in line.split("/")]
                                        if len(parts) >= 3:
                                            # 查找包含4位数字的部分作为年份
                                            for part in parts:
                                                if re.match(r'^\d{4}$', part):
                                                    year = int(part)
                                                    break
                                            
                                            # 设置国家和类型
                                            country = parts[1] if len(parts) > 1 else "未知"
                                            genre = parts[2] if len(parts) > 2 else "未知"
                                            break
                    
                    # 添加到列表
                    movie_data = {
                        "title": title,
                        "rating": rating,
                        "rating_num": rating_num,
                        "year": year,
                        "country": country,
                        "genre": genre
                    }
                    movies.append(movie_data)
                    print(f"  - {title} ({year}) - {rating}分")
                    
                except Exception as e:
                    print(f"解析电影信息时出错: {e}")
                    print(f"错误的项目HTML: {item.prettify()[:200]}...")
                    continue

            print(f"第 {start//25 + 1} 页完成，当前总计 {len(movies)} 部电影")
            time.sleep(2)  # 增加延迟避免被封
            
        except Exception as e:
            print(f"请求页面时出错: {e}")
            continue

    # 保存原始数据
    df = pd.DataFrame(movies)
    if len(df) > 0:
        df.to_csv("douban_top250_raw.csv", index=False, encoding="utf-8-sig")
        print(f"数据采集完成！共获取 {len(df)} 部电影")
    else:
        print("未能获取到任何电影数据")
    
    return df


def clean_data(df):
    """数据清洗和预处理"""
    if df.empty:
        print("数据为空，无法清洗")
        return df
    
    print("开始数据清洗...")
    df_clean = df.copy()
    
    # 去重
    original_count = len(df_clean)
    df_clean = df_clean.drop_duplicates(subset=['title'])
    print(f"去重：{original_count} -> {len(df_clean)} 条记录")
    
    # 缺失值处理
    df_clean = df_clean.dropna(subset=['title', 'rating'])
    print(f"去除缺失值后：{len(df_clean)} 条记录")
    
    # 数据类型转换
    df_clean["year"] = pd.to_numeric(df_clean["year"], errors="coerce")
    df_clean = df_clean[df_clean["year"] > 0]  # 过滤无效年份
    df_clean["year"] = df_clean["year"].astype(int)
    
    # 数据标准化
    df_clean["country"] = df_clean["country"].str.strip()
    df_clean["genre"] = df_clean["genre"].str.strip()
    
    # 标准化国家/地区名称
    df_clean["country"] = df_clean["country"].str.replace("中国大陆", "中国内地")
    
    # 过滤异常数据
    df_clean = df_clean[(df_clean["rating"] >= 0) & (df_clean["rating"] <= 10)]
    df_clean = df_clean[df_clean["rating_num"] > 0]
    
    # 保存清洗后数据
    if len(df_clean) > 0:
        df_clean.to_csv("douban_top250_clean.csv", index=False, encoding="utf-8-sig")
        print(f"数据清洗完成！最终获得 {len(df_clean)} 条有效记录")
    else:
        print("清洗后无有效数据")
    
    return df_clean


def create_visualizations(df):
    """
    创建数据可视化图表
    
    基于清洗后的电影数据，生成多种可视化图表，包括：
    1. 评分分布直方图
    2. 年代分布条形图
    3. 评分与年份关系散点图
    4. 国家/地区分布条形图
    
    参数:
        df: pandas DataFrame，包含清洗后的电影数据
    
    返回:
        None: 函数生成图表并保存到文件，不返回值
    """
    if df.empty:
        print("数据为空，无法创建图表")
        return
    
    print("开始创建数据可视化图表...")
    
    # 创建子图
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('豆瓣电影Top250数据分析', fontsize=16, fontweight='bold')
    
    # 1. 评分分布直方图
    axes[0, 0].hist(df['rating'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    axes[0, 0].set_title('电影评分分布')
    axes[0, 0].set_xlabel('评分')
    axes[0, 0].set_ylabel('电影数量')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 添加统计信息
    mean_rating = df['rating'].mean()
    axes[0, 0].axvline(mean_rating, color='red', linestyle='--', 
                      label=f'平均分: {mean_rating:.2f}')
    axes[0, 0].legend()
    
    # 2. 年代分布
    df['decade'] = (df['year'] // 10) * 10
    decade_counts = df['decade'].value_counts().sort_index()
    axes[0, 1].bar(decade_counts.index, decade_counts.values, 
                   color='lightgreen', alpha=0.7, edgecolor='black')
    axes[0, 1].set_title('电影年代分布')
    axes[0, 1].set_xlabel('年代')
    axes[0, 1].set_ylabel('电影数量')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. 国家/地区分布（前10）
    country_counts = df['country'].value_counts().head(10)
    axes[1, 0].barh(range(len(country_counts)), country_counts.values, 
                    color='orange', alpha=0.7, edgecolor='black')
    axes[1, 0].set_yticks(range(len(country_counts)))
    axes[1, 0].set_yticklabels(country_counts.index)
    axes[1, 0].set_title('主要国家/地区电影数量')
    axes[1, 0].set_xlabel('电影数量')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. 评分 vs 年份散点图
    axes[1, 1].scatter(df['year'], df['rating'], alpha=0.6, color='purple', s=30)
    axes[1, 1].set_title('评分与年份关系')
    axes[1, 1].set_xlabel('年份')
    axes[1, 1].set_ylabel('评分')
    axes[1, 1].grid(True, alpha=0.3)
    
    # 添加趋势线
    z = np.polyfit(df['year'], df['rating'], 1)
    p = np.poly1d(z)
    axes[1, 1].plot(df['year'], p(df['year']), "r--", alpha=0.8, 
                   label=f'趋势线: y={z[0]:.4f}x+{z[1]:.2f}')
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.savefig('douban_movie_analysis.png', dpi=300, bbox_inches='tight')
    print("主要分析图表已保存为: douban_movie_analysis.png")
    
    # 创建类型分析图
    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # 类型词云效果（真正的词云）
    all_genres = []
    for genres in df['genre']:
        if genres != '未知':
            all_genres.extend(genres.split())
    
    genre_counter = Counter(all_genres)
    top_genres = dict(genre_counter.most_common(15))
    
    # 生成词云图
    try:
        # 准备词云数据
        genre_text = " ".join([genre for genre, count in top_genres.items() 
                              for _ in range(count)])
        
        # 生成词云图 - 添加字体检测
        font_path = None
        import os
        
        # 尝试不同系统的字体路径
        font_paths = [
            'C:/Windows/Fonts/msyh.ttc',  # Windows 微软雅黑
            'C:/Windows/Fonts/simsun.ttc',  # Windows 宋体
            '/System/Library/Fonts/PingFang.ttc',  # macOS 苹方
            '/System/Library/Fonts/STHeiti Light.ttc',  # macOS 黑体-简
            '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',  # Linux
        ]
        
        for path in font_paths:
            if os.path.exists(path):
                font_path = path
                break
        
        # 生成词云图
        wordcloud = WordCloud(
            font_path=font_path,  # 动态检测字体路径
            width=600, 
            height=400, 
            background_color='white',
            max_words=100,
            relative_scaling=0.5,
            colormap='viridis'
        ).generate(genre_text)
        
        # 显示词云图
        ax1.imshow(wordcloud, interpolation='bilinear')
        ax1.axis('off')
        ax1.set_title('电影类型词云图')
        
        # 保存词云图为独立文件
        plt.figure(figsize=(10, 6))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('豆瓣电影Top250 - 电影类型词云图', fontsize=16, pad=20)
        plt.tight_layout()
        plt.savefig('douban_genre_wordcloud.png', dpi=300, bbox_inches='tight')
        plt.close()  # 关闭图形窗口以释放内存
        print("类型词云图已保存为: douban_genre_wordcloud.png")
    except Exception as e:
        # 如果词云生成失败，则回退到条形图
        print(f"词云生成失败: {e}")
        ax1.barh(range(len(top_genres)), list(top_genres.values()), 
                 color='lightcoral', alpha=0.7, edgecolor='black')
        ax1.set_yticks(range(len(top_genres)))
        ax1.set_yticklabels(list(top_genres.keys()))
        ax1.set_title('电影类型分布（前15名）')
        ax1.set_xlabel('出现次数')
        ax1.grid(True, alpha=0.3)
    
    # 评分区间分布饼图
    rating_bins = pd.cut(df['rating'], 
                        bins=[0, 7, 8, 9, 10], 
                        labels=['7分以下', '7-8分', '8-9分', '9分以上'])
    rating_counts = rating_bins.value_counts()
    
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
    ax2.pie(rating_counts.values, labels=rating_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90)
    ax2.set_title('电影评分区间分布')
    
    plt.tight_layout()
    plt.savefig('douban_movie_genre_analysis.png', dpi=300, bbox_inches='tight')
    print("类型分析图表已保存为: douban_movie_genre_analysis.png")
    
    # 创建数据统计报告
    create_data_report(df)


def create_data_report(df):
    """创建数据统计报告"""
    print("\n=== 豆瓣电影Top250数据分析报告 ===")
    print(f"数据时间范围: {df['year'].min()} - {df['year'].max()}")
    print(f"平均评分: {df['rating'].mean():.2f}")
    print(f"评分中位数: {df['rating'].median():.2f}")
    print(f"最高评分: {df['rating'].max():.1f}")
    print(f"最低评分: {df['rating'].min():.1f}")
    
    print(f"\n评分标准差: {df['rating'].std():.2f}")
    print(f"平均评价人数: {df['rating_num'].mean():.0f}")
    
    print(f"\n主要国家/地区:")
    for i, (country, count) in enumerate(df['country'].value_counts().head(5).items(), 1):
        print(f"{i}. {country}: {count}部")
    
    print(f"\n主要电影类型:")
    all_genres = []
    for genres in df['genre']:
        if genres != '未知':
            all_genres.extend(genres.split())
    
    genre_counter = Counter(all_genres)
    for i, (genre, count) in enumerate(genre_counter.most_common(5), 1):
        print(f"{i}. {genre}: {count}次")
    
    # 评分最高和最低的电影
    print(f"\n评分最高的5部电影:")
    top_movies = df.nlargest(5, 'rating')[['title', 'rating', 'year']]
    for i, (_, movie) in enumerate(top_movies.iterrows(), 1):
        print(f"{i}. {movie['title']} ({movie['year']}) - {movie['rating']}")
    
    print(f"\n评分最低的5部电影:")
    bottom_movies = df.nsmallest(5, 'rating')[['title', 'rating', 'year']]
    for i, (_, movie) in enumerate(bottom_movies.iterrows(), 1):
        print(f"{i}. {movie['title']} ({movie['year']}) - {movie['rating']}")


def main():
    """主函数"""
    print("=== 豆瓣电影Top250爬取和分析系统 ===\n")
    
    # 爬取数据
    raw_data = crawl_douban_top250()
    
    if raw_data.empty:
        print("爬取失败，程序退出")
        return
    
    # 数据清洗
    clean_data_result = clean_data(raw_data)
    
    if clean_data_result.empty:
        print("数据清洗失败，程序退出")
        return
    
    # 创建可视化图表
    create_visualizations(clean_data_result)
    
    print("\n=== 任务完成 ===")
    print("生成的文件:")
    print("1. douban_top250_raw.csv - 原始数据")
    print("2. douban_top250_clean.csv - 清洗后数据")
    print("3. douban_movie_analysis.png - 主要分析图表")
    print("4. douban_movie_genre_analysis.png - 类型分析图表")


if __name__ == "__main__":
    main()