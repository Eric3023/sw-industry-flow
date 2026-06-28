import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";

const JSON_HEADERS = { "Content-Type": "application/json; charset=utf-8" };
const jsonResponse = (data: unknown, init?: ResponseInit) =>
  NextResponse.json(data, { ...init, headers: { ...JSON_HEADERS, ...(init?.headers || {}) } });

export async function GET(request: NextRequest): Promise<NextResponse> {
  const searchParams = request.nextUrl.searchParams;
  const periodParam = searchParams.get("period") || "day";

  return new Promise<NextResponse>((resolve) => {
    // 使用 akshare 脚本获取行业资金流向数据
    const scriptName = "ak_get_sw_industry.py";
    const scriptPath = path.join(process.cwd(), "scripts", scriptName);

    console.log(`[Server] 调用 Python 脚本: ${scriptPath} period=${periodParam}`);

    // 强制 Python 输出 UTF-8，并把 stdout/stderr 收集成 Buffer 再手动按 UTF-8 解码
    // 避免 Windows 下 spawn 默认按系统代码页（GBK/CP936）解码导致乱码
    const pythonProcess = spawn("python", [scriptPath, periodParam], {
      cwd: process.cwd(),
      env: { ...process.env, PYTHONIOENCODING: "utf-8", PYTHONUTF8: "1" },
    });

    const stdoutChunks: Buffer[] = [];
    const stderrChunks: Buffer[] = [];

    pythonProcess.stdout.on("data", (data: Buffer) => {
      stdoutChunks.push(data);
    });

    pythonProcess.stderr.on("data", (data: Buffer) => {
      stderrChunks.push(data);
    });

    pythonProcess.on("close", (code) => {
      const stdout = Buffer.concat(stdoutChunks).toString("utf-8");
      const stderr = Buffer.concat(stderrChunks).toString("utf-8");
      if (code === 0 && stdout) {
        try {
          const result = JSON.parse(stdout);
          if (result.success === false) {
            resolve(
              jsonResponse(
                { error: "Python 脚本逻辑执行失败", details: result.error },
                { status: 500 }
              )
            );
          } else {
            resolve(jsonResponse(result));
          }
        } catch {
          resolve(
            jsonResponse(
              { error: "数据解析失败", details: stdout.substring(0, 200) },
              { status: 500 }
            )
          );
        }
      } else {
        console.error(`[Server] Python 脚本异常退出 (Code: ${code})`);
        console.error(`[Server] Stderr: ${stderr}`);

        resolve(
          jsonResponse(
            {
              error: "Python 脚本执行异常",
              details: stderr.substring(0, 500),
            },
            { status: 500 }
          )
        );
      }
    });

    // 超时处理 (30秒)
    setTimeout(() => {
      if (!pythonProcess.killed) {
        pythonProcess.kill();
        resolve(
          jsonResponse(
            { error: "获取数据超时 (30s)", details: "Python 脚本运行时间过长" },
            { status: 504 }
          )
        );
      }
    }, 30000);
  });
}
