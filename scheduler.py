"""
豆瓣电影Top250定时爬虫调度器
实现定时任务调度功能，每天凌晨2点和每周日上午10点执行爬虫任务
"""

import schedule
import time
import logging
import os
from datetime import datetime
import json

# 配置日志
# 设置日志级别为INFO，记录到文件和控制台
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('DoubanScheduler')

# 导入爬虫模块
# 导入1.py中的爬虫功能，包括数据爬取、清洗和可视化功能
try:
    from douban_spider import crawl_douban_top250, clean_data, create_visualizations
except ImportError:
    logger.error("无法导入1.py模块，请确保文件在正确位置")
    exit(1)

def run_crawl_task():
    """
    执行一次完整的爬虫任务
    包括数据爬取、清洗和可视化生成
    """
    logger.info("开始执行定时爬取任务...")
    
    try:
        # 记录任务开始时间
        start_time = datetime.now()
        logger.info(f"任务开始时间: {start_time}")
        
        # 执行爬取
        raw_data = crawl_douban_top250()
        
        # 检查爬取结果
        if raw_data.empty:
            logger.error("爬取失败，未获取到数据")
            return False
        
        # 数据清洗
        clean_data_result = clean_data(raw_data)
        
        # 检查清洗结果
        if clean_data_result.empty:
            logger.error("数据清洗失败")
            return False
        
        # 创建可视化
        create_visualizations(clean_data_result)
        
        # 记录任务结束时间和耗时
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        logger.info(f"任务完成时间: {end_time}")
        logger.info(f"任务耗时: {duration:.2f}秒")
        
        # 记录任务成功
        task_record = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_seconds": duration,
            "status": "success",
            "record_count": len(clean_data_result),
            "task_type": "douban_top250_crawl"
        }
        
        # 保存任务记录
        save_task_record(task_record)
        logger.info(f"任务执行成功，处理了{len(clean_data_result)}条记录")
        
        return True
    
    except Exception as e:
        # 记录错误日志
        logger.error(f"执行任务时出错: {e}")
        
        # 记录任务失败
        task_record = {
            "start_time": start_time.isoformat(),
            "end_time": datetime.now().isoformat(),
            "duration_seconds": (datetime.now() - start_time).total_seconds(),
            "status": "error",
            "error_message": str(e),
            "task_type": "douban_top250_crawl"
        }
        
        # 保存任务记录
        save_task_record(task_record)
        logger.info("任务执行失败，记录已保存")
        
        return False

def save_task_record(record):
    """
    保存任务执行记录到JSON文件
    记录包含任务执行时间、状态和结果信息
    """
    try:
        record_file = "task_records.json"
        
        # 读取现有记录
        records = []
        if os.path.exists(record_file):
            try:
                with open(record_file, 'r', encoding='utf-8') as f:
                    records = json.load(f)
            except json.JSONDecodeError:
                logger.warning("任务记录文件格式错误，将创建新文件")
        
        # 添加新记录
        records.append(record)
        
        # 保存更新后的记录
        with open(record_file, 'w', encoding='utf-8') as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
        logger.info(f"任务记录已保存到{record_file}")
            
    except Exception as e:
        logger.error(f"保存任务记录失败: {e}")

def start_scheduler():
    """
    启动定时任务调度器
    设置每天凌晨2点和每周日上午10点的任务，并立即执行一次任务
    """
    logger.info("启动豆瓣电影定时爬取调度器...")
    
    # 设置定时任务
    # 每天凌晨2点执行
    schedule.every().day.at("02:00").do(run_crawl_task)
    
    # 每周日上午10点执行
    schedule.every().sunday.at("10:00").do(run_crawl_task)
    
    # 也可以手动设置间隔执行
    # schedule.every(6).hours.do(run_crawl_task)
    
    logger.info("定时任务已设置:")
    logger.info("1. 每天凌晨2:00执行")
    logger.info("2. 每周日上午10:00执行")
    
    # 立即执行一次任务
    logger.info("立即执行一次任务...")
    run_crawl_task()
    
    # 持续运行调度器
    logger.info("调度器已启动，等待执行定时任务...")
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次

if __name__ == "__main__":
    start_scheduler()