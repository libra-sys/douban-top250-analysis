#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆瓣电影Top250数据分析系统 - 集成测试脚本
"""

import os
import sys
import json
import csv
import time
import requests
from datetime import datetime

class SystemIntegrationTest:
    def __init__(self):
        self.test_results = []
        self.base_url = "http://localhost:8000"
        self.web_path = "/web"
        
    def log_test(self, test_name, passed, message="", details=None):
        """记录测试结果"""
        result = {
            "test": test_name,
            "status": "✅ PASS" if passed else "❌ FAIL",
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }
        self.test_results.append(result)
        
        status_icon = "✅" if passed else "❌"
        print(f"{status_icon} {test_name}: {message}")
        
        if details and not passed:
            print(f"   详细信息: {details}")

    def test_data_files(self):
        """测试数据文件存在性和完整性"""
        print("\n🔍 测试数据文件...")
        
        # 检查原始数据文件
        raw_file = "douban_top250_raw.csv"
        if os.path.exists(raw_file):
            with open(raw_file, 'r', encoding='utf-8') as f:
                raw_lines = len(f.readlines())
            self.log_test("原始数据文件", True, f"文件存在，共{raw_lines}行")
        else:
            self.log_test("原始数据文件", False, "文件不存在")

        # 检查清洗数据文件
        clean_file = "douban_top250_clean.csv"
        if os.path.exists(clean_file):
            with open(clean_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                clean_lines = len(list(reader))
                
            # 验证数据格式
            with open(clean_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader)
                sample_row = next(reader)
                
            expected_columns = ['title', 'rating', 'rating_num', 'year', 'country', 'genre']
            
            if len(header) == 6 and len(sample_row) == 6:
                self.log_test("清洗数据文件格式", True, f"格式正确，共{clean_lines}行（包含标题）")
            else:
                self.log_test("清洗数据文件格式", False, f"格式错误，期望6列，实际{len(header)}列")
                
        else:
            self.log_test("清洗数据文件", False, "文件不存在")

    def test_api_functionality(self):
        """测试API功能"""
        print("\n🔌 测试静态JSON API功能...")
        
        # 测试静态JSON API端点
        api_url = f"{self.base_url}{self.web_path}/douban_data.json"
        
        try:
            response = requests.get(api_url, timeout=10)
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                if 'application/json' in content_type:
                    try:
                        data = response.json()
                        required_fields = ['total_movies', 'avg_rating', 'rating_distribution']
                        
                        missing_fields = [field for field in required_fields if field not in data]
                        
                        if not missing_fields:
                            self.log_test("静态JSON API响应", True, f"返回有效JSON数据，包含{len(data)}个字段")
                            
                            # 额外验证数据完整性
                            if data['total_movies'] > 0 and data['avg_rating'] > 0:
                                self.log_test("API数据完整性", True, f"数据有效：{data['total_movies']}部电影，平均{data['avg_rating']}分")
                            else:
                                self.log_test("API数据完整性", False, "数据值异常")
                                
                        else:
                            self.log_test("静态JSON API响应", False, f"缺少必要字段: {missing_fields}")
                            
                    except json.JSONDecodeError:
                        self.log_test("静态JSON API响应", False, "响应不是有效的JSON格式")
                        
                elif 'text/php' in content_type:
                    self.log_test("静态JSON API", False, "检测到PHP源代码，静态API配置可能有问题")
                    
                else:
                    self.log_test("静态JSON API响应", False, f"意外的Content-Type: {content_type}")
                    
            else:
                self.log_test("静态JSON API可访问性", False, f"HTTP状态码: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            self.log_test("静态JSON API可访问性", False, "无法连接到服务器，请确保服务器正在运行")
        except Exception as e:
            self.log_test("静态JSON API测试", False, f"测试失败: {str(e)}")

    def test_web_files(self):
        """测试Web文件完整性"""
        print("\n🌐 测试Web文件...")
        
        web_files = [
            "web/index.html",
            "web/dashboard.html", 
            "web/dashboard.css",
            "web/dashboard.js",
            "web/api/douban_data.php"
        ]
        
        for file_path in web_files:
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                self.log_test(f"文件存在: {file_path}", True, f"文件大小: {file_size} bytes")
            else:
                self.log_test(f"文件存在: {file_path}", False, "文件不存在")

    def test_data_consistency(self):
        """测试数据一致性"""
        print("\n📊 测试数据一致性...")
        
        try:
            # 重新运行数据处理逻辑
            import test_api
            
            movie_data = test_api.get_movie_data()
            
            if movie_data:
                # 检查数据范围
                ratings = [movie['rating'] for movie in movie_data]
                years = [movie['year'] for movie in movie_data]
                
                avg_rating = sum(ratings) / len(ratings)
                min_rating = min(ratings)
                max_rating = max(ratings)
                min_year = min(years)
                max_year = max(years)
                
                # 验证数据合理性
                if 8.0 <= avg_rating <= 10.0:
                    self.log_test("平均评分合理性", True, f"平均评分: {avg_rating:.2f}")
                else:
                    self.log_test("平均评分合理性", False, f"平均评分异常: {avg_rating}")
                    
                if min_year >= 1900 and max_year <= 2030:
                    self.log_test("年份范围合理性", True, f"年份范围: {min_year}-{max_year}")
                else:
                    self.log_test("年份范围合理性", False, f"年份范围异常: {min_year}-{max_year}")
                    
                # 检查重复数据
                titles = [movie['title'] for movie in movie_data]
                unique_titles = set(titles)
                
                if len(titles) == len(unique_titles):
                    self.log_test("数据唯一性", True, f"无重复电影，共{len(titles)}部")
                else:
                    duplicates = len(titles) - len(unique_titles)
                    self.log_test("数据唯一性", False, f"发现{duplicates}部重复电影")
                    
            else:
                self.log_test("数据处理", False, "无法读取电影数据")
                
        except ImportError:
            self.log_test("数据处理模块", False, "无法导入test_api模块")
        except Exception as e:
            self.log_test("数据一致性测试", False, f"测试失败: {str(e)}")

    def test_performance(self):
        """测试系统性能"""
        print("\n⚡ 测试系统性能...")
        
        try:
            # 测试数据读取性能
            start_time = time.time()
            
            with open("douban_top250_clean.csv", 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                data = list(reader)
                
            read_time = time.time() - start_time
            
            if read_time < 1.0:  # 1秒内读取完成
                self.log_test("数据读取性能", True, f"读取{len(data)}行数据耗时{read_time:.3f}秒")
            else:
                self.log_test("数据读取性能", False, f"读取耗时过长: {read_time:.3f}秒")
                
        except Exception as e:
            self.log_test("性能测试", False, f"测试失败: {str(e)}")

    def generate_report(self):
        """生成测试报告"""
        print("\n" + "="*50)
        print("📋 集成测试报告")
        print("="*50)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if "✅" in r["status"]])
        failed_tests = total_tests - passed_tests
        
        print(f"\n📊 测试统计:")
        print(f"   总测试数: {total_tests}")
        print(f"   通过: {passed_tests}")
        print(f"   失败: {failed_tests}")
        print(f"   成功率: {(passed_tests/total_tests)*100:.1f}%")
        
        print(f"\n📝 详细结果:")
        for result in self.test_results:
            print(f"   {result['status']} {result['test']}: {result['message']}")
            
        # 保存详细报告
        report_file = "integration_test_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "summary": {
                    "total": total_tests,
                    "passed": passed_tests,
                    "failed": failed_tests,
                    "success_rate": (passed_tests/total_tests)*100
                },
                "details": self.test_results,
                "timestamp": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
            
        print(f"\n💾 详细报告已保存到: {report_file}")
        
        # 提供使用建议
        print(f"\n💡 使用建议:")
        if failed_tests == 0:
            print("   ✅ 系统运行正常，可以正常使用！")
            print("   📍 访问地址: http://localhost:8000/web/dashboard.html")
        else:
            print("   ⚠️  发现问题，请检查失败的测试项")
            print("   🔧 建议检查服务器配置和数据文件")

    def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始运行系统集成测试...")
        print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        self.test_data_files()
        self.test_web_files()
        self.test_data_consistency()
        self.test_performance()
        self.test_api_functionality()
        
        self.generate_report()

if __name__ == "__main__":
    # 检查必要的模块
    try:
        import requests
    except ImportError:
        print("❌ 缺少requests模块，请运行: pip install requests")
        sys.exit(1)
    
    # 运行测试
    test = SystemIntegrationTest()
    test.run_all_tests()