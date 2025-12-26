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


class LingDian(NovelBase):
    """
    零点看书
    """

    def __init__(self):
        super().__init__()
        self.coexist = 5
        self.home = 'http://www.51yangshengbaojian.com'
        self.search = 'http://www.51yangshengbaojian.com/ar.php?keyWord=%s'

    def get_book_link(self):
        url = self.search % self.name
        data = {
            "keyWord": self.name
        }
        response = self.session.get(url, params=data, verify=False)
        response.encoding = 'utf-8'
        doc = pyQuery(response.text)
        links = doc(".container ul:nth-child(2) li:nth-of-type(n+2) > span.s2 > a")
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

    def get_chapter_info(self, index: int = 0):
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        if index == 0:
            self.book_info["name"] = doc(".info .top h1").text()
            self.book_info["author"] = doc(".info .top .fix p:nth-child(1)").text()
            self.book_info["introduction"] = doc(".desc.xs-hidden").text()
        chapters = doc(".section-box:nth-child(4) ul li a")
        for chapter in chapters.items():
            chapter_info = {
                "index": index,
                "title": chapter.text(),
                "link": self.home + chapter.attr("href")
            }
            self.book_chapters.append(chapter_info)
            index = index + 1
        btn_next = doc("div.container > div.row.row-section > div > div.listpage > span.right > a")
        if btn_next.text() == "下一页":
            href = btn_next.attr("href")
            if not href:
                return
            self.book_link = self.home + href
            self.get_chapter_info(index)

    def download_chapter_content(self, href: str, contents: str) -> str:
        response = self.session.get(href, verify=False)
        doc = pyQuery(response.text)
        doc.remove('#content script')
        doc.remove('#content div')
        content = doc("#content").html()
        contents = self._prepare_contents(content, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        btn_next = doc(".section-opt.m-bottom-opt a:nth-child(5)")
        if "下一页" in btn_next.text():
            link = self.home + btn_next.attr("href")
            return self.download_chapter_content(link, contents)
        replaces = ['<p>（本章未完，请点击下一页继续阅读）</p>']
        for replace in replaces:
            contents = contents.replace(replace, "")
        contents = re.sub(r'<p>.*?\s\(第\d/\d页\)</p>', '', contents.replace('</p>', '</p>\n'), flags=re.M).replace('\n', '')
        contents = re.sub(r'<p>为您提供.+?最快更新.+?</p>', '', contents)
        contents = re.sub(r'<p>第.+?免费阅读：.+?</p>', '', contents)
        contents = re.sub(r'<p>『』.+?</p>', '', contents)
        contents = re.sub(r'<p>看《.+?最快更新.+?</p>', '', contents)
        contents = contents.replace("『』", "")
        return contents
