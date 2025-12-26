# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/3/1 17:24
# @Author : WuZe
# @Desc   : Desc
# ==================================================


import os
import sys
import time
import requests
import urllib.parse
from pyquery import PyQuery as pyQuery
import threading
import re
from epubHelper import EpubHelper
from abc import ABC, abstractmethod


class NovelBase(object):
    def __init__(self):
        requests.packages.urllib3.disable_warnings()
        self.home = ""
        self.search = ''
        self.qidian = {
            'search': 'https://www.qidian.com/so/%s.html',
            'link': '#result-list ul>li',
            'href': '.book-mid-info>.book-info-title>a',
            'cover': '.book-img-box img',
            'decode': 'utf-8',
        }
        self.book_link = None
        self.name = None
        self.session = requests.Session()
        self.session.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        self.book_info = {}
        self.book_chapters = []
        self.threads = []
        self.coexist = 10
        self.mutex = threading.Lock()
        self.running = False
        self.template = os.path.abspath(os.path.join(sys.path[0], 'template', 'epub'))
        self.path = os.path.abspath(os.path.join(sys.path[0], 'file'))
        self.num = 0
        self.epubHelper = None
        self.id = None

    def download(self, name: str):
        """
        下载小说
        :param name: 小说名字
        :return:
        """
        self.name = name
        self.num = 0
        self.get_book_link()
        if not self.book_link:
            print("未找到书籍：%s" % name)
            return
        self.get_book_info()
        for chapter in self.book_chapters:
            chapter["title"] = chapter['title'].replace("&", '&amp;').replace("<", '&lt;').replace(">", '&gt;')
        self.epubHelper = EpubHelper(self.name, self.book_info['introduction'], self.book_info['author'])
        self._download_chapters()
        self.epubHelper.save(self.book_chapters, self.id)

    def stop(self):
        """
        停止下载
        :return:
        """
        if self.running:
            self.running = False
            while len(self.threads) > 0:
                th = self.threads.pop(0)
                if th.is_alive():
                    th.join()

    @abstractmethod
    def get_book_link(self):
        pass

    @abstractmethod
    def get_book_info(self):
        pass

    def _download_chapters(self) -> None:
        """
        创建线程下载所有章节
        :return:
        """
        self.running = True
        th = threading.Thread(target=self._download_cover)
        self.threads.append(th)
        th.start()
        for chapter in self.book_chapters:
            th = threading.Thread(target=self._download_chapter, args=(chapter['index'], chapter['link'],))
            th.start()
            self.threads.append(th)
            while len(self.threads) >= self.coexist and self.running:
                for inx, th in enumerate(self.threads):
                    if not self.running:
                        break
                    if not th.is_alive():
                        self.threads.pop(inx).join()
        while len(self.threads) > 0 and self.running:
            self.threads.pop(0).join()
        self.running = False

    def _download_chapter(self, index: int, href: str, contents: str = None) -> None:
        """
        下载章节
        :param index: 章节索引
        :param href: 章节链接地址
        :param contents: 章节已下载文本
        """
        try:
            if not self._judge_chapter_exists(index, contents is None):
                return
            contents = self.download_chapter_content(href, contents)
            contents = re.sub(r"(?<=<p>)[　 ]{2}", "", contents)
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
            self._download_chapter(index, href, contents)
            return

    @abstractmethod
    def download_chapter_content(self, href: str, contents: str) -> str:
        pass

    def _judge_chapter_exists(self, index: int, judge: bool) -> bool:
        """
        判断章节文件已存在
        :param index: 章节索引
        :param judge: 是否需要判断
        :return: 章节文件不存在
        """
        if not judge:
            return True
        bookdirpath = os.path.join(self.path, self.name)
        file_name = '%05d' % (index + 1)
        file_name = 'chapter_' + file_name + '.xhtml'
        exists = os.path.exists(os.path.join(bookdirpath, file_name))
        if exists:
            self.mutex.acquire()
            self.num += 1
            percent = self.num * 100.0 / len(self.book_chapters)
            _str = '%s [%.2f%%] (%d/%d) %d 已存在！' % (self.name, percent, self.num, len(self.book_chapters), index)
            print('\r%s' % _str, )
            sys.stdout.flush()
            self.mutex.release()
            return False
        return True

    def _prepare_contents(self, content: str, contents: str) -> str:
        """
        准备章节文本
        :param content:
        :param contents:
        :return:
        """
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
        return contents

    def _download_cover(self) -> None:
        """
        下载封面
        :return:
        """
        url = self.qidian['search'] % urllib.parse.quote(self.name)
        session = requests.Session()
        cookies = {
            'w_tsfp': 'ltv2UU8E3ewC6mwF46vulEKuHjAvcz4mnQxsXqNmeJ94Q7ErU5mF2IZytsPxNnfX5sxnt9jMsoszd3qAUdYsfRkcTcqXcYEVkB/Gy99yicxUQ0k5VYnWS15Jd7ok7WNFLWwLJUfvjm4tc4cTz7Vn3FwI4SN8mf9xXvFqL5kXjB0ZufzCkpxuDW3HlFWQRzaZciVfKr/c9OtwraxQ9z/c5Vv7LFt0A6hewgfHg31dWzox6wOpaPsYd0W/Kdz3HKlw7jns3X6wLY7tgEJ6sA4p40FgHYOth2yJd2kEcVw+ZEqukO18Lv3wdaN4qzsLDflHQQtDrF4R57Zs/EEcCyq0ZSeGVPp6vFIJQ/AP98m+NA==',
        }
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
        }
        session.cookies = requests.utils.cookiejar_from_dict(cookies, cookiejar=None, overwrite=True)
        session.headers = headers

        response = session.get(url, verify=False)
        html = response.text
        doc = pyQuery(html)
        results = doc(self.qidian['link']).items()
        success = False
        for result in results:
            book = result(self.qidian['href'])
            name = book.text().strip()
            if name == self.name:
                href = book.attr('href')
                match = re.match(r'.*/(\d+)', href)
                if match:
                    self.id = match.group(1)
                cover = result(self.qidian['cover']).attr('src')
                cover = cover.rstrip('150') + '600'  # 180
                if cover.startswith('//'):
                    cover = 'https:' + cover
                self._download_image(session, cover, os.path.join(self.path, self.name), 'cover', re_download=False)
                success = True
                break
        if success:
            print('封面下载成功！')
        else:
            print('封面下载失败！')

    def _download_image(self, session: requests.Session, url: str, path: str, name: str, re_download=False) -> None:
        """
        下载图片
        :param session:
        :param url:
        :param path:
        :param name:
        :param re_download:
        :return:
        """
        pattern = re.compile(r'.*(\.bmp|\.jpg|\.jpeg|\.png|\.gif).*', re.I)
        m = pattern.match(url)
        file_ext = '.jpg'
        if m:
            file_ext = m.group(1)
        self.mutex.acquire()
        folder = os.path.exists(path)
        if not folder or (folder and not os.path.isdir(path)):
            os.makedirs(path)
        filename = "%s/%s%s" % (path, name, (file_ext) if file_ext else '')
        confirm = os.path.isfile(filename) and os.path.exists(filename)
        self.mutex.release()
        if confirm:
            if re_download:
                os.remove(filename)
            else:
                self.mutex.acquire()
                print("%s 已存在" % filename)
                self.mutex.release()
                return False
        response = session.get(url, verify=False)
        content = response.content
        if content:
            with open(filename, 'wb') as f:
                f.write(content)
        else:
            return False
            # print('%s 下载完成！' % filename)
        return True
