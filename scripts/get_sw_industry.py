#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取申万二级行业板块资金流向数据
使用akshare获取申万行业分类数据
"""

import json
import sys
from datetime import datetime, timedelta

try:
    import akshare as ak
except ImportError:
    print(json.dumps({"error": "akshare未安装，请运行: pip install akshare"}))
    sys.exit(1)


def format_number(num, is_amount=False):
    """格式化数字"""
    if num is None:
        return "-" if not is_amount else "0"
    if is_amount:
        if abs(num) >= 100000000:
            return f"{num/100000000:.2f}亿"
        elif abs(num) >= 10000:
            return f"{num/10000:.2f}万"
        else:
            return f"{num:.2f}"
    return num


def get_sw_industry_data(period="日", date=None):
    """
    获取申万行业数据
    
    Args:
        period: 日/3日/5日/10日等
        date: 日期，格式YYYYMMDD
    """
    try:
        # 获取申万二级行业列表 - 使用板块数据
        df = ak.sw_index_second_cons_sina(symbol="801010")
        
        # 获取行业板块资金流向数据
        # 使用申万行业资金流向
        try:
            # 日级数据
            if period == "日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="申万二级行业")
            elif period == "3日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="3日排行", sector_type="申万二级行业")
            elif period == "5日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="5日排行", sector_type="申万二级行业")
            elif period == "10日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="10日排行", sector_type="申万二级行业")
            elif period == "34日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="34日排行", sector_type="申万二级行业")
            elif period == "55日":
                df_flow = ak.stock_sector_fund_flow_rank(indicator="55日排行", sector_type="申万二级行业")
            else:
                df_flow = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="申万二级行业")
        except Exception as e:
            print(json.dumps({"error": f"获取资金流向数据失败: {str(e)}", "fallback": True}))
            sys.exit(1)
        
        # 处理数据
        if df_flow is None or df_flow.empty:
            print(json.dumps({"error": "暂无数据", "data": []}))
            sys.exit(1)
        
        # 标准化列名
        df_flow.columns = df_flow.columns.str.strip()
        
        # 构建返回数据
        result = []
        for idx, row in df_flow.iterrows():
            try:
                # 解析数据
                sector_name = str(row.get("名称", row.get("板块名称", "")))
                code = str(row.get("代码", row.get("板块代码", "")))
                
                # 尝试获取各种可能的列名
                change_pct = row.get("涨跌幅", row.get("今日涨幅", row.get("涨跌幅%", 0)))
                if isinstance(change_pct, str):
                    change_pct = float(change_pct.replace("%", ""))
                
                price = row.get("最新价", row.get("收盘价", 0))
                limit_up_count = row.get("涨停数", row.get("涨停家数", 0))
                net_inflow = row.get("净流入-净额", row.get("主力净流入-净额", 0))
                net_inflow_days = row.get("连续净流入天数", 0)
                inflow_ratio = row.get("净流入-占市值比例", row.get("主力净流入-占成交额比例", 0))
                
                # 处理金额格式
                if isinstance(net_inflow, str):
                    net_inflow = float(net_inflow.replace("亿", "").replace("万", "").replace("元", ""))
                
                # 计算介入度（简化处理）
                involvement = abs(net_inflow) / 100000000 * 10 if net_inflow else 0
                
                result.append({
                    "序号": idx + 1,
                    "板块": sector_name,
                    "代码": code,
                    "最新": price if price else 0,
                    "今日涨幅": change_pct if change_pct else 0,
                    "涨停家数": limit_up_count if limit_up_count else 0,
                    "连续净流入天数": net_inflow_days if net_inflow_days else 0,
                    "介入净额": net_inflow if net_inflow else 0,
                    "介入度": involvement if involvement else 0,
                    "当日占比": inflow_ratio if inflow_ratio else 0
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
    period = "日"
    if len(sys.argv) > 1:
        period = sys.argv[1]
    
    result = get_sw_industry_data(period)
    print(json.dumps({"success": True, "data": result, "period": period}, ensure_ascii=False))
