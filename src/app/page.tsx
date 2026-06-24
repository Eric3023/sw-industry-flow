"use client";

import { useState, useEffect, useCallback } from "react";
import { ChevronDown, ChevronUp, Calendar, RefreshCw, TrendingUp, TrendingDown } from "lucide-react";

interface IndustryData {
  序号: number;
  板块: string;
  代码: string;
  最新: number;
  今日涨幅: number;
  涨停家数: number;
  连续净流入天数: number;
  介入净额: number;
  介入度: number | string;
  当日占比: number | string;
  成分股: number;
  净流入最大股: string;
}

type SortField = keyof IndustryData;
type SortDirection = "asc" | "desc";

const periodOptions = [
  { label: "当日", value: "day" },
  { label: "3日合计", value: "3day" },
  { label: "5日合计", value: "5day" },
  { label: "10日合计", value: "10day" },
  { label: "34日合计", value: "34day" },
  { label: "55日合计", value: "55day" },
];

export default function SWIndustryPage() {
  const [data, setData] = useState<IndustryData[]>([]);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState("day");
  const [date, setDate] = useState(() => {
    const now = new Date();
    return now.toISOString().split("T")[0];
  });
  const [sortField, setSortField] = useState<SortField>("介入净额");
  const [sortDirection, setSortDirection] = useState<SortDirection>("desc");
  const [isFallback, setIsFallback] = useState(false);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ period });
      const response = await fetch(`/api/sw-industry?${params.toString()}`);
      const result = await response.json();
      if (result.success && result.data) {
        setData(result.data);
        setIsFallback(result.fallback || false);
      } else {
        console.error("获取数据失败:", result.error);
      }
    } catch (error) {
      console.error("请求失败:", error);
    } finally {
      setLoading(false);
    }
  }, [period]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortDirection("desc");
    }
  };

  const sortedData = [...data].sort((a, b) => {
    const aVal = a[sortField];
    const bVal = b[sortField];
    const modifier = sortDirection === "asc" ? 1 : -1;

    if (typeof aVal === "number" && typeof bVal === "number") {
      return (aVal - bVal) * modifier;
    }
    return String(aVal).localeCompare(String(bVal)) * modifier;
  });

  const formatAmount = (value: number) => {
    if (Math.abs(value) >= 100000000) {
      return `${(value / 100000000).toFixed(2)}亿`;
    }
    if (Math.abs(value) >= 10000) {
      return `${(value / 10000).toFixed(2)}万`;
    }
    return value.toFixed(2);
  };

  const formatPercent = (value: number | string) => {
    const num = typeof value === "string" ? parseFloat(value) : value;
    return `${num.toFixed(2)}%`;
  };

  const SortIcon = ({ field }: { field: SortField }) => {
    if (sortField !== field) {
      return <ChevronDown className="h-4 w-4 text-gray-400" />;
    }
    return sortDirection === "asc" ? (
      <ChevronUp className="h-4 w-4 text-blue-600" />
    ) : (
      <ChevronDown className="h-4 w-4 text-blue-600" />
    );
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* 顶部标题栏 */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <h1 className="text-xl font-bold text-gray-900">申万二级行业资金流向</h1>
          <p className="text-sm text-gray-500 mt-1">
            {isFallback && (
              <span className="inline-flex items-center text-amber-600 bg-amber-50 px-2 py-0.5 rounded text-xs mr-2">
                当前为演示数据
              </span>
            )}
            数据更新时间: {new Date().toLocaleString("zh-CN")}
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        {/* 筛选工具栏 */}
        <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            {/* 时间维度选择 */}
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">时间维度:</span>
              <div className="flex bg-gray-100 rounded-lg p-1">
                {periodOptions.map((option) => (
                  <button
                    key={option.value}
                    onClick={() => setPeriod(option.value)}
                    className={`px-4 py-1.5 text-sm rounded-md transition-all ${
                      period === option.value
                        ? "bg-red-600 text-white shadow-sm"
                        : "text-gray-600 hover:bg-gray-200"
                    }`}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
            </div>

            {/* 日期选择 */}
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <label className="text-sm text-gray-600">日期:</label>
                <div className="relative">
                  <input
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                    className="pl-3 pr-10 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <Calendar className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
                </div>
              </div>

              {/* 刷新按钮 */}
              <button
                onClick={fetchData}
                disabled={loading}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 transition-colors"
              >
                <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
                刷新
              </button>
            </div>
          </div>
        </div>

        {/* 数据表格 */}
        <div className="bg-white rounded-lg shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-gray-50 border-b border-gray-200">
                  <th
                    className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("序号")}
                  >
                    <div className="flex items-center gap-1">
                      序号 <SortIcon field="序号" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100 min-w-[180px]"
                    onClick={() => handleSort("板块")}
                  >
                    <div className="flex items-center gap-1">
                      板块 <SortIcon field="板块" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("最新")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      最新价 <SortIcon field="最新" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("今日涨幅")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      今日涨幅 <SortIcon field="今日涨幅" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("涨停家数")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      涨停家数 <SortIcon field="涨停家数" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("连续净流入天数")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      连续净流入天数 <SortIcon field="连续净流入天数" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-blue-600 uppercase tracking-wider cursor-pointer hover:bg-blue-50"
                    onClick={() => handleSort("介入净额")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      介入净额 <SortIcon field="介入净额" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("介入度")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      介入度 <SortIcon field="介入度" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("当日占比")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      当日占比 <SortIcon field="当日占比" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("成分股")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      成分股 <SortIcon field="成分股" />
                    </div>
                  </th>
                  <th
                    className="px-4 py-3 text-center text-xs font-semibold text-gray-600 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort("净流入最大股")}
                  >
                    <div className="flex items-center justify-center gap-1">
                      净流入最大股 <SortIcon field="净流入最大股" />
                    </div>
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {loading ? (
                  <tr>
                    <td colSpan={11} className="px-4 py-12 text-center text-gray-500">
                      <div className="flex items-center justify-center gap-2">
                        <RefreshCw className="h-5 w-5 animate-spin" />
                        加载中...
                      </div>
                    </td>
                  </tr>
                ) : sortedData.length === 0 ? (
                  <tr>
                    <td colSpan={11} className="px-4 py-12 text-center text-gray-500">
                      暂无数据
                    </td>
                  </tr>
                ) : (
                  sortedData.map((item, idx) => (
                    <tr
                      key={`${item.代码}-${idx}`}
                      className="hover:bg-gray-50 transition-colors"
                    >
                      <td className="px-4 py-3 text-sm text-gray-900">{item.序号}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium text-gray-900">{item.板块}</span>
                          <span className="text-xs text-blue-600 bg-blue-50 px-1.5 py-0.5 rounded">
                            {item.代码}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-900">
                        {item.最新 ? item.最新.toLocaleString() : "-"}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <div className="flex items-center justify-center gap-1">
                          {item.今日涨幅 > 0 ? (
                            <TrendingUp className="h-4 w-4 text-red-600" />
                          ) : item.今日涨幅 < 0 ? (
                            <TrendingDown className="h-4 w-4 text-green-600" />
                          ) : null}
                          <span
                            className={`text-sm font-medium ${
                              item.今日涨幅 > 0
                                ? "text-red-600"
                                : item.今日涨幅 < 0
                                  ? "text-green-600"
                                  : "text-gray-900"
                            }`}
                          >
                            {item.今日涨幅 > 0 ? "+" : ""}
                            {item.今日涨幅.toFixed(2)}%
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        {item.涨停家数 > 0 ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded bg-red-100 text-red-700 font-medium">
                            {item.涨停家数}
                          </span>
                        ) : (
                          <span className="text-gray-400">0</span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        {item.连续净流入天数 > 0 ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded bg-green-100 text-green-700">
                            {item.连续净流入天数}天
                          </span>
                        ) : item.连续净流入天数 < 0 ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded bg-red-100 text-red-700">
                            {Math.abs(item.连续净流入天数)}天
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className="text-sm font-semibold text-red-600">
                          {formatAmount(item.介入净额)}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        {formatPercent(item.介入度)}
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        {formatPercent(item.当日占比)}
                      </td>
                      <td className="px-4 py-3 text-center text-sm text-gray-700">
                        成分股列表({item.成分股})
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className="text-sm font-medium text-blue-600 hover:text-blue-800 cursor-pointer">
                          {item.净流入最大股}
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* 底部说明 */}
        <div className="mt-6 text-xs text-gray-500 text-center">
          <p>数据来源: akshare金融数据库 | 仅供技术演示，数据仅供参考</p>
        </div>
      </main>
    </div>
  );
}
