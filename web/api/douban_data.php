<?php
// 设置响应头
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// 处理预检请求
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// 引入数据处理库
require_once '../data_processor.php';

// 获取电影数据
function getMovieData() {
    try {
        // 读取清洗后的数据文件
        $cleanDataFile = dirname(__DIR__) . '/douban_top250_clean.csv';
        
        if (!file_exists($cleanDataFile)) {
            throw new Exception("数据文件不存在: $cleanDataFile");
        }
        
        // 打开文件并读取数据
        $data = [];
        if (($handle = fopen($cleanDataFile, 'r')) !== FALSE) {
            // 跳过标题行
            $header = fgetcsv($handle);
            
            // 读取数据行
            while (($row = fgetcsv($handle)) !== FALSE) {
                if (count($row) >= 6) { // 确保有足够的列
                    $data[] = [
                        'title' => $row[0],
                        'rating' => floatval($row[1]),
                        'rating_num' => intval($row[2]),
                        'year' => intval($row[3]),
                        'country' => $row[4],
                        'genre' => $row[5]
                    ];
                }
            }
            fclose($handle);
        }
        
        if (empty($data)) {
            throw new Exception("数据文件为空或格式错误");
        }
        
        return $data;
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode([
            'error' => true,
            'message' => $e->getMessage()
        ]);
        exit();
    }
}

// 处理评分分布
function processRatingDistribution($data) {
    // 定义评分区间
    $intervals = [
        '8.0-8.5' => 0,
        '8.5-9.0' => 0,
        '9.0-9.5' => 0,
        '9.5-10.0' => 0
    ];
    
    // 统计每个区间的电影数量
    foreach ($data as $movie) {
        $rating = $movie['rating'];
        
        if ($rating >= 8.0 && $rating < 8.5) {
            $intervals['8.0-8.5']++;
        } elseif ($rating >= 8.5 && $rating < 9.0) {
            $intervals['8.5-9.0']++;
        } elseif ($rating >= 9.0 && $rating < 9.5) {
            $intervals['9.0-9.5']++;
        } elseif ($rating >= 9.5) {
            $intervals['9.5-10.0']++;
        }
    }
    
    return [
        'labels' => array_keys($intervals),
        'values' => array_values($intervals)
    ];
}

// 处理年代分布
function processDecadeDistribution($data) {
    $decades = [];
    
    // 统计每个年代的电影数量
    foreach ($data as $movie) {
        $year = $movie['year'];
        $decade = floor($year / 10) * 10; // 计算年代
        
        if (!isset($decades[$decade])) {
            $decades[$decade] = 0;
        }
        $decades[$decade]++;
    }
    
    // 排序
    ksort($decades);
    
    return [
        'labels' => array_map(function($decade) {
            return $decade . '年代';
        }, array_keys($decades)),
        'values' => array_values($decades)
    ];
}

// 处理评分趋势
function processRatingTrend($data) {
    // 按年份排序
    usort($data, function($a, $b) {
        return $a['year'] - $b['year'];
    });
    
    // 准备散点图数据
    $points = [];
    foreach ($data as $movie) {
        $points[] = [
            $movie['year'],
            $movie['rating']
        ];
    }
    
    // 计算趋势线
    $trendLine = calculateTrendLine($points);
    
    return [
        'points' => $points,
        'trend_line' => $trendLine
    ];
}

// 计算趋势线（线性回归）
function calculateTrendLine($points) {
    if (count($points) < 2) {
        return $points;
    }
    
    $n = count($points);
    $sumX = 0;
    $sumY = 0;
    $sumXY = 0;
    $sumXX = 0;
    
    foreach ($points as $point) {
        $x = $point[0];
        $y = $point[1];
        $sumX += $x;
        $sumY += $y;
        $sumXY += $x * $y;
        $sumXX += $x * $x;
    }
    
    // 计算线性回归参数
    $slope = ($n * $sumXY - $sumX * $sumY) / ($n * $sumXX - $sumX * $sumX);
    $intercept = ($sumY - $slope * $sumX) / $n;
    
    // 生成趋势线上的点
    $trendLine = [];
    $minX = $points[0][0];
    $maxX = $points[count($points) - 1][0];
    
    for ($x = $minX; $x <= $maxX; $x += 5) { // 每5年取一个点
        $y = $slope * $x + $intercept;
        $trendLine[] = [$x, $y];
    }
    
    return $trendLine;
}

