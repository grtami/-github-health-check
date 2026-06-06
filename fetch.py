"""
GitHub 仓库健康度数据拉取脚本。
用法: python fetch.py <github-url>
输出: 结构化 JSON（所有指标，不含判断）
"""

import asyncio
import json
import sys
import os

# 确保 UTF-8 输出
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from tools.github_client import github
from tools.repo_analyzer import parse_repo_url, extract_metadata
from tools.readme_analyzer import analyze_readme
from tools.activity_analyzer import analyze_activity
from tools.issue_pr_analyzer import analyze_issues, analyze_prs


async def fetch(url: str) -> dict:
    """拉取仓库全部数据，返回结构化 JSON。"""
    owner, name = parse_repo_url(url)

    repo_data = await github.get_repo(owner, name)
    if not repo_data:
        print(json.dumps({"error": f"仓库不存在: {owner}/{name}"}, ensure_ascii=False))
        sys.exit(1)

    meta = extract_metadata(repo_data)

    readme_text, commits, releases, contributors, issues_data, prs_data = await asyncio.gather(
        github.get_readme(owner, name),
        github.get_commits(owner, name, max_pages=2),
        github.get_releases(owner, name, max_pages=1),
        github.get_contributors(owner, name, max_pages=1),
        github.get_issues(owner, name, state="all", max_pages=1),
        github.get_pulls(owner, name, state="all", max_pages=1),
    )

    readme_analysis = analyze_readme(readme_text)
    activity = analyze_activity(repo_data, commits, releases, contributors)
    issues = analyze_issues(issues_data)
    prs = analyze_prs(prs_data)

    contributors_count = activity.total_contributors
    active_contributors = activity.active_contributors_last_month
    concentration = 0.0
    if contributors_count > 0 and active_contributors > 0:
        diversity = min(active_contributors / contributors_count, 1.0)
        concentration = round(1.0 - diversity, 2)

    community_health = "unknown"
    if contributors_count >= 10 and active_contributors >= 5:
        community_health = "healthy"
    elif contributors_count >= 3 and active_contributors >= 2:
        community_health = "moderate"
    elif active_contributors <= 1:
        community_health = "one_person_show"
    else:
        community_health = "at_risk"

    return {
        "repo": {
            "full_name": meta.full_name,
            "description": meta.description,
            "stars": meta.stars,
            "forks": meta.forks,
            "open_issues_count": meta.open_issues_count,
            "language": meta.language,
            "license": meta.license,
            "topics": meta.topics,
            "homepage": meta.homepage,
            "created_at": meta.created_at,
            "updated_at": meta.updated_at,
            "pushed_at": meta.pushed_at,
            "html_url": meta.html_url,
        },
        "readme": {
            "exists": readme_analysis.exists,
            "file_size_bytes": readme_analysis.file_size_bytes,
            "sections": readme_analysis.sections,
            "has_quickstart": readme_analysis.has_quickstart,
            "has_installation": readme_analysis.has_installation,
            "has_examples": readme_analysis.has_examples,
            "has_api_docs": readme_analysis.has_api_docs,
            "has_contributing": readme_analysis.has_contributing,
            "has_license_section": readme_analysis.has_license_section,
            "has_toc": readme_analysis.has_toc,
            "has_badges": readme_analysis.has_badges,
            "completeness_score": readme_analysis.completeness_score,
            "assessment": readme_analysis.assessment,
            "text_preview": (readme_text or "")[:5000],
        },
        "activity": {
            "last_commit_date": activity.last_commit_date,
            "last_release_date": activity.last_release_date,
            "repo_age_days": activity.repo_age_days,
            "commits_last_month": activity.commits_last_month,
            "commits_last_3_months": activity.commits_last_3_months,
            "commits_last_6_months": activity.commits_last_6_months,
            "total_contributors": activity.total_contributors,
            "active_contributors_last_month": activity.active_contributors_last_month,
            "total_releases": activity.total_releases,
            "releases_last_year": activity.releases_last_year,
            "activity_trend": activity.activity_trend,
            "activity_score": activity.activity_score,
        },
        "issues": {
            "open_issues": issues.open_issues,
            "closed_issues": issues.closed_issues,
            "total_issues": issues.total_issues,
            "avg_first_response_hours": issues.avg_first_response_hours,
            "median_first_response_hours": issues.median_first_response_hours,
            "avg_close_time_hours": issues.avg_close_time_hours,
            "issue_close_rate": issues.issue_close_rate,
            "stale_issues_count": issues.stale_issues_count,
            "issues_with_no_response": issues.issues_with_no_response,
            "issues_opened_last_month": issues.issues_opened_last_month,
            "issues_closed_last_month": issues.issues_closed_last_month,
            "score": issues.score,
        },
        "prs": {
            "open_prs": prs.open_prs,
            "closed_prs": prs.closed_prs,
            "merged_prs": prs.merged_prs,
            "total_prs": prs.total_prs,
            "avg_merge_time_hours": prs.avg_merge_time_hours,
            "median_merge_time_hours": prs.median_merge_time_hours,
            "pr_merge_rate": prs.pr_merge_rate,
            "prs_opened_last_month": prs.prs_opened_last_month,
            "prs_merged_last_month": prs.prs_merged_last_month,
            "score": prs.score,
        },
        "community": {
            "contributor_concentration": concentration,
            "community_health": community_health,
        },
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "用法: python fetch.py <github-url>"}, ensure_ascii=False))
        sys.exit(1)

    result = asyncio.run(fetch(sys.argv[1]))
    print(json.dumps(result, ensure_ascii=False, indent=2))
