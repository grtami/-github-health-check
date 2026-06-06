# GitHub Health Check

Claude Code skill — 评估 GitHub 仓库的健康度。

输入 GitHub URL，输出包含活跃度、文档完整度、Issue 响应、社区健康度的综合报告。

## 安装

```bash
git clone https://github.com/grtami/github-health-check.git
cd github-health-check
pip install -r requirements.txt
```

将 `SKILL.md` 放入 Claude Code 的 `.claude/skills/github-health-check/` 目录中。

## 使用

在 Claude Code 中输入：

```
/github-health-check https://github.com/owner/repo
```

## 环境变量

| 变量 | 说明 | 必填 |
|------|------|------|
| `GITHUB_TOKEN` | GitHub Personal Access Token | 推荐（提高 API 限额） |
