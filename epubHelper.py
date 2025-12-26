# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2021/12/29 23:16
# @Author : WuZe
# @Desc   :
# ==================================================
import shutil
import zipfile
import sys
import os
import time
import hashlib


class EpubHelper:
    def __init__(self, name: str, introduction: str, creator: str, cover: str = None):
        self.template = os.path.abspath(os.path.join(sys.path[0], 'template', 'epub'))
        self.path = os.path.abspath(os.path.join(sys.path[0], 'file'))
        self.name = name
        self.creator = creator
        self.introduction = introduction
        self.folder = os.path.abspath(os.path.join(self.path, self.name))
        self._init_folder()
        if cover and os.path.exists(cover):
            shutil.copyfile(cover, os.path.join(self.folder, 'cover.jpg'))

    def _init_folder(self):
        book_path = "%s.epub" % self.folder
        if os.path.exists(book_path):
            with zipfile.ZipFile(book_path) as file:
                if os.path.exists(self.folder):
                    shutil.rmtree(self.folder)
                file.extractall(self.folder)
                os.remove(os.path.join(self.path, self.name, 'mimetype'))
        if os.path.exists(self.folder):
            pass
            # shutil.rmtree(self.folder)
        else:
            os.makedirs(self.folder)
        if not os.path.exists(os.path.join(self.folder, 'META-INF')):
            os.makedirs(os.path.join(self.folder, 'META-INF'))
        shutil.copyfile(os.path.join(self.template, 'container.xml'),
                        os.path.join(self.folder, 'META-INF', 'container.xml'))
        shutil.copyfile(os.path.join(self.template, 'stylesheet.css'),
                        os.path.join(self.folder, 'stylesheet.css'))

    def chapter_exists(self, index) -> bool:
        file_name = '%05d' % (index + 1)
        file_path = os.path.join(self.folder, 'chapter_' + file_name + '.xhtml')
        return os.path.exists(file_path)

    def create_chapter(self, title: str, contents: str or list, index: int):
        file_name = '%05d' % (index + 1)
        file_path = os.path.join(self.folder, 'chapter_' + file_name + '.xhtml')
        if os.path.exists(file_path):
            print("%s 已存在" % title)
            return
        content = ""
        if isinstance(contents, str):
            content = contents
        elif isinstance(contents, list):
            for obj in contents:
                content = content + '<div class="comic"><img src="%s" alt="" /></div>' % obj

        with open(os.path.join(self.template, 'temp_chapter.xhtml'), 'r', encoding='utf-8') as f:
            content = f.read().replace('__CONTENT__', content).replace('__TITLE__', title)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _create_page(self):
        with open(os.path.join(self.template, 'temp_page.xhtml'), 'r', encoding='utf-8') as f:
            content = f.read()
        content = content.replace('__BOOKNAME__', self.name).replace(
            '__INTRODUCTION__', self.introduction).replace('__CREATOR__', self.creator)
        file_name = os.path.join(self.folder, 'page.xhtml')
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(content)

    def save(self, chapters, id: str = None):
        self._create_page()
        self._create_catalog(chapters, id)
        bookpath = os.path.join(self.path, '%s.epub' % self.name)
        zippath = os.path.join(self.path, '%s.zip' % self.name)
        folder = os.path.exists(bookpath)
        if folder:
            os.remove(bookpath)
        mime_file = os.path.join(self.folder, 'mimetype')
        if os.path.exists(mime_file):
            os.remove(mime_file)
        shutil.make_archive(self.folder, 'zip', self.folder)
        os.rename(zippath, bookpath)
        with zipfile.ZipFile(bookpath, 'a') as file:
            file.write(os.path.join(self.template, 'mimetype'), 'mimetype')
        shutil.rmtree(self.folder)  # 递归删除文件夹
        print('\r%s.epub 完成' % self.name)

    def _create_catalog(self, chapters, id: str = None):
        if not id:
            id = str(int(time.time()))
        content = ''
        content_toc = ''
        content_opf_1 = ''
        content_opf_2 = ''
        for chapter in chapters:
            item_id = '%05d' % (chapter['index'] + 1)
            name = 'chapter_' + item_id
            content = content + '<li class="catalog"><a href="%s.xhtml">%s</a></li>' % (name, chapter['title'])
            content_toc = content_toc + '<navPoint id="%s" playOrder="%s">' % (name, str(chapter['index']))
            content_toc = content_toc + '<navLabel><text>%s</text></navLabel>' % chapter['title']
            content_toc = content_toc + '<content src="%s.xhtml"/></navPoint>' % name
            content_opf_1 = content_opf_1 + '<item href="%s.xhtml" id="%s" media-type="application/xhtml+xml"/>' % (
                name, item_id)
            content_opf_2 = content_opf_2 + '<itemref idref="%s"/>' % item_id
            if 'files' in chapter and chapter['files']:
                for i, f in enumerate(chapter['files']):
                    md5 = hashlib.md5(f.encode('utf-8')).hexdigest()
                    _, ext = os.path.splitext(f)
                    mediaType = ""
                    if ext == ".jpg":
                        mediaType = "image/jpeg"
                    elif ext == ".png":
                        mediaType = "image/png"
                    content_opf_1 = content_opf_1 + '<item href="files/%s" id="%s" media-type="%s"/>' % (
                        f, md5, mediaType)

        bookdirpath = os.path.join(self.path, self.name)
        file_name = os.path.join(bookdirpath, 'catalog.xhtml')
        with open(os.path.join(self.template, 'temp_catalog.xhtml'), 'r', encoding='utf-8') as f:
            content = f.read().replace('__CONTENT__', content)
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(content)
        file_name = os.path.join(bookdirpath, 'toc.ncx')
        with open(os.path.join(self.template, 'temp_toc.ncx'), 'r', encoding='utf-8') as f:
            content_toc = f.read().replace('__CONTENT__', content_toc).replace('__TIME__', id).replace(
                '__CREATOR__', self.creator).replace('__BOOKNAME__', self.name)
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(content_toc)
        file_name = os.path.join(bookdirpath, 'content.opf')
        with open(os.path.join(self.template, 'temp_content.opf'), 'r', encoding='utf-8') as f:
            content_opf = f.read()
            content_opf = content_opf.replace('__BOOKNAME__', self.name).replace('__CREATOR__',
                                                                                 self.creator).replace(
                '__TIME__', id).replace('__CONTENT1__', content_opf_1).replace('__CONTENT2__', content_opf_2)
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(content_opf)