// 处理类型分布
function processGenreDistribution($data) {
    $genreCount = [];
    
    // 统计每个类型的出现次数
    foreach ($data as $movie) {
        $genres = explode(' ', trim($movie['genre']));
        foreach ($genres as $genre) {
            $genre = trim($genre);
            if (!empty($genre) && $genre !== '未知') {
                if (!isset($genreCount[$genre])) {
                    $genreCount[$genre] = 0;
                }
                $genreCount[$genre]++;
            }
        }
    }
    
    // 排序并取前15个
    arsort($genreCount);
    $topGenres = array_slice($genreCount, 0, 15, true);
    
    return [
        'labels' => array_keys($topGenres),
        'values' => array_values($topGenres)
    ];
}

// 处理国家/地区分布
function processCountryDistribution($data) {
    $countryCount = [];
    
    // 统计每个国家的电影数量
    foreach ($data as $movie) {
        $countries = explode(' ', trim($movie['country']));
        foreach ($countries as $country) {
            $country = trim($country);
            if (!empty($country) && $country !== '未知') {
                if (!isset($countryCount[$country])) {
                    $countryCount[$country] = 0;
                }
                $countryCount[$country]++;
            }
        }
    }
    
    // 排序并取前10个
    arsort($countryCount);
    $topCountries = array_slice($countryCount, 0, 10, true);
    
    // 转换为饼图所需格式
    $result = [];
    foreach ($topCountries as $country => $count) {
        $result[] = [
            'name' => $country,
            'value' => $count
        ];
    }
    
    return $result;
}

// 处理评分区间分布
function processRatingInterval($data) {
    $intervals = [
        ['name' => '7分以下', 'value' => 0],
        ['name' => '7-8分', 'value' => 0],
        ['name' => '8-9分', 'value' => 0],
        ['name' => '9分以上', 'value' => 0]
    ];
    
    // 统计每个区间的电影数量
    foreach ($data as $movie) {
        $rating = $movie['rating'];
        
        if ($rating < 7) {
            $intervals[0]['value']++;
        } elseif ($rating < 8) {
            $intervals[1]['value']++;
        } elseif ($rating < 9) {
            $intervals[2]['value']++;
        } else {
            $intervals[3]['value']++;
        }
    }
    
    return $intervals;
}

// 获取概览数据
function getOverviewData($data) {
    // 计算基本统计信息
    $totalMovies = count($data);
    
    $ratings = array_column($data, 'rating');
    $avgRating = array_sum($ratings) / count($ratings);
    
    // 找出主要国家/地区
    $countries = [];
    foreach ($data as $movie) {
        $countryList = explode(' ', trim($movie['country']));
        foreach ($countryList as $country) {
            $country = trim($country);
            if (!empty($country) && $country !== '未知') {
                if (!isset($countries[$country])) {
                    $countries[$country] = 0;
                }
                $countries[$country]++;
            }
        }
    }
    
    arsort($countries);
    $mainRegion = array_key_first($countries);
    
    // 获取最后更新时间
    $cleanDataFile = dirname(__DIR__) . '/douban_top250_clean.csv';
    $lastUpdate = date('Y-m-d H:i:s', filemtime($cleanDataFile));
    
    return [
        'total_movies' => $totalMovies,
        'avg_rating' => $avgRating,
        'last_update' => $lastUpdate,
        'main_region' => $mainRegion
    ];
}

// 处理请求
try {
    // 获取电影数据
    $movieData = getMovieData();
    
    // 处理各种统计
    $overviewData = getOverviewData($movieData);
    $ratingDistribution = processRatingDistribution($movieData);
    $decadeDistribution = processDecadeDistribution($movieData);
    $ratingTrend = processRatingTrend($movieData);
    $genreDistribution = processGenreDistribution($movieData);
    $countryDistribution = processCountryDistribution($movieData);
    $ratingInterval = processRatingInterval($movieData);
    
    // 构建返回数据
    $result = [
        'total_movies' => $overviewData['total_movies'],
        'avg_rating' => $overviewData['avg_rating'],
        'last_update' => $overviewData['last_update'],
        'main_region' => $overviewData['main_region'],
        'rating_distribution' => $ratingDistribution,
        'decade_distribution' => $decadeDistribution,
        'rating_trend' => $ratingTrend,
        'genre_distribution' => $genreDistribution,
        'country_distribution' => $countryDistribution,
        'rating_interval' => $ratingInterval
    ];
    
    // 返回JSON数据
    echo json_encode($result, JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'error' => true,
        'message' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}