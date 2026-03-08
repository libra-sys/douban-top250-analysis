<?php
/*
 * 豆瓣电影Top250爬虫调度器API
 * 提供爬虫调度相关的API接口，包括：
 * - 启动定时爬取任务
 * - 立即执行一次爬取
 */
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// 处理预检请求
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// 处理请求
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    $action = isset($_GET['action']) ? $_GET['action'] : '';
    
    // 执行相应操作
    switch ($action) {
        case 'start':
            startScheduler();
            break;
        case 'run':
            runCrawlerNow();
            break;
        default:
            // 未知操作
            http_response_code(400);
            echo json_encode([
                'success' => false,
                'message' => '未知操作'
            ], JSON_UNESCAPED_UNICODE);
            break;
    }
} else {
    // 非GET请求
    http_response_code(405);
    echo json_encode([
        'success' => false,
        'message' => '只支持GET请求'
    ], JSON_UNESCAPED_UNICODE);
}

/*
 * 启动定时爬取任务
 * 启动后台定时任务，定期执行爬虫脚本
 */
function startScheduler() {
    try {
        // 获取Python脚本路径
        $pythonPath = dirname(__DIR__) . '/scheduler.py';
        $logPath = dirname(__DIR__) . '/logs/scheduler.log';
        
        // 创建日志目录
        if (!file_exists(dirname($logPath))) {
            mkdir(dirname($logPath), 0777, true);
        }
        
        // 在Windows环境下，使用Python执行调度器脚本
        if (PHP_OS_FAMILY === 'Windows') {
            $command = "python \"$pythonPath\" > \"$logPath\" 2>&1 &";
            $output = [];
            $returnCode = 0;
            exec($command, $output, $returnCode);
            
            // 检查返回码
            if ($returnCode === 0) {
                echo json_encode([
                    'success' => true,
                    'message' => '定时爬取已成功启动'
                ], JSON_UNESCAPED_UNICODE);
            } else {
                echo json_encode([
                    'success' => false,
                    'message' => '启动定时爬取失败，请检查Python环境'
                ], JSON_UNESCAPED_UNICODE);
            }
        } else {
            // Linux/Unix环境下的处理
            $command = "python3 \"$pythonPath\" > \"$logPath\" 2>&1 &";
            exec($command);
            
            echo json_encode([
                'success' => true,
                'message' => '定时爬取已成功启动'
            ], JSON_UNESCAPED_UNICODE);
        }
    } catch (Exception $e) {
        echo json_encode([
            'success' => false,
            'message' => '启动定时爬取时发生错误: ' . $e->getMessage()
        ], JSON_UNESCAPED_UNICODE);
    }
}

/*
 * 立即执行一次爬取任务
 * 立即启动爬虫脚本执行一次完整的爬取操作
 */
function runCrawlerNow() {
    try {
        // 获取Python脚本路径
        $pythonPath = dirname(__DIR__) . '/1.py';
        $logPath = dirname(__DIR__) . '/logs/crawler.log';
        
        // 创建日志目录
        if (!file_exists(dirname($logPath))) {
            mkdir(dirname($logPath), 0777, true);
        }
        
        // 在Windows环境下，使用Python执行爬虫脚本
        if (PHP_OS_FAMILY === 'Windows') {
            $command = "python \"$pythonPath\" > \"$logPath\" 2>&1";
            $output = [];
            $returnCode = 0;
            exec($command, $output, $returnCode);
            
            // 检查返回码
            if ($returnCode === 0) {
                echo json_encode([
                    'success' => true,
                    'message' => '爬取任务已启动'
                ], JSON_UNESCAPED_UNICODE);
            } else {
                echo json_encode([
                    'success' => false,
                    'message' => '立即爬取失败，请检查Python环境'
                ], JSON_UNESCAPED_UNICODE);
            }
        } else {
            // Linux/Unix环境下的处理
            $command = "python3 \"$pythonPath\" > \"$logPath\" 2>&1";
            exec($command);
            
            echo json_encode([
                'success' => true,
                'message' => '爬取任务已启动'
            ], JSON_UNESCAPED_UNICODE);
        }
    } catch (Exception $e) {
        echo json_encode([
            'success' => false,
            'message' => '立即爬取时发生错误: ' . $e->getMessage()
        ], JSON_UNESCAPED_UNICODE);
    }
}