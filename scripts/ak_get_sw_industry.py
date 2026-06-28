#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取申万一级行业资金流向数据
使用 akshare 获取真实数据，按一级行业聚合二级行业数据

使用方法:
    python3 ak_get_sw_industry.py [period]

支持的 period:
    day / 5day / 10day
"""

import json
import sys
import datetime

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

import akshare as ak


def debug(msg):
    print(f"[DEBUG] {msg}", file=sys.stderr)


def error(msg):
    print(f"[ERROR] {msg}", file=sys.stderr)


debug(f"akshare 导入成功")


VALID_PERIODS = ["day", "5day", "10day"]
INDICATOR_MAP = {
    "day": "今日",
    "5day": "5日",
    "10day": "10日",
}

LEVEL1_CODE_MAP: dict[str, str] = {
    "农林牧渔": "H110000",
    "基础化工": "H220000",
    "钢铁": "H230000",
    "有色金属": "H240000",
    "电子": "H270000",
    "汽车": "H280000",
    "家用电器": "H330000",
    "食品饮料": "H340000",
    "纺织服饰": "H350000",
    "轻工制造": "H360000",
    "医药生物": "H370000",
    "公用事业": "H410000",
    "交通运输": "H420000",
    "房地产": "H430000",
    "商贸零售": "H450000",
    "社会服务": "H460000",
    "银行": "H480000",
    "非银金融": "H490000",
    "综合": "H510000",
    "建筑材料": "H610000",
    "建筑装饰": "H620000",
    "电力设备": "H630000",
    "机械设备": "H640000",
    "国防军工": "H650000",
    "计算机": "H710000",
    "传媒": "H720000",
    "通信": "H730000",
    "煤炭": "H210100",
    "石油石化": "H210200",
    "环保": "H410100",
    "美容护理": "H350100",
}


def get_sw_industry_hierarchy():
    """
    获取申万二级→一级归属关系及行业代码
    返回: 
      (二级行业名→一级行业名 的dict, 
       一级行业信息dict,
       二级行业代码映射dict,
       二级行业成分股数量映射dict)
    """
    try:
        secondary_to_primary: dict[str, str] = {}
        primary_info: dict[str, dict] = {}
        secondary_code_map: dict[str, str] = {}
        secondary_count_map: dict[str, int] = {}

        df2 = ak.sw_index_second_info()
        for _, row in df2.iterrows():
            sec_name = str(row["行业名称"])
            pri_name = str(row["上级行业"])
            sec_code = str(row["行业代码"])
            sec_count = int(row["成份个数"])
            secondary_to_primary[sec_name] = pri_name
            secondary_count_map[sec_name] = sec_count
            
            pri_code_prefix = LEVEL1_CODE_MAP.get(pri_name, "")
            if pri_code_prefix:
                pri_code_num = pri_code_prefix[1:3]
                sec_code_suffix = sec_code[4:6]
                h_code = f"H{pri_code_num}{sec_code_suffix}00"
            else:
                h_code = ""
            secondary_code_map[sec_name] = h_code

        df1 = ak.sw_index_first_info()
        for _, row in df1.iterrows():
            pri_name = str(row["行业名称"])
            pri_count = int(row["成份个数"])
            code_xx = LEVEL1_CODE_MAP.get(pri_name, "")
            primary_info[pri_name] = {
                "code": code_xx,
                "count": pri_count,
            }

        debug(f"获取到 {len(secondary_to_primary)} 个二级行业, {len(primary_info)} 个一级行业")
        return secondary_to_primary, primary_info, secondary_code_map, secondary_count_map

    except Exception as e:
        error(f"获取行业层级关系失败: {e}")
        return {}, {}, {}, {}


def get_stock_sw_industry_map():
    """
    获取个股→申万行业映射关系
    返回: stock_code -> (一级行业名, 二级行业名)
    """
    stock_industry_map: dict[str, tuple[str, str]] = {}
    
    try:
        df = ak.stock_industry_clf_hist_sw()
        for _, row in df.iterrows():
            stock_code = str(row.get("证券代码", ""))
            if not stock_code:
                continue
            level1 = str(row.get("行业名称一级", ""))
            level2 = str(row.get("行业名称二级", ""))
            if level1 and level2:
                stock_industry_map[stock_code] = (level1, level2)
        
        debug(f"成功获取 {len(stock_industry_map)} 只股票的申万行业分类")
    except Exception as e:
        error(f"获取申万行业分类失败: {e}")
    
    return stock_industry_map


def get_industry_fund_flow(indicator: str):
    """
    使用 akshare 获取行业资金流向数据
    """
    debug(f"开始获取 [{indicator}] 行业资金流向数据...")

    try:
        df = ak.stock_sector_fund_flow_rank(
            indicator=indicator, sector_type="行业资金流"
        )
        if df is None or df.empty:
            error("获取行业资金流向数据为空")
            return None
        debug(f"成功获取 {len(df)} 条资金流向数据")
        return df
    except Exception as e:
        error(f"获取数据失败: {type(e).__name__}: {str(e)}")
        return None


def get_zt_count_by_industry(secondary_to_primary: dict):
    """
    获取各行业涨停家数
    """
    zt_count: dict[str, int] = {}
    try:
        today = datetime.datetime.now().strftime("%Y%m%d")
        df = ak.stock_zt_pool_em(date=today)
        if df is None or df.empty:
            debug("今日无涨停数据")
            return zt_count

        for _, row in df.iterrows():
            industry_name = str(row.get("所属行业", ""))
            if not industry_name:
                continue

            matched_sec_name = None

            if industry_name in secondary_to_primary:
                matched_sec_name = industry_name
            else:
                for sec_name in secondary_to_primary.keys():
                    if industry_name in sec_name or sec_name in industry_name:
                        matched_sec_name = sec_name
                        break

            if matched_sec_name:
                zt_count[matched_sec_name] = zt_count.get(matched_sec_name, 0) + 1

    except Exception as e:
        debug(f"获取涨停数据失败: {e}")

    return zt_count


def process_data(df, indicator: str, secondary_to_primary: dict, primary_info: dict, secondary_code_map: dict = {}, secondary_count_map: dict = {}, zt_count: dict = {}):
    """
    将行业资金流数据处理为树形结构
    """
    if df is None:
        return None

    prefix = indicator

    KEEP_SECONDARY_INDUSTRIES = {"电子", "非银金融"}

    primary_data: dict[str, dict] = {}
    secondary_details: dict[str, list] = {}

    pri_names = set(primary_info.keys())

    for idx, row in df.iterrows():
        try:
            name = str(row.get("名称", ""))
            if not name:
                continue

            if name in pri_names:
                code_xx = primary_info.get(name, {}).get("code", "")
                stock_count = primary_info.get(name, {}).get("count", 0)

                change_pct_col = f"{prefix}涨跌幅"
                change_pct = row.get(change_pct_col, 0)
                if isinstance(change_pct, str):
                    change_pct = float(change_pct.replace("%", "").replace("--", "0"))
                change_pct = float(change_pct) if change_pct else 0

                net_inflow_col = f"{prefix}主力净流入-净额"
                net_inflow = row.get(net_inflow_col, 0)
                if isinstance(net_inflow, str):
                    net_inflow = float(
                        net_inflow.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                net_inflow = float(net_inflow) if net_inflow else 0

                super_large_col = f"{prefix}超大单净流入-净额"
                super_large = row.get(super_large_col, 0)
                if isinstance(super_large, str):
                    super_large = float(
                        super_large.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                super_large = float(super_large) if super_large else 0

                large_col = f"{prefix}大单净流入-净额"
                large = row.get(large_col, 0)
                if isinstance(large, str):
                    large = float(
                        large.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                large = float(large) if large else 0

                combined_inflow = super_large + large

                if abs(combined_inflow) > abs(net_inflow) * 1.5:
                    final_inflow = combined_inflow
                else:
                    final_inflow = net_inflow

                involvement = abs(final_inflow) / 100000000

                top_stock_col = f"{prefix}主力净流入最大股"
                top_stock = str(row.get(top_stock_col, ""))

                primary_data[name] = {
                    "行业名称": name,
                    "代码": code_xx,
                    "成份个数": stock_count,
                    "今日涨幅": change_pct,
                    "介入净额": final_inflow,
                    "介入度": involvement,
                    "净流入最大股": top_stock,
                }
            else:
                pri_name = secondary_to_primary.get(name, None)
                if pri_name is None:
                    continue

                sec_code = secondary_code_map.get(name, "")
                sec_count = secondary_count_map.get(name, 0)

                change_pct_col = f"{prefix}涨跌幅"
                change_pct = row.get(change_pct_col, 0)
                if isinstance(change_pct, str):
                    change_pct = float(change_pct.replace("%", "").replace("--", "0"))
                change_pct = float(change_pct) if change_pct else 0

                net_inflow_col = f"{prefix}主力净流入-净额"
                net_inflow = row.get(net_inflow_col, 0)
                if isinstance(net_inflow, str):
                    net_inflow = float(
                        net_inflow.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                net_inflow = float(net_inflow) if net_inflow else 0

                super_large_col = f"{prefix}超大单净流入-净额"
                super_large = row.get(super_large_col, 0)
                if isinstance(super_large, str):
                    super_large = float(
                        super_large.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                super_large = float(super_large) if super_large else 0

                large_col = f"{prefix}大单净流入-净额"
                large = row.get(large_col, 0)
                if isinstance(large, str):
                    large = float(
                        large.replace("亿", "00000000")
                        .replace("万", "0000")
                        .replace("元", "")
                        .replace(",", "")
                    )
                large = float(large) if large else 0

                combined_inflow = super_large + large

                if abs(combined_inflow) > abs(net_inflow) * 1.5:
                    final_inflow = combined_inflow
                else:
                    final_inflow = net_inflow

                involvement = abs(final_inflow) / 100000000

                top_stock_col = f"{prefix}主力净流入最大股"
                top_stock = str(row.get(top_stock_col, ""))

                sec_detail = {
                    "板块": name,
                    "代码": sec_code,
                    "最新": 0,
                    "今日涨幅": change_pct,
                    "涨停家数": zt_count.get(name, 0),
                    "介入净额": round(final_inflow, 2),
                    "介入度": f"{involvement:.2f}",
                    "当日占比": "0.00",
                    "成分股": sec_count,
                    "净流入最大股": top_stock,
                }

                if pri_name not in secondary_details:
                    secondary_details[pri_name] = []
                secondary_details[pri_name].append(sec_detail)

        except Exception as e:
            debug(f"处理第 {idx} 行数据失败: {e}")
            continue

    if not primary_data:
        error("没有有效数据")
        return None

    result = []
    for pri_name, data in primary_data.items():
        children = secondary_details.get(pri_name, [])
        children.sort(key=lambda x: x.get("介入净额", 0), reverse=True)

        if pri_name in KEEP_SECONDARY_INDUSTRIES:
            for child in children:
                result.append({
                    "序号": 0,
                    "板块": child["板块"],
                    "代码": child["代码"],
                    "最新": child["最新"],
                    "今日涨幅": round(child["今日涨幅"], 2),
                    "涨停家数": child["涨停家数"],
                    "介入净额": child["介入净额"],
                    "介入度": child["介入度"],
                    "当日占比": child["当日占比"],
                    "成分股": child["成分股"],
                    "净流入最大股": child["净流入最大股"],
                    "level": 2,
                    "parent": pri_name,
                })
        else:
            result.append({
                "序号": 0,
                "板块": data["行业名称"],
                "代码": data["代码"],
                "最新": 0,
                "今日涨幅": round(data["今日涨幅"], 2),
                "涨停家数": 0,
                "介入净额": round(data["介入净额"], 2),
                "介入度": f"{data['介入度']:.2f}",
                "当日占比": "0.00",
                "成分股": data["成份个数"],
                "净流入最大股": data["净流入最大股"],
                "level": 1,
                "parent": "",
                "children": children,
            })

    result.sort(key=lambda x: x.get("介入净额", 0), reverse=True)

    for i, item in enumerate(result):
        item["序号"] = i + 1

    return result


if __name__ == "__main__":
    period_param = sys.argv[1] if len(sys.argv) > 1 else "day"
    if period_param not in INDICATOR_MAP:
        error(f"不支持的 period: {period_param}，仅支持: {', '.join(VALID_PERIODS)}")
        print(json.dumps({"success": False, "error": f"不支持的 period: {period_param}"}))
        sys.exit(1)
    indicator = INDICATOR_MAP[period_param]

    debug(f"请求参数: {period_param} -> akshare indicator: {indicator}")

    import ssl as _ssl
    original_ssl_context = None
    try:
        original_ssl_context = _ssl._create_default_https_context
        _ssl._create_default_https_context = _ssl._create_unverified_context
    except AttributeError:
        pass

    try:
        secondary_to_primary, primary_info, secondary_code_map, secondary_count_map = get_sw_industry_hierarchy()

        df = get_industry_fund_flow(indicator)

        zt_count = get_zt_count_by_industry(secondary_to_primary)

        result = process_data(df, indicator, secondary_to_primary, primary_info, secondary_code_map, secondary_count_map, zt_count)

        if result:
            print(json.dumps({
                "success": True,
                "data": result,
                "period": period_param,
                "source": "akshare",
            }, ensure_ascii=False))
        else:
            error("获取数据失败")
            print(json.dumps({
                "success": False,
                "error": f"获取 [{indicator}] 行业资金流向数据失败",
                "source": "akshare",
            }, ensure_ascii=False))
    finally:
        if original_ssl_context is not None:
            try:
                _ssl._create_default_https_context = original_ssl_context
            except Exception:
                pass
