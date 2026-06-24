import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";

export async function GET(
  request: NextRequest
): Promise<NextResponse> {
  const searchParams = request.nextUrl.searchParams;
  const periodParam = searchParams.get("period") || "day";

  // 转换参数: day -> 日, 3day -> 3日, etc.
  const periodMap: Record<string, string> = {
    day: "日",
    "3day": "3日",
    "5day": "5日",
    "10day": "10日",
    "34day": "34日",
    "55day": "55日",
  };
  const period = periodMap[periodParam] || "日";

  return new Promise<NextResponse>((resolve) => {
    const scriptPath = path.join(process.cwd(), "scripts", "get_sw_industry.py");
    const pythonProcess = spawn("python3", [scriptPath, period], {
      cwd: process.cwd(),
    });

    let stdout = "";
    let stderr = "";

    pythonProcess.stdout.on("data", (data) => {
      stdout += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      stderr += data.toString();
    });

    pythonProcess.on("close", (code) => {
      if (code === 0 && stdout) {
        try {
          const result = JSON.parse(stdout);
          resolve(NextResponse.json(result));
        } catch {
          resolve(NextResponse.json({ error: "数据解析失败", details: stdout }));
        }
      } else {
        // 如果akshare获取失败，返回模拟数据
        const mockData = generateMockData();
        resolve(NextResponse.json({ success: true, data: mockData, period, fallback: true }));
      }
    });

    // 超时处理
    setTimeout(() => {
      pythonProcess.kill();
      const mockData = generateMockData();
      resolve(NextResponse.json({ success: true, data: mockData, period, fallback: true }));
    }, 30000);
  });
}

function generateMockData() {
  const sectors = [
    { name: "半导体", code: "H270100" },
    { name: "银行", code: "H620100" },
    { name: "电力设备", code: "H050100" },
    { name: "计算机应用", code: "H260100" },
    { name: "饮料制造", code: "H110200" },
    { name: "化学制品", code: "H030100" },
    { name: "汽车整车", code: "H020100" },
    { name: "医疗器械", code: "H410100" },
    { name: "通信设备", code: "H250100" },
    { name: "白色家电", code: "H050300" },
    { name: "电子制造", code: "H270200" },
    { name: "专用设备", code: "H050700" },
    { name: "通用设备", code: "H050600" },
    { name: "化学制药", code: "H030500" },
    { name: "建筑装饰", code: "H600100" },
  ];

  // 净流入最大股的候选列表
  const topStocks = [
    "长江电力", "中国平安", "招商银行", "贵州茅台", "宁德时代",
    "比亚迪", "紫金矿业", "恒瑞医药", "海康威视", "美的集团",
    "隆基绿能", "中国中免", "迈瑞医疗", "立讯精密", "中芯国际"
  ];

  return sectors.map((sector, index) => {
    const change = (Math.random() * 10 - 3).toFixed(2);
    const price = (Math.random() * 10000 + 1000).toFixed(2);
    const netInflow = Math.random() * 500 - 100;
    const ratio = Math.random() * 15;
    const stockCount = Math.floor(Math.random() * 50) + 10; // 成分股数量10-60

    return {
      序号: index + 1,
      板块: sector.name,
      代码: sector.code,
      最新: parseFloat(price),
      今日涨幅: parseFloat(change),
      涨停家数: Math.floor(Math.random() * 5),
      连续净流入天数: Math.floor(Math.random() * 10),
      介入净额: netInflow * 100000000,
      介入度: (Math.abs(netInflow) * 10).toFixed(2),
      当日占比: ratio.toFixed(2),
      成分股: stockCount,
      净流入最大股: topStocks[Math.floor(Math.random() * topStocks.length)],
    };
  });
}
