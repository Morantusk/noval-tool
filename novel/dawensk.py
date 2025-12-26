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


class DaWenSK(NovelBase):
    """
    达文
    """

    def __init__(self):
        super().__init__()
        self.coexist = 5
        self.home = 'http://www.dawensk.com'
        self.search = 'http://www.dawensk.com/search.php'

    def get_book_link(self):
        url = self.search
        data = {
            "key": self.name
        }
        response = self.session.post(url, data, verify=False)
        response.encoding = 'utf-8'
        doc = pyQuery(response.text)
        links = doc(".result ul li a")
        for link in links.items():
            title = link.text()
            if title == self.name:
                href = link.attr("href")
                self.book_link = self.home + href
                break

    def get_book_info(self):
        if not self.book_link:
            return
        match = re.match(r'.*/(\d+)', self.book_link)
        if match:
            self.id = match.group(1)
        self.get_chapter_info()

    def get_chapter_info(self):
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        self.book_info["name"] = doc("div.c01 a").text()
        self.book_info["author"] = doc(".c02 .zz").text()
        self.book_info["introduction"] = doc("#book_desc").text()
        btn = doc("div.c04 > a.mulu")
        self.book_link = self.home + btn.attr("href")
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        divs = doc("#listsss div")
        sorted_items = sorted(divs, key=lambda item: int(pyQuery(item).attr("data-id")))
        index = 0
        for div in sorted_items:
            chapters = pyQuery(div)("li a")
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
        doc.remove('#txt #content_tip')
        doc.remove('#txt > dd:last-child')
        dds = doc("#txt dd")
        sorted_items = sorted(dds, key=lambda item: int(pyQuery(item).attr("data-id")))
        c = ""
        for dd in sorted_items:
            ps = pyQuery(dd)("p")
            for p in ps.items():
                c = c + p.outer_html()
        contents = self._prepare_contents(c, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        contents = re.sub(r'<p>.*?\s\(第\d/\d页\)</p>', '', contents.replace('</p>', '</p>\n'), flags=re.M).replace('\n', '')
        contents = re.sub(r'<p>为您提供.+?最快更新.+?</p>', '', contents)
        contents = re.sub(r'<p>第.+?免费阅读：.+?</p>', '', contents)
        contents = re.sub(r'<p>『』.+?</p>', '', contents)
        contents = re.sub(r'<p>看《.+?最快更新.+?</p>', '', contents)
        contents = contents.replace("『』", "")
        return contents
