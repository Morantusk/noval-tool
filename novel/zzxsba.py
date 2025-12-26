# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/2/28 14:42
# @Author : WuZe
# @Desc   : Desc
# ==================================================

import os
import sys
import time
import urllib.parse
from pyquery import PyQuery as pyQuery
import re
from novel.novelBase import NovelBase


class Zzxsba(NovelBase):
    """
    最早小说
    """

    def __init__(self):
        super().__init__()
        self.home = 'https://www.zzxiaoshuo.org'
        self.search = 'https://www.zzxiaoshuo.org/search.html'

    def get_book_link(self):
        data = {
            "searchtype": "novelname",
            "searchkey": self.name
        }
        headers = {
            'Referer': 'https://www.zzxsba.com/search.html?searchtype=novelname&searchkey=' + urllib.parse.quote(self.name).replace('%', '%%'),
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        response = self.session.post(self.search, data, verify=False, headers=headers)
        doc = pyQuery(response.text)
        links = doc("#newscontent ul li a")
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
        self.book_info["name"] = doc("#info h1 a").text()
        self.book_info["author"] = doc("#info p:nth-child(2) a").text()
        self.book_info["introduction"] = doc("#intro").text()
        chapters = doc("#list dl dd a")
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
        doc = pyQuery(response.text)
        content = doc("#content").html()
        contents = self._prepare_contents(content, contents)
        replaces = []
        for replace in replaces:
            contents = contents.replace(replace, "")
        btn_next = doc("#pager_next")
        if "下一页" in btn_next.text():
            link = self.home + btn_next.attr("href")
            return self.download_chapter_content(link, contents)
        replaces = ['<p>喜欢%s请大家收藏：(www.zzxsba.com)%s最早小说更新速度全网最快。</p>' % (self.name, self.name)]
        for replace in replaces:
            contents = contents.replace(replace, "")
        contents = re.sub(r'<p>.*请点击下一页继续阅读.*?</p>', '', contents)
        return contents
