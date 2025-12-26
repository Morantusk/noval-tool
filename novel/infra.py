# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/3/8 10:13
# @Author : WuZe
# @Desc   : Desc
# ==================================================

from enum import Enum
from novel.zzxsba import Zzxsba
from novel.xs5300 import Xs5300
from novel.novelBase import NovelBase
from novel.biqu22 import Biqu22
from novel.biquxs import Biquxs
from novel.lingdian import LingDian
from novel.quanben import QuanBen
from novel.dawensk import DaWenSK


class Website(Enum):
    """
    网站
    """
    Zzxsba = 0
    """
    最早小说
    """
    Xs5300 = 1
    """
    全本小说
    """
    Biqu22 = 2
    """
    biqu
    """
    Biquxs = 3
    LingDian = 4
    """
    零点看书
    """
    QuanBen = 5
    """
    笔下文学
    """
    DaWenSK = 6
    """
    达文
    """


def get_downloader(website: Website) -> NovelBase:
    """
    获取下载器
    :param website: 网站
    :return:
    """
    if website == Website.Zzxsba:
        return Zzxsba()
    elif website == Website.Xs5300:
        return Xs5300()
    elif website == Website.Biqu22:
        return Biqu22()
    elif website == Website.Biquxs:
        return Biquxs()
    elif website == Website.LingDian:
        return LingDian()
    elif website == Website.QuanBen:
        return QuanBen()
    elif website == Website.DaWenSK:
        return DaWenSK()
    return None
