# !/usr/bin/env python
# -*- coding: utf-8 -*-
# ==================================================
# @Time   : 2024/2/28 14:41
# @Author : WuZe
# @Desc   : 
# ==================================================


import signal
import sys
from novel.infra import *


def signal_handler(signalnum, frame):
    novel.stop()
    sys.exit(0)


if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    global novel
    name = "万相之王"
    novel = get_downloader(Website.DaWenSK)
    novel.download(name)