import akshare as ak
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

df = ak.stock_sector_fund_flow_rank(indicator='今日', sector_type='行业资金流')

print("所有行业名称:")
print(df['名称'].tolist())

print("\n国防军工相关数据:")
print(df[df['名称'].str.contains('国防')][['名称', '今日主力净流入-净额', '今日超大单净流入-净额', '今日大单净流入-净额']])

print("\n光学光电子相关数据:")
print(df[df['名称'].str.contains('光学')][['名称', '今日主力净流入-净额', '今日超大单净流入-净额', '今日大单净流入-净额']])

print("\n电子相关数据:")
print(df[df['名称'].str.contains('电子')][['名称', '今日主力净流入-净额', '今日超大单净流入-净额', '今日大单净流入-净额']])
