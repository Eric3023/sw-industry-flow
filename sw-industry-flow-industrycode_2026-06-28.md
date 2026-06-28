# 2026-06-28 申万行业代码显示

## 背景
用户反馈：板块名称后面有一个浅色线条，希望去掉，并在行业名称后添加行业代码（如 光学光电子（H270300））。

## 根因
1. 原 page.tsx 在板块名后用 `bg-blue-50` 蓝色小徽章显示 `item.代码`
2. akshare `stock_sector_fund_flow_rank` 返回的数据**没有代码字段**，所以 `item.代码` 一直是空字符串
3. 空字符串 + 蓝色背景 = 一条空的小蓝条（"浅色线条"）

## 修复

### 1. 数据侧 (`scripts/ak_get_sw_industry.py`)
新增 `get_sw_code_map()` 函数，从 akshare 的 `sw_index_second_info()` 拉取申万二级行业代码映射（数据列：`行业代码` + `行业名称`），join 进资金流数据：
```python
"代码": code_map.get(sector_name, ""),
```

代码格式：申万官方编码（`801084.SI` 光学光电子 / `801735.SI` 光伏设备 / `801741.SI` 航天装备Ⅱ 等）。
注：用户示例的 H270300 是东方财富/同花顺体系，跟 akshare 申万标准 `.SI` 格式不一致；先按 akshare 真实数据源走。

**覆盖率约一半**：`sw_index_second_info` 只包含 SW 二级行业的"主分类"，但 `stock_sector_fund_flow_rank` 还返回一些"衍生/三级"行业（如面板、航天装备Ⅲ、硅料硅片），这些映射不到 SW 二级代码 → 留空。

### 2. 渲染侧 (`src/app/page.tsx`)
板块单元格从双元素（名称 + 徽章）改为单一文本 span，代码以括号形式追加：
```tsx
<span className="text-sm font-medium text-gray-900">
  {item.板块}
  {item.代码 && (
    <span className="text-xs text-gray-500 font-normal ml-1.5">
      （{item.代码}）
    </span>
  )}
</span>
```

效果：
- 面板 → `面板`（无代码时不显示）
- 光学光电子 → `光学光电子（801084.SI）`
- 光伏设备 → `光伏设备（801735.SI）`

蓝色徽章移除，"浅色线条"消失。

## 验证
- API 调用 `/api/sw-industry?period=day` 返回正确结构：`{"代码": "801084.SI", ...}`
- HTTP 响应头 `Content-Type: application/json; charset=utf-8` 正常
- 页面 Hot Reload 已生效

## 待用户决定
代码格式是否需要从 `801084.SI` 转换为 H27XXXX（东方财富格式）？当前按 akshare 数据源原样输出，最准确。
