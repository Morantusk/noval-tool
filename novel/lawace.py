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


class Lawace(NovelBase):
    """
    盘古小说
    """

    def __init__(self):
        super().__init__()
        self.home = 'https://www.lawace.cn'
        self.search = 'https://www.lawace.cn/search.php?key=%s'
        # self.session.proxies = {'http': 'http://127.0.0.1:2080', 'https': 'https://127.0.0.1:2080'}

    def get_book_link(self):
        url = self.search % self.name
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        response = self.session.get(url, verify=False, headers=headers)
        if '/book/' in response.url:
            self.book_link = response.url
        else:
            doc = pyQuery(response.text)
            links = doc(".result ul li .book_inf h3 a")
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
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        self.book_info["name"] = doc(".detail h1").text()
        self.book_info["author"] = doc(".detail > p a:first-child").text()
        self.book_info["introduction"] = doc(".detail .mod p.intro").text()
        self.book_link = self.book_link.rstrip(".html")
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        chapters = doc("#newlist dd a")
        index = 0
        for chapter in chapters.items():
            chapter_info = {
                "index": index,
                "title": chapter.text(),
                "link": self.book_link + '/' + chapter.attr("href")
            }
            self.book_chapters.append(chapter_info)
            index = index + 1

    def download_chapter_content(self, href: str, contents: str) -> str:
        response = self.session.get(href, verify=False)
        doc = pyQuery(response.text)
        doc.remove('#txt p:last-child')
        content = doc("#txt").html()
        contents = self._prepare_contents(content, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        return contents
