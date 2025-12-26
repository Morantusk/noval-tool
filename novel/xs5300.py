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
import urllib.parse
import re
from pyquery import PyQuery as pyQuery
from novel.novelBase import NovelBase


class Xs5300(NovelBase):
    """
    全本小说
    """

    def __init__(self):
        super(Xs5300, self).__init__()
        self.home = 'http://www.xs5300.net'
        self.search = 'http://www.xs5300.net/modules/article/search.php?q=%s'

    def get_book_link(self):
        url = self.search % self.name
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        response = self.session.get(url, verify=False, headers=headers)
        doc = pyQuery(response.text)
        links = doc("#content table.grid tr:nth-of-type(n+2) td:first-child a")
        for link in links.items():
            title = link.text()
            if title == self.name:
                href = link.attr("href")
                self.book_link = href
                break

    def get_book_info(self):
        if not self.book_link:
            return
        match = re.match(r'.*/\d+_(\d+)', self.book_link)
        if match:
            self.id = match.group(1)
        response = self.session.get(self.book_link, verify=False)
        doc = pyQuery(response.text)
        self.book_info["name"] = doc("#info h1").text()
        self.book_info["author"] = doc("#info p:nth-child(2)").text().replace('\xa0\xa0\xa0\xa0', '').lstrip('作者：')
        self.book_info["introduction"] = doc("#intro p:nth-child(2)").text()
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

    def _download_chapter(self, index: int, href: str, contents: str = None):
        try:
            bookdirpath = os.path.join(self.path, self.name)
            file_name = '%05d' % (index + 1)
            file_name = 'chapter_' + file_name + '.xhtml'
            folder = os.path.exists(os.path.join(bookdirpath, file_name))
            if folder and not contents:
                self.mutex.acquire()
                self.num += 1
                percent = self.num * 100.0 / len(self.book_chapters)
                _str = '%s [%.2f%%] (%d/%d) %d 已存在！' % (self.name, percent, self.num, len(self.book_chapters), index)
                print('\r%s' % _str, )
                sys.stdout.flush()
                self.mutex.release()
                return
            response = self.session.get(href, verify=False)
            doc = pyQuery(response.text)
            content = doc("#content").html(method='html')
            _list = []
            if '<br>' in content:
                _list = content.split('<br>')
            elif '<br />' in content:
                _list = content.split('<br />')
            else:
                _list = content.split('<br/>')
            if not contents:
                contents = ''
            for item in _list:
                if not item:
                    continue
                item = item.replace('&#13;', '').strip()
                if not item:
                    continue
                if len(_list) > 1:
                    item = '<p>' + item.strip() + '</p>'
                contents += item
            contents = re.sub(r"(?<=<p>)[　 ]{2}", "", contents)
            replaces = ['<p>《<b>%s</b>》全本小说5200网全文字更新,牢记网址:www.xs5300.net</p>' % self.name]
            for replace in replaces:
                contents = contents.replace(replace, "")
            self.epubHelper.create_chapter(self.book_chapters[index]['title'], contents, index)
            self.mutex.acquire()
            self.num += 1
            percent = self.num * 100.0 / len(self.book_chapters)
            _str = '%s [%.2f%%] (%d/%d) %d %s' % (
                self.name, percent, self.num, len(self.book_chapters), index, self.book_chapters[index]["title"])
            print('\r%s' % _str)
            sys.stdout.flush()
            self.mutex.release()
        except Exception as e:
            self.mutex.acquire()
            print('%d %s %s %s' % (index, self.book_chapters[index]['title'], href, str(e)))
            sys.stdout.flush()
            self.mutex.release()
            time.sleep(1)
            self._download_chapter(index, href)
            return
