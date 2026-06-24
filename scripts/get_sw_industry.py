#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取行业板块资金流向数据
使用akshare获取数据

使用方法:
    python3 get_sw_industry.py [period]
    
参数:
    period: day(当日) / 3day(3日) / 5day(5日) / 10day(10日)
    
示例:
    python3 get_sw_industry.py day
    python3 get_sw_industry.py 5day
"""

import json
import sys
import os

def debug(msg):
    """打印调试信息"""
    print(f"[DEBUG] {msg}", file=sys.stderr)

def error(msg):
    """打印错误信息"""
    print(f"[ERROR] {msg}", file=sys.stderr)

try:
    import akshare as ak
    debug(f"akshare版本: {ak.__version__}")
except ImportError:
    error("akshare未安装，请运行: pip install akshare")
    sys.exit(1)


def get_industry_fund_flow(period="今日"):
    """
    获取行业资金流向数据
    
    Args:
        period: 今日/5日/10日
    """
    debug(f"开始获取 {period} 行业资金流向数据...")
    
    try:
        # 使用东方财富行业资金流向
        df = ak.stock_sector_fund_flow_rank(indicator=period, sector_type="行业资金流")
        
        if df is None or df.empty:
            error("API返回空数据")
            return None
        
        debug(f"获取到 {len(df)} 条数据")
        debug(f"列名: {list(df.columns)}")
        
        return df
        
    except Exception as e:
        error(f"获取数据失败: {type(e).__name__}: {str(e)}")
        
        # 常见错误处理
        err_str = str(e)
        if "Connection" in err_str or "connection" in err_str:
            error("网络连接失败，请检查网络或使用代理")
        elif "timeout" in err_str.lower():
            error("请求超时，东方财富服务器可能繁忙")
        elif "permission" in err_str.lower():
            error("权限被拒绝，可能需要登录或更换IP")
        
        return None


def process_data(df):
    """处理数据并返回标准格式"""
    if df is None:
        return None
    
    try:
        # 标准化列名
        df.columns = df.columns.str.strip()
        
        debug(f"处理数据中，当前列: {list(df.columns)}")
        
        result = []
        for idx, row in df.iterrows():
            try:
                sector_name = str(row.get("名称", ""))
                code = str(row.get("代码", ""))
                
                # 涨跌幅
                change_pct = row.get("涨跌幅", 0)
                if isinstance(change_pct, str):
                    change_pct = float(change_pct.replace("%", ""))
                change_pct = float(change_pct) if change_pct else 0
                
                # 最新价
                price = row.get("最新价", 0)
                if isinstance(price, str):
                    price = float(price.replace(",", ""))
                price = float(price) if price else 0
                
                # 主力净流入金额
                net_inflow = row.get("主力净流入-净额", 0)
                if isinstance(net_inflow, str):
                    net_inflow = float(net_inflow.replace("亿", "").replace("万", "").replace("元", "").replace(",", "")) * 100000000
                elif isinstance(net_inflow, (int, float)) and abs(net_inflow) < 1000:
                    # 如果数值较小，可能以亿为单位
                    net_inflow = float(net_inflow) * 100000000
                else:
                    net_inflow = float(net_inflow)
                
                # 净流入占比
                inflow_ratio = row.get("主力净流入-占成交额比例", 0)
                if isinstance(inflow_ratio, str):
                    inflow_ratio = float(inflow_ratio.replace("%", ""))
                inflow_ratio = float(inflow_ratio) if inflow_ratio else 0
                
                # 介入度
                involvement = abs(net_inflow) / 100000000
                
                result.append({
                    "序号": idx + 1,
                    "板块": sector_name,
                    "代码": code,
                    "最新": price,
                    "今日涨幅": change_pct,
                    "涨停家数": 0,  # 行业资金流数据中可能没有
                    "连续净流入天数": 0,  # 行业资金流数据中可能没有
                    "介入净额": net_inflow,
                    "介入度": f"{involvement:.2f}",
                    "当日占比": f"{inflow_ratio:.2f}",
                    "成分股": 30,  # 使用默认值
                    "净流入最大股": ""  # 使用默认值
                })
            except Exception as e:
                debug(f"处理第{idx}行数据失败: {e}")
                continue
        
        if not result:
            error("没有有效数据")
            return None
        
        # 按介入净额排序
        result.sort(key=lambda x: x.get("介入净额", 0), reverse=True)
        
        # 重新编号
        for i, item in enumerate(result):
            item["序号"] = i + 1
        
        return result
        
    except Exception as e:
        error(f"处理数据失败: {e}")
        return None


def get_mock_data():
    """获取模拟数据（备用）"""
    debug("返回模拟数据作为备用")
    
    sectors = [
        "半导体", "银行", "电力设备", "计算机应用", "饮料制造",
        "化学制品", "汽车整车", "医疗器械", "通信设备", "白色家电"
    ]
    
    import random
    random.seed()  # 使用当前时间作为随机种子
    
    return [
        {
            "序号": i + 1,
            "板块": name,
            "代码": f"H{100000 + i * 1000}",
            "最新": round(random.uniform(1000, 10000), 2),
            "今日涨幅": round(random.uniform(-5, 5), 2),
            "涨停家数": random.randint(0, 5),
            "连续净流入天数": random.randint(0, 10),
            "介入净额": round(random.uniform(-50, 500), 2) * 100000000,
            "介入度": f"{random.uniform(0, 100):.2f}",
            "当日占比": f"{random.uniform(0, 20):.2f}",
            "成分股": random.randint(10, 60),
            "净流入最大股": random.choice(["宁德时代", "比亚迪", "贵州茅台", "长江电力", ""])
        }
        for i, name in enumerate(sectors)
    ]


if __name__ == "__main__":
    # 参数映射: 前端参数 -> akshare参数
    period_map = {
        "day": "今日",
        "3day": "5日",  # akshare不支持3日，用5日近似
        "5day": "5日",
        "10day": "10日",
        "34day": "10日",  # akshare不支持34日，用10日近似
        "55day": "10日",  # akshare不支持55日，用10日近似
    }
    
    period = "今日"
    if len(sys.argv) > 1:
        period = period_map.get(sys.argv[1], "今日")
    
    debug(f"请求的时间维度: {sys.argv[1] if len(sys.argv) > 1 else '默认'} -> {period}")
    
    # 尝试获取真实数据
    df = get_industry_fund_flow(period)
    result = process_data(df)
    
    if result:
        debug(f"成功获取 {len(result)} 条真实数据")
        print(json.dumps({
            "success": True, 
            "data": result, 
            "period": period,
            "source": "akshare"
        }, ensure_ascii=False))
    else:
        debug("获取真实数据失败，尝试返回模拟数据")
        mock_data = get_mock_data()
        print(json.dumps({
            "success": True, 
            "data": mock_data, 
            "period": period,
            "source": "mock",
            "warning": "akshare获取失败，返回模拟数据"
        }, ensure_ascii=False))
