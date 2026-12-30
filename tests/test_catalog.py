import unittest

from catalog import OWNER, classify, render, update


def repo(name, archived=False, private=False):
    return dict(name=name, archived=archived, private=private, topics=["online-game"],
                visibility="private" if private else "public",
                html_url=f"https://github.com/{OWNER}/{name}")


class CatalogTest(unittest.TestCase):
    def test_visibility(self):
        public = render([repo("base"), repo("sample")])
        hidden = render([repo("base"), repo("sample", private=True)])
        added = update(hidden, public)
        self.assertIn("新增公开项目：sample", added)
        self.assertEqual(update(added, public), added)
        removed = update(added, hidden)
        self.assertNotIn("sample", removed)
        self.assertIn("移出公开目录：1", removed)
        self.assertEqual(update(removed, hidden), removed)

    def test_archive_order(self):
        page = render([repo("early", archived=True), repo("late")])
        self.assertLess(page.index("[late]"), page.index("[early]"))
        self.assertEqual(page.count("`已归档`"), 1)

    def test_topics(self):
        self.assertEqual(classify(["knowledge", "math-experiment"]), ("知识与个人创作", "数学实验"))
        self.assertEqual(classify(["online-game"])[1], "在线游戏")
        self.assertEqual(classify(["isaac-mod"])[1], "以撒模组")
        self.assertEqual(classify([])[1], "待分类")

    def test_profile(self):
        page = render([repo(OWNER), repo("alpha"), repo("beta")])
        self.assertNotIn(f"[{OWNER}]", page)
        self.assertIn("[alpha]", page)
        self.assertIn("[beta]", page)
        self.assertNotIn("github.io", page)
        self.assertIn(f"/{OWNER}/{OWNER}/actions/", page)

    def test_long_group(self):
        page = render([repo(f"example-{n}") for n in range(13)])
        self.assertIn("<details>", page)
        self.assertEqual(page.count("[example-"), 13)
        self.assertEqual(update(page, page), page)

    def test_compact_directory(self):
        page = render([repo("base"), repo("yuliu"), repo("older", archived=True)])
        self.assertTrue(page.startswith("## 仓库目录　`3`"))
        self.assertNotIn("精选项目", page)
        self.assertNotIn("![", page)
        self.assertEqual(page.count("[yuliu]"), 1)
        self.assertEqual(page.count("📦"), 1)
        self.assertEqual(page.count("<details>"), 2)
        self.assertEqual(page.count("<details>"), page.count("</details>"))
