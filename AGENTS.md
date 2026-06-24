# AGENTS.md

## 项目概览

- **项目名称**: 申万二级行业资金流向
- **项目类型**: 金融数据展示网页
- **核心功能**: 展示申万二级行业板块的资金流向数据，包含价格、涨幅、主力资金介入情况
- **目标用户**: 金融分析师、投资者

## 技术栈

- **Framework**: Next.js 16 (App Router)
- **Language**: TypeScript 5
- **UI**: Tailwind CSS 4 + shadcn/ui
- **数据源**: akshare (Python金融数据库)

## 项目结构

```
/workspace/projects
├── scripts/
│   └── get_sw_industry.py      # Python数据获取脚本
├── src/
│   ├── app/
│   │   ├── api/sw-industry/   # API路由
│   │   │   └── route.ts       # 申万行业数据API
│   │   ├── page.tsx           # 主页面
│   │   └── layout.tsx         # 布局配置
│   └── components/ui/         # shadcn/ui组件库
└── .coze                       # 项目配置
```

## 构建和测试命令

```bash
# 开发环境
pnpm run dev

# 生产构建
pnpm run build

# 启动生产环境
pnpm run start
```

## API 接口

### GET /api/sw-industry

获取申万二级行业资金流向数据

**参数**:
- `period`: 时间维度 (day, 3day, 5day, 10day, 34day, 55day)

**返回**:
```json
{
  "success": true,
  "data": [
    {
      "序号": 1,
      "板块": "半导体",
      "代码": "H270100",
      "最新": 5065.58,
      "今日涨幅": -1.21,
      "涨停家数": 4,
      "连续净流入天数": 6,
      "介入净额": 912719046.23,
      "介入度": "91.27",
      "当日占比": "14.83"
    }
  ]
}
```

## 数据说明

| 字段 | 说明 |
|------|------|
| 板块 | 申万二级行业名称 |
| 代码 | 板块代码 |
| 最新 | 最新价格/点位 |
| 今日涨幅 | 当日涨跌幅百分比 |
| 涨停家数 | 涨停股票数量 |
| 连续净流入天数 | 连续净流入交易日数 |
| 介入净额 | 主力资金介入金额 |
| 介入度 | 资金介入程度指标 |
| 当日占比 | 占总成交额比例 |

## 注意事项

- 数据来源于akshare金融数据库
- 当akshare获取失败时，系统会自动返回演示数据
- API有30秒超时保护

## 本地运行指南

### 前置要求

- Node.js 18+ 
- Python 3.8+
- pnpm (推荐) 或 npm/yarn

### 安装步骤

```bash
# 1. 克隆项目
git clone <项目仓库地址>
cd projects

# 2. 安装前端依赖
pnpm install

# 3. 安装Python依赖 (用于获取金融数据)
pip install akshare pandas

# 4. 启动开发服务器
pnpm run dev
```

### 访问页面

开发服务器启动后，访问 http://localhost:5000

### 获取真实数据

确保网络通畅，akshare会自动从东方财富获取实时数据。如果网络受限，页面会显示模拟数据作为兜底。
