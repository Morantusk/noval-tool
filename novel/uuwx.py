# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/2/28 14:42
# @Author : WuZe
# @Desc   : Desc
# ==================================================

from pyquery import PyQuery as pyQuery
import re
from novel.novelBase import NovelBase


class Uuwx(NovelBase):
    """
    悠悠小说
    """

    def __init__(self):
        super().__init__()
        self.home = 'http://www.uuwx.info'
        self.search = 'http://www.uuwx.info/ar.php?keyWord=%s'
        proxies = {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}
        # self.session.proxies = proxies

    def get_book_link(self):
        url = self.search % self.name
        data = {
            "keyWord": self.name
        }
        response = self.session.post(url, data, verify=False)
        print(response.text)
        response.encoding = 'utf-8'
        doc = pyQuery(response.text)
        links = doc("body > div.container > div > div > ul:nth-child(2) > li:nth-child(n + 2) span.s2 a")

        for link in links.items():
            title = link.text()
            if title == self.name:
                href = link.attr("href")
                self.book_link = "%s/%s/" % (self.home, href)
                break
        print(self.book_link)
        exit(0)

    def get_book_info(self):
        if not self.book_link:
            return
        match = re.match(r'.*/(\d+)', self.book_link)
        if match:
            self.id = match.group(1)
        self.get_chapter_info()

    def get_chapter_info(self, index: int = 0):
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        if index == 0:
            self.book_info["name"] = doc("#info > h1").text()
            self.book_info["author"] = doc("#info > p:nth-child(2) > a").text()
            self.book_info["introduction"] = doc("#intro > p:nth-child(1)").text()
        response = self.session.get(self.book_link + "index.html", verify=False)
        doc = pyQuery(response.text)
        chapters = doc("#list > dl > dd > a")
        for chapter in chapters.items():
            chapter_info = {
                "index": index,
                "title": chapter.text(),
                "link": self.book_link + chapter.attr("href")
            }
            self.book_chapters.append(chapter_info)
            index = index + 1

    def download_chapter_content(self, href: str, contents: str) -> str:
        response = self.session.get(href, verify=False)
        doc = pyQuery(response.text)
        doc.remove('#content script')
        doc.remove('#content div')
        doc.remove('#content strong')
        content = doc("#content").html()
        contents = self._prepare_contents(content, contents)
        replaces = [ "燃字阁 http://m.ranzige.com" ]
        for replace in replaces:
            contents = contents.replace(replace, "")
        btn_next = doc("#wrapper > div.content_read > div.box_con > div.bottem2 > a:nth-child(4)")
        if "下一页" in btn_next.text():
            link = self.home + btn_next.attr("href")
            return self.download_chapter_content(link, contents)
        replaces = ['<p>（本章未完，请点击下一页继续阅读）</p>']
        for replace in replaces:
            contents = contents.replace(replace, "")
        contents = re.sub(r'<p>.*?\s\(第\d/\d页\)</p>', '', contents.replace('</p>', '</p>\n'), flags=re.M).replace(
            '\n', '')
        contents = re.sub(r'<p>为您提供.+?最快更新.+?</p>', '', contents)
        contents = re.sub(r'<p>第.+?免费阅读：.+?</p>', '', contents)
        contents = re.sub(r'<p>『』.+?</p>', '', contents)
        contents = re.sub(r'<p>看《.+?最快更新.+?</p>', '', contents)
        contents = contents.replace("『』", "")
        return contents
