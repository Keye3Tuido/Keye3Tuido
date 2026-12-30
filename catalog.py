"""Build the public GitHub repository index."""
import json
import subprocess
from pathlib import Path
import re

OWNER = "Keye3Tuido"
INDEX = OWNER
SECTIONS = {
    "AI 与智能体": {
        "agent-workflow": "工作流与规范", "mcp": "MCP 服务",
        "agent-skills": "Agent Skills", "ai-agents": "智能体应用",
    },
    "开发工具": {"git-automation": "Git 自动化", "project-template": "工程模板"},
    "以撒的结合": {"isaac-research": "研究与参考", "isaac-mod": "以撒模组"},
    "游戏与互动项目": {
        "minesweeper": "扫雷系列", "function-chess": "函数棋系列", "online-game": "在线游戏",
    },
    "桌面应用": {
        "speech-recognition": "语音输入", "system-tools": "系统工具", "desktop-pet": "桌面娱乐",
    },
    "Web 与基础服务": {
        "file-tools": "文件工具", "data-storage": "数据存储", "redirect": "网络服务",
    },
    "知识与个人创作": {
        "math-experiment": "数学实验", "documentation": "技术文档", "study": "学习研究",
        "creative-writing": "创作", "personal": "个人资料",
    },
    "其他": {"": "待分类"},
}


def public_repos():
    pages = subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        f"users/{OWNER}/repos?type=owner&per_page=100&sort=full_name",
    ])
    return [repo for page in json.loads(pages) for repo in page]


def classify(topics):
    for category, labels in SECTIONS.items():
        for tag, label in labels.items():
            if tag in topics or not tag:
                return category, label


def collect(repos):
    groups = {}
    for repo in repos:
        if repo["visibility"] != "public" or repo["private"] or repo["name"].casefold() == INDEX.casefold():
            continue
        name = repo["name"]
        if repo["html_url"] != f"https://github.com/{OWNER}/{name}":
            raise ValueError("Unexpected owner or URL")
        category, label = classify(repo["topics"])
        key = "已归档" if repo["archived"] else category
        if repo["archived"]:
            label = f"{category} / {label}"
        groups.setdefault(key, {}).setdefault(label, set()).add(name)
    return groups


def render(repos):
    groups = collect(repos)
    order = [k for k in [*SECTIONS, "已归档"] if k in groups]
    counts = {k: sum(map(len, groups[k].values())) for k in order}
    total = sum(counts.values())
    if not total:
        raise ValueError("No public projects returned")
    home = f"https://github.com/{OWNER}/{INDEX}"
    archived = counts.get("已归档", 0)
    lines = ["## 公开项目", "",
             f"**{total}** 个仓库　·　**{total - archived}** 个未归档　·　**{archived}** 个已归档", ""]
    for category in order:
        folded = category == "已归档" or counts[category] > 12
        title = f"{category}　·　{counts[category]}"
        if folded:
            lines.extend(["<details>", f"<summary><strong>{title}</strong></summary>", ""])
        else:
            lines.extend([f"### {title}", ""])
        for label, names in sorted(groups[category].items()):
            links = []
            for name in sorted(names, key=str.casefold):
                mark = " `已归档`" if category == "已归档" else ""
                links.append(f"[{name}](https://github.com/{OWNER}/{name}){mark}")
            if len(links) > 5:
                lines.extend([f"**{label}**", ""])
                lines.extend(f"- {link}" for link in links)
            else:
                lines.append(f"- **{label}**　" + " · ".join(links))
        lines.append("")
        if folded:
            lines.extend(["</details>", ""])
    lines.extend(["---", "", "按 GitHub Topics 分类，每天北京时间 0、6、12、18 点同步公开仓库。", "",
                  f"[目录变更]({home}/commits/main/README.md) · [同步记录]({home}/actions/workflows/sync.yml)"
                  f" · [分类规则]({home}/blob/main/catalog.py)", ""])
    return "\n".join(lines)


def update(previous, current):
    pattern = rf"\[([a-zA-Z0-9_.-]+)\]\(https://github.com/{OWNER}/\1\)"
    before = set(re.findall(pattern, previous, re.MULTILINE))
    after = set(re.findall(pattern, current, re.MULTILINE))
    marker = "### 最近一次收录变化"
    changes = ""
    if before and before != after:
        changes = marker + "\n\n"
        if after - before:
            changes += "- 新增公开项目：" + "、".join(sorted(after - before)) + "\n"
        if before - after:
            changes += f"- 移出公开目录：{len(before - after)} 个（转私、删除或更名等）\n"
    elif marker in previous:
        changes = marker + previous.split(marker, 1)[1].split("\n---", 1)[0]
    return current.replace("\n---", "\n" + changes + "\n---") if changes else current


if __name__ == "__main__":
    path = Path("README.md")
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    repos = public_repos()
    path.write_text(update(old, render(repos)), encoding="utf-8")
