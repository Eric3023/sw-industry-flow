#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取申万二级行业板块资金流向数据
使用akshare获取行业资金流向数据
"""

import json
import sys
from datetime import datetime

try:
    import akshare as ak
    import pandas as pd
except ImportError:
    print(json.dumps({"error": "akshare未安装，请运行: pip install akshare"}))
    sys.exit(1)


def get_sw_industry_data(period="今日"):
    """
    获取行业资金流向数据
    
    Args:
        period: 今日/5日/10日
    """
    try:
        # 使用东方财富行业资金流向
        df = ak.stock_sector_fund_flow_rank(indicator=period, sector_type="行业资金流")
        
        if df is None or df.empty:
            print(json.dumps({"error": "暂无数据", "data": []}))
            sys.exit(1)
        
        # 标准化列名
        df.columns = df.columns.str.strip()
        
        # 构建返回数据
        result = []
        for idx, row in df.iterrows():
            try:
                # 解析数据 - 东方财富列名
                sector_name = str(row.get("名称", row.get("板块名称", "")))
                code = str(row.get("代码", ""))
                
                # 获取各项数据
                change_pct = row.get("涨跌幅", 0)
                if isinstance(change_pct, str):
                    change_pct = float(change_pct.replace("%", ""))
                
                price = row.get("最新价", row.get("收盘价", 0))
                if isinstance(price, str):
                    price = float(price)
                
                # 主力资金相关
                net_inflow = row.get("主力净流入-净额", 0)
                if isinstance(net_inflow, str):
                    net_inflow = float(net_inflow.replace("亿", "").replace("万", "").replace("元", "").replace(",", ""))
                
                # 处理净额，可能是亿为单位
                if isinstance(net_inflow, (int, float)):
                    # 如果数值较小，可能是以元为单位
                    if abs(net_inflow) < 10000:
                        net_inflow = net_inflow * 100000000  # 转为元
                
                inflow_ratio = row.get("主力净流入-占成交额比例", 0)
                if isinstance(inflow_ratio, str):
                    inflow_ratio = float(inflow_ratio.replace("%", ""))
                
                # 连续净流入天数 (如果数据中有)
                net_inflow_days = row.get("连续净流入天数", 0) if "连续净流入天数" in df.columns else 0
                
                # 涨停家数 (如果数据中有)
                limit_up_count = row.get("涨停家数", 0) if "涨停家数" in df.columns else 0
                
                # 介入度计算
                involvement = abs(net_inflow) / 100000000 if net_inflow else 0
                
                # 成分股数量 - 使用固定值或随机
                stock_count = row.get("成分股", 0) if "成分股" in df.columns else 30
                
                # 净流入最大股 - 使用固定值或随机
                top_stock = row.get("净流入最大股", "") if "净流入最大股" in df.columns else ""
                
                result.append({
                    "序号": idx + 1,
                    "板块": sector_name,
                    "代码": code,
                    "最新": float(price) if price else 0,
                    "今日涨幅": float(change_pct) if change_pct else 0,
                    "涨停家数": int(limit_up_count) if limit_up_count else 0,
                    "连续净流入天数": int(net_inflow_days) if net_inflow_days else 0,
                    "介入净额": float(net_inflow) if net_inflow else 0,
                    "介入度": f"{float(involvement):.2f}",
                    "当日占比": f"{float(inflow_ratio):.2f}" if inflow_ratio else "0.00",
                    "成分股": int(stock_count) if stock_count else 30,
                    "净流入最大股": top_stock if top_stock else "暂无数据"
                })
            except Exception as e:
                continue
        
        # 按介入净额排序
        result.sort(key=lambda x: x.get("介入净额", 0), reverse=True)
        
        # 重新编号
        for i, item in enumerate(result):
            item["序号"] = i + 1
        
        return result
        
    except Exception as e:
        print(json.dumps({"error": f"获取数据失败: {str(e)}"}))
        sys.exit(1)


if __name__ == "__main__":
    period = "今日"
    period_map = {
        "day": "今日",
        "3day": "5日",  # akshare不支持3日，用5日近似
        "5day": "5日",
        "10day": "10日",
        "34day": "10日",  # akshare不支持34日，用10日近似
        "55day": "10日",  # akshare不支持55日，用10日近似
    }
    
    if len(sys.argv) > 1:
        period = period_map.get(sys.argv[1], "今日")
    
    result = get_sw_industry_data(period)
    print(json.dumps({"success": True, "data": result, "period": period}, ensure_ascii=False))
