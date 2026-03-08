#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试豆瓣数据API逻辑的Python版本
"""

import csv
import json
from datetime import datetime
import os

def get_movie_data():
    """获取电影数据"""
    try:
        # 读取清洗后的数据文件
        clean_data_file = os.path.join(os.path.dirname(__file__), 'douban_top250_clean.csv')
        
        if not os.path.exists(clean_data_file):
            raise Exception(f"数据文件不存在: {clean_data_file}")
        
        # 读取CSV数据
        data = []
        with open(clean_data_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)  # 跳过标题行
            
            # 读取数据行
            for row in reader:
                if len(row) >= 6:  # 确保有足够的列
                    data.append({
                        'title': row[0],
                        'rating': float(row[1]),
                        'rating_num': int(row[2]),
                        'year': int(row[3]),
                        'country': row[4],
                        'genre': row[5]
                    })
        
        if not data:
            raise Exception("数据文件为空或格式错误")
        
        return data
    except Exception as e:
        print(f"错误: {e}")
        return None

def get_overview_data(data):
    """获取概览数据"""
    # 计算基本统计信息
    total_movies = len(data)
    
    ratings = [movie['rating'] for movie in data]
    avg_rating = sum(ratings) / len(ratings)
    
    # 找出主要国家/地区
    countries = {}
    for movie in data:
        country_list = movie['country'].split()
        for country in country_list:
            country = country.strip()
            if country and country != '未知':
                countries[country] = countries.get(country, 0) + 1
    
    main_region = max(countries, key=countries.get) if countries else "未知"
    
    # 获取最后更新时间
    clean_data_file = os.path.join(os.path.dirname(__file__), 'douban_top250_clean.csv')
    last_update = datetime.fromtimestamp(os.path.getmtime(clean_data_file)).strftime('%Y-%m-%d %H:%M:%S')
    
    return {
        'total_movies': total_movies,
        'avg_rating': avg_rating,
        'last_update': last_update,
        'main_region': main_region
    }

def process_rating_distribution(data):
    """处理评分分布"""
    intervals = {
        '8.0-8.5': 0,
        '8.5-9.0': 0,
        '9.0-9.5': 0,
        '9.5-10.0': 0
    }
    
    # 统计每个区间的电影数量
    for movie in data:
        rating = movie['rating']
        
        if 8.0 <= rating < 8.5:
            intervals['8.0-8.5'] += 1
        elif 8.5 <= rating < 9.0:
            intervals['8.5-9.0'] += 1
        elif 9.0 <= rating < 9.5:
            intervals['9.0-9.5'] += 1
        elif rating >= 9.5:
            intervals['9.5-10.0'] += 1
    
    return {
        'labels': list(intervals.keys()),
        'values': list(intervals.values())
    }

def main():
    """主测试函数"""
    print("开始测试豆瓣数据API...")
    
    # 获取数据
    movie_data = get_movie_data()
    
    if not movie_data:
        print("❌ 数据获取失败")
        return False
    
    print(f"✅ 成功读取 {len(movie_data)} 条电影数据")
    
    # 测试概览数据
    overview = get_overview_data(movie_data)
    print(f"✅ 概览数据: {overview}")
    
    # 测试评分分布
    rating_dist = process_rating_distribution(movie_data)
    print(f"✅ 评分分布: {rating_dist}")
    
    # 生成完整的API响应格式
    result = {
        'total_movies': overview['total_movies'],
        'avg_rating': overview['avg_rating'],
        'last_update': overview['last_update'],
        'main_region': overview['main_region'],
        'rating_distribution': rating_dist,
        'test_success': True,
        'message': '数据连接测试成功'
    }
    
    print("\n📊 API响应预览:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    return True

if __name__ == "__main__":
    main()