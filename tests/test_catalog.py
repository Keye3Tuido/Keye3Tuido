import unittest

from catalog import OWNER, classify, render, update, website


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

    def test_site(self):
        data = repo("alpha")
        data["description"] = "</script><script>unsafe()"
        page = website([repo("zeta", archived=True), data, repo("hidden-space", private=True)])
        self.assertNotIn("hidden-space", page)
        self.assertNotIn("</script><script>unsafe()", page)
        self.assertLess(page.index('"alpha"'), page.index('"zeta"'))
