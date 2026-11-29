#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将快递物流查询系统打包为群晖 .spk 套件。

用法：python build_spk.py
产物：logistics-tracker.spk
"""
import os
import re
import time
import zlib
import struct
import hashlib
import tarfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SPK_DIR = os.path.join(ROOT, 'spk')
PKG_DIR = os.path.join(SPK_DIR, 'package')
SCRIPTS_DIR = os.path.join(SPK_DIR, 'scripts')
CONF_DIR = os.path.join(SPK_DIR, 'conf')
WIZARD_DIR = os.path.join(SPK_DIR, 'WIZARD_UIFILES')
OUT_SPK = os.path.join(ROOT, 'logistics-tracker.spk')


def make_png(size, path):
    """生成蓝色背景 + 白色物流轨迹线 + 节点的图标。"""
    W = size
    raw = bytearray()
    nodes = [(W // 5, W - W // 5), (W // 2, W // 2), (W - W // 5, W // 5)]
    node_r = W * 0.10
    line_w = W * 0.055
    for y in range(W):
        raw.append(0)  # filter: None
        for x in range(W):
            r, g, b, a = 47, 107, 255, 255
            d = abs((x + y) - W) / (2 ** 0.5)
            if d < line_w:
                r, g, b = 255, 255, 255
            for px, py in nodes:
                if (x - px) ** 2 + (y - py) ** 2 < node_r ** 2:
                    r, g, b = 255, 255, 255
            raw.extend([r, g, b, a])

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, W, 8, 6, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw)))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    print('生成图标:', os.path.basename(path))


def add_dir_entry(t, name):
    ti = tarfile.TarInfo(name)
    ti.type = tarfile.DIRTYPE
    ti.mode = 0o755
    ti.uid = 0
    ti.gid = 0
    ti.mtime = int(time.time())
    t.addfile(ti)


def set_mode(tarinfo):
    if tarinfo.name.startswith('scripts/'):
        tarinfo.mode = 0o755
    else:
        tarinfo.mode = 0o644
    tarinfo.uid = 0
    tarinfo.gid = 0
    return tarinfo


def build():
    # 1) 图标
    make_png(72, os.path.join(SPK_DIR, 'PACKAGE_ICON.PNG'))
    make_png(256, os.path.join(SPK_DIR, 'PACKAGE_ICON_256.PNG'))

    # 2) 打包 package.tgz（含 app/ 子目录与目录 entry）
    pkg_tgz = os.path.join(SPK_DIR, 'package.tgz')
    with tarfile.open(pkg_tgz, 'w:gz') as t:
        for name in sorted(os.listdir(PKG_DIR)):
            t.add(os.path.join(PKG_DIR, name), arcname='./' + name, recursive=True)

    # 3) 计算 checksum 并写入 INFO（用正则替换，避免占位符只生效一次）
    md5 = hashlib.md5(open(pkg_tgz, 'rb').read()).hexdigest()
    info_path = os.path.join(SPK_DIR, 'INFO')
    info = open(info_path, 'r', encoding='utf-8').read()
    info = re.sub(r'checksum="[0-9a-fA-F]*"', 'checksum="%s"' % md5, info)
    with open(info_path, 'w', encoding='utf-8') as f:
        f.write(info)
    print('INFO checksum:', md5)

    # 4) 打包 .spk（对齐参考 spk 的文件顺序 + 目录 entry）
    if os.path.exists(OUT_SPK):
        os.remove(OUT_SPK)
    with tarfile.open(OUT_SPK, 'w') as t:
        # package.tgz + INFO
        t.add(pkg_tgz, arcname='package.tgz', filter=set_mode)
        t.add(info_path, arcname='INFO', filter=set_mode)
        # scripts/ 目录 + 文件
        add_dir_entry(t, 'scripts/')
        for name in sorted(os.listdir(SCRIPTS_DIR)):
            t.add(os.path.join(SCRIPTS_DIR, name), arcname='scripts/' + name, filter=set_mode)
        # conf/ 目录 + 文件
        add_dir_entry(t, 'conf/')
        for name in sorted(os.listdir(CONF_DIR)):
            t.add(os.path.join(CONF_DIR, name), arcname='conf/' + name, filter=set_mode)
        # 图标
        for name in ['PACKAGE_ICON.PNG', 'PACKAGE_ICON_256.PNG']:
            p = os.path.join(SPK_DIR, name)
            if os.path.exists(p):
                t.add(p, arcname=name, filter=set_mode)
        # WIZARD_UIFILES/ 目录 + 文件
        if os.path.isdir(WIZARD_DIR) and os.listdir(WIZARD_DIR):
            add_dir_entry(t, 'WIZARD_UIFILES/')
            for name in sorted(os.listdir(WIZARD_DIR)):
                t.add(os.path.join(WIZARD_DIR, name), arcname='WIZARD_UIFILES/' + name, filter=set_mode)

    size = os.path.getsize(OUT_SPK)
    print('打包完成: %s (%.1f KB)' % (OUT_SPK, size / 1024))


if __name__ == '__main__':
    build()
