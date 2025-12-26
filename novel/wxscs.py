# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/3/1 17:37
# @Author : WuZe
# @Desc   : Desc
# ==================================================

import sys

import os
import sys
import time
import re
from pyquery import PyQuery as pyQuery
from novel.novelBase import NovelBase


class Wxscs(NovelBase):
    """
    全本小说
    """

    def __init__(self):
        super(Wxscs, self).__init__()
        self.home = 'https://www.wxscs.com'
        self.search = 'https://www.wxscs.com/plus/search.php?q=%s'

    def get_book_link(self):
        url = self.search % self.name
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        response = self.session.get(url, verify=False, headers=headers)
        doc = pyQuery(response.text)
        links = doc("table.table-condensed tbody tr td:first-child a")
        for link in links.items():
            title = link.attr("title")
            if title == self.name:
                href = link.attr("href")
                self.book_link = self.home + href
                break

    def get_book_info(self):
        if not self.book_link:
            return
        match = re.match(r'.*/\d+_(\d+)', self.book_link)
        if match:
            self.id = match.group(1)
        response = self.session.get(self.book_link, verify=False)
        response.encoding = 'utf-8'
        doc = pyQuery(response.text)
        self.book_info["name"] = doc("h1.book-name a").text()
        self.book_info["author"] = doc("body > div:nth-child(3) > div.col-left > div.book-info > div > div > div.media > div.media-body > div.row > div:nth-child(1) > a").text()
        self.book_info["introduction"] = doc("div.book-detail").text()
        chapters = doc("#all-chapter > div > div.panel-body > div div a")
        index = 0
        for chapter in chapters.items():
            chapter_info = {
                "index": index,
                "title": chapter.text(),
                "link": self.home + chapter.attr("href")
            }
            self.book_chapters.append(chapter_info)
            index = index + 1

    def download_chapter_content(self, href: str, contents: str) -> str:
        response = self.session.get(href, verify=False)
        response.encoding = "urf-8"
        doc = pyQuery(response.text)
        doc.remove("#cont-body script")
        doc.remove("#cont-body div")
        content = doc("#cont-body").html()
        contents = self._prepare_contents(content, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        btn_next = doc("#content > div.row.t10 > div.col-md-6.text-center > a:nth-child(3)")
        if "下一页" in btn_next.text():
            link = self.home + btn_next.attr("href")
            return self.download_chapter_content(link, contents)
        for replace in replaces:
            contents = contents.replace(replace, "")
        return contents

