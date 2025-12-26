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


class Xqb5(NovelBase):
    """
    全本小说
    """

    def __init__(self):
        super(Xqb5, self).__init__()
        self.home = 'http://www.xqb5.cc/'
        self.search = 'http://www.xqb5.cc/sosoe1007.html?searchkey=%s'

    def get_book_link(self):
        url = self.search % self.name
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        response = self.session.get(url, verify=False, headers=headers)
        doc = pyQuery(response.text)
        print(response.text)
        links = doc("#hotcontent > div dl > dt > a")
        for link in links.items():
            title = link.attr("title")
            print(title)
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
        self.book_info["name"] = doc("#info > h1").text()
        self.book_info["author"] = doc("#info > p:nth-child(2) > a").text()
        self.book_info["introduction"] = doc("#intro").text()
        chapters = doc("#list > dl > a:nth-child(n+11)")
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
        content = doc("#booktxt").html()
        contents = self._prepare_contents(content, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        btn_next = doc("#wrapper > article > div.bottem2 > a:nth-child(3)")
        if "下一页" in btn_next.text():
            link = self.home + btn_next.attr("href")
            return self.download_chapter_content(link, contents)
        for replace in replaces:
            contents = contents.replace(replace, "")
        return contents

