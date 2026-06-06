# GitHub Health Check

> Claude Code Skill — 输入 GitHub URL，AI 自主完成多维度分析，输出结构化健康度体检报告。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

---

## 这是什么

这是一个 Claude Code Skill。你在 Claude Code 中运行 `/github-health-check <url>`，它会：

1. 调用 GitHub API 拉取仓库的结构化数据（star、commit 频率、Issue 响应速度、README 完整度等）
2. Claude Code 基于数据生成一份**有判断、有证据**的健康度报告

不是把 GitHub 页面数据罗列一遍，而是**把原始数据转化为判断和行动建议**。

## 安装

```bash
git clone https://github.com/grtami/github-health-check.git
cd github-health-check
pip install -r requirements.txt
```

将 `SKILL.md` 复制到 Claude Code 项目的 `.claude/skills/github-health-check/` 目录中。

## 使用

在 Claude Code 中：

```
/github-health-check https://github.com/datawhalechina/hello-agents
```

## 报告包含

### 项目概览
- 这个仓库能提供什么服务、解决什么问题
- 怎么使用（具体上手步骤 + 入口形态）
- 用了能给你带来什么价值

### 健康度评估
- **综合评分**（0-100）
- **四个核心判断**：学习价值 / 复刻价值 / 生产依赖 / 简历改造
- **各维度评分**：活跃度、文档完整度、Issue 响应、社区健康
- **优势 + 不足 + 风险**（每条有具体数据支撑）

## 分析维度

| 维度 | 数据来源 | 指标 |
|------|----------|------|
| 基础信息 | GitHub REST API | stars, forks, language, license, topics |
| 维护活跃度 | Commits API | 月 commit 数、贡献者数、release 频率、活跃趋势 |
| Issue 响应 | Issues API | 响应时间、关闭率、僵尸 Issue |
| PR 质量 | Pulls API | 合并率、合并速度 |
| 文档完整度 | README 解析 | 章节结构、Quickstart/Examples/API Docs 有无 |
| 社区健康 | 多源综合 | 贡献者集中度、社区活跃度 |

## 技术栈

| 层 | 选型 |
|----|------|
| 数据获取 | GitHub REST API（httpx 异步） |
| 数据分析 | 纯 Python 确定性代码（不做 AI 判断） |
| 报告生成 | Claude Code（基于数据做判断和表达） |

**为什么不调 LLM API？** 因为 Claude Code 本身就是 LLM。数据拉取用代码（可复现），判断和报告用 Claude Code（更聪明、可追问、不需要额外付费）。

## 环境变量

| 变量 | 说明 | 必填 |
|------|------|------|
| `GITHUB_TOKEN` | GitHub Personal Access Token（`public_repo` 权限） | 推荐 |

不填 Token 也能用，但 API 限额只有 60 次/小时（填了是 5000 次/小时）。

## 项目结构

```
github-health-check/
├── SKILL.md              # Claude Code skill 定义
├── fetch.py              # 数据拉取脚本（输入 URL → 输出 JSON）
├── tools/
│   ├── github_client.py  # GitHub API 异步客户端
│   ├── repo_analyzer.py  # URL 解析 + 元数据提取
│   ├── readme_analyzer.py    # README 结构分析（章节提取 + 完整度评分）
│   ├── activity_analyzer.py  # 活跃度分析（趋势判断 + 评分）
│   ├── issue_pr_analyzer.py  # Issue/PR 分析（响应时间 + 合并率）
│   ├── config.py             # 环境变量配置
│   └── models.py             # 数据结构定义（dataclass）
└── requirements.txt      # 仅依赖 httpx
```

## License

MIT
