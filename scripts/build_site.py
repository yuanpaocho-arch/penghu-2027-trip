#!/usr/bin/env python3
"""Single-JSON-source static site, ICS, and visual asset generator for 2027 Penghu Trip."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = Path(r"C:\Windows\Fonts\msjhbd.ttc")
FONT_REG = Path(r"C:\Windows\Fonts\msjh.ttc")

QR_JS_BLOCK = r"""(function (global) {
  'use strict';

  var QR_VERSIONS = [
    null,
    { v: 1,  dataCw: 19,  ecPerBlk: 7,  g1Blks: 1, g1Data: 19,  g2Blks: 0, g2Data: 0,   rem: 0, align: [] },
    { v: 2,  dataCw: 34,  ecPerBlk: 10, g1Blks: 1, g1Data: 34,  g2Blks: 0, g2Data: 0,   rem: 7, align: [6, 18] },
    { v: 3,  dataCw: 55,  ecPerBlk: 15, g1Blks: 1, g1Data: 55,  g2Blks: 0, g2Data: 0,   rem: 7, align: [6, 22] },
    { v: 4,  dataCw: 80,  ecPerBlk: 20, g1Blks: 1, g1Data: 80,  g2Blks: 0, g2Data: 0,   rem: 7, align: [6, 26] },
    { v: 5,  dataCw: 108, ecPerBlk: 26, g1Blks: 1, g1Data: 108, g2Blks: 0, g2Data: 0,   rem: 7, align: [6, 30] },
    { v: 6,  dataCw: 136, ecPerBlk: 18, g1Blks: 2, g1Data: 68,  g2Blks: 0, g2Data: 0,   rem: 7, align: [6, 34] },
    { v: 7,  dataCw: 156, ecPerBlk: 20, g1Blks: 2, g1Data: 78,  g2Blks: 0, g2Data: 0,   rem: 0, align: [6, 22, 38] },
    { v: 8,  dataCw: 194, ecPerBlk: 24, g1Blks: 2, g1Data: 97,  g2Blks: 0, g2Data: 0,   rem: 0, align: [6, 24, 42] },
    { v: 9,  dataCw: 232, ecPerBlk: 30, g1Blks: 2, g1Data: 116, g2Blks: 0, g2Data: 0,   rem: 0, align: [6, 26, 46] },
    { v: 10, dataCw: 274, ecPerBlk: 18, g1Blks: 2, g1Data: 68,  g2Blks: 2, g2Data: 69,  rem: 0, align: [6, 28, 50] },
    { v: 11, dataCw: 324, ecPerBlk: 20, g1Blks: 4, g1Data: 81,  g2Blks: 0, g2Data: 0,   rem: 0, align: [6, 30, 54] },
    { v: 12, dataCw: 370, ecPerBlk: 24, g1Blks: 2, g1Data: 92,  g2Blks: 2, g2Data: 93,  rem: 0, align: [6, 32, 58] },
    { v: 13, dataCw: 428, ecPerBlk: 26, g1Blks: 4, g1Data: 107, g2Blks: 0, g2Data: 0,   rem: 0, align: [6, 34, 62] },
    { v: 14, dataCw: 461, ecPerBlk: 30, g1Blks: 3, g1Data: 115, g2Blks: 1, g2Data: 116, rem: 3, align: [6, 26, 46, 66] },
    { v: 15, dataCw: 523, ecPerBlk: 22, g1Blks: 5, g1Data: 87,  g2Blks: 1, g2Data: 88,  rem: 3, align: [6, 26, 48, 70] },
    { v: 16, dataCw: 589, ecPerBlk: 24, g1Blks: 5, g1Data: 98,  g2Blks: 1, g2Data: 99,  rem: 3, align: [6, 26, 50, 74] }
  ];

  var GF_EXP = new Uint8Array(512);
  var GF_LOG = new Uint8Array(256);
  (function initGalois() {
    var val = 1;
    for (var i = 0; i < 255; i++) {
      GF_EXP[i] = val;
      GF_EXP[i + 255] = val;
      GF_LOG[val] = i;
      val <<= 1;
      if (val >= 256) val ^= 0x11D;
    }
    GF_EXP[510] = GF_EXP[0];
    GF_EXP[511] = GF_EXP[1];
  })();

  function gfMul(a, b) {
    if (a === 0 || b === 0) return 0;
    return GF_EXP[GF_LOG[a] + GF_LOG[b]];
  }

  var RS_POLY_CACHE = {};
  function getRsGeneratorPoly(degree) {
    if (RS_POLY_CACHE[degree]) return RS_POLY_CACHE[degree];
    var poly = [1];
    for (var i = 0; i < degree; i++) {
      var next = new Array(poly.length + 1);
      for (var k = 0; k < next.length; k++) next[k] = 0;
      var root = GF_EXP[i];
      for (var j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], root);
      }
      poly = next;
    }
    RS_POLY_CACHE[degree] = poly;
    return poly;
  }

  function rsComputeEcc(data, ecLen) {
    var gen = getRsGeneratorPoly(ecLen);
    var buf = new Uint8Array(data.length + ecLen);
    buf.set(data, 0);
    for (var i = 0; i < data.length; i++) {
      var factor = buf[i];
      if (factor !== 0) {
        for (var j = 0; j < gen.length; j++) {
          buf[i + j] ^= gfMul(gen[j], factor);
        }
      }
    }
    return buf.slice(data.length);
  }

  function encodeUtf8Bytes(str) {
    if (typeof TextEncoder !== 'undefined') return new TextEncoder().encode(str);
    var out = [];
    for (var i = 0; i < str.length; i++) {
      var code = str.charCodeAt(i);
      if (code < 0x80) out.push(code);
      else if (code < 0x800) out.push(0xC0 | (code >> 6), 0x80 | (code & 0x3F));
      else out.push(0xE0 | (code >> 12), 0x80 | ((code >> 6) & 0x3F), 0x80 | (code & 0x3F));
    }
    return new Uint8Array(out);
  }

  function selectQrVersion(byteLen) {
    for (var v = 1; v <= 16; v++) {
      var spec = QR_VERSIONS[v];
      var cciBits = v <= 9 ? 8 : 16;
      var capBytes = Math.floor((spec.dataCw * 8 - 4 - cciBits) / 8);
      if (byteLen <= capBytes) return spec;
    }
    return null;
  }

  function buildDataCodewords(bytes, spec) {
    var bits = [];
    function pushBits(val, len) {
      for (var b = len - 1; b >= 0; b--) bits.push((val >> b) & 1);
    }
    pushBits(4, 4);
    var cciBits = spec.v <= 9 ? 8 : 16;
    pushBits(bytes.length, cciBits);
    for (var i = 0; i < bytes.length; i++) pushBits(bytes[i], 8);
    var maxBits = spec.dataCw * 8;
    var term = Math.min(4, maxBits - bits.length);
    for (var t = 0; t < term; t++) bits.push(0);
    while (bits.length % 8 !== 0) bits.push(0);

    var dataCw = new Uint8Array(spec.dataCw);
    var byteIdx = 0;
    for (var p = 0; p < bits.length; p += 8) {
      var bVal = 0;
      for (var k = 0; k < 8; k++) bVal = (bVal << 1) | bits[p + k];
      dataCw[byteIdx++] = bVal;
    }
    var padIdx = 0;
    while (byteIdx < spec.dataCw) {
      dataCw[byteIdx++] = (padIdx % 2 === 0) ? 0xEC : 0x11;
      padIdx++;
    }
    return dataCw;
  }

  function interleaveBlocks(dataCw, spec) {
    var blocks = [];
    var offset = 0;
    var i;
    for (i = 0; i < spec.g1Blks; i++) {
      var d1 = dataCw.slice(offset, offset + spec.g1Data);
      offset += spec.g1Data;
      blocks.push({ data: d1, ec: rsComputeEcc(d1, spec.ecPerBlk) });
    }
    for (i = 0; i < spec.g2Blks; i++) {
      var d2 = dataCw.slice(offset, offset + spec.g2Data);
      offset += spec.g2Data;
      blocks.push({ data: d2, ec: rsComputeEcc(d2, spec.ecPerBlk) });
    }
    var finalBits = [];
    function pushByte(val) {
      for (var b = 7; b >= 0; b--) finalBits.push((val >> b) & 1);
    }
    var maxDataLen = Math.max(spec.g1Data, spec.g2Data);
    for (i = 0; i < maxDataLen; i++) {
      for (var b = 0; b < blocks.length; b++) {
        if (i < blocks[b].data.length) pushByte(blocks[b].data[i]);
      }
    }
    for (i = 0; i < spec.ecPerBlk; i++) {
      for (var b2 = 0; b2 < blocks.length; b2++) pushByte(blocks[b2].ec[i]);
    }
    for (i = 0; i < spec.rem; i++) finalBits.push(0);
    return finalBits;
  }

  function computeFormatInfoBch(maskPattern) {
    var data = (1 << 3) | (maskPattern & 7);
    var d = data << 10;
    var g = 0x537;
    for (var i = 4; i >= 0; i--) {
      if ((d & (1 << (i + 10))) !== 0) d ^= (g << i);
    }
    return (((data << 10) | d) ^ 0x5412) & 0x7FFF;
  }

  function computeVersionInfoBch(version) {
    var d = version << 12;
    var g = 0x1F25;
    for (var i = 5; i >= 0; i--) {
      if ((d & (1 << (i + 12))) !== 0) d ^= (g << i);
    }
    return ((version << 12) | d) & 0x3FFFF;
  }

  function maskMatch(maskId, r, c) {
    switch (maskId) {
      case 0: return ((r + c) % 2) === 0;
      case 1: return (r % 2) === 0;
      case 2: return (c % 3) === 0;
      case 3: return ((r + c) % 3) === 0;
      case 4: return ((Math.floor(r / 2) + Math.floor(c / 3)) % 2) === 0;
      case 5: return (((r * c) % 2) + ((r * c) % 3)) === 0;
      case 6: return ((((r * c) % 2) + ((r * c) % 3)) % 2) === 0;
      case 7: return ((((r + c) % 2) + ((r * c) % 3)) % 2) === 0;
      default: return false;
    }
  }

  function writeFormatInfo(mat, n, maskId) {
    var fmt = computeFormatInfoBch(maskId);
    var coords1 = [
      [8, 0], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 7], [8, 8],
      [7, 8], [5, 8], [4, 8], [3, 8], [2, 8], [1, 8], [0, 8]
    ];
    var coords2 = [
      [n - 1, 8], [n - 2, 8], [n - 3, 8], [n - 4, 8], [n - 5, 8], [n - 6, 8], [n - 7, 8],
      [8, n - 8], [8, n - 7], [8, n - 6], [8, n - 5], [8, n - 4], [8, n - 3], [8, n - 2], [8, n - 1]
    ];
    for (var i = 0; i < 15; i++) {
      var bit = (fmt >> (14 - i)) & 1;
      mat[coords1[i][0] * n + coords1[i][1]] = bit;
      mat[coords2[i][0] * n + coords2[i][1]] = bit;
    }
  }

  function scoreMaskPenalty(mat, n) {
    var score = 0;
    var r, c, run, prev, cur;
    for (r = 0; r < n; r++) {
      run = 1; prev = mat[r * n];
      for (c = 1; c < n; c++) {
        cur = mat[r * n + c];
        if (cur === prev) run++;
        else { if (run >= 5) score += 3 + (run - 5); prev = cur; run = 1; }
      }
      if (run >= 5) score += 3 + (run - 5);
    }
    for (c = 0; c < n; c++) {
      run = 1; prev = mat[c];
      for (r = 1; r < n; r++) {
        cur = mat[r * n + c];
        if (cur === prev) run++;
        else { if (run >= 5) score += 3 + (run - 5); prev = cur; run = 1; }
      }
      if (run >= 5) score += 3 + (run - 5);
    }
    for (r = 0; r < n - 1; r++) {
      for (c = 0; c < n - 1; c++) {
        var v = mat[r * n + c];
        if (v === mat[r * n + c + 1] && v === mat[(r + 1) * n + c] && v === mat[(r + 1) * n + c + 1]) score += 3;
      }
    }
    return score;
  }

  function buildQrMatrix(text) {
    if (!text) return null;
    var bytes = encodeUtf8Bytes(String(text));
    var spec = selectQrVersion(bytes.length);
    if (!spec) return null;
    var dataCw = buildDataCodewords(bytes, spec);
    var bitStream = interleaveBlocks(dataCw, spec);
    var n = 17 + 4 * spec.v;
    var base = new Uint8Array(n * n);
    var isFunc = new Uint8Array(n * n);
    function setFunc(r, c, val) {
      if (r < 0 || r >= n || c < 0 || c >= n) return;
      base[r * n + c] = val ? 1 : 0;
      isFunc[r * n + c] = 1;
    }
    function drawFinder(topR, leftC) {
      var r, c;
      for (r = topR - 1; r <= topR + 7; r++) {
        for (c = leftC - 1; c <= leftC + 7; c++) setFunc(r, c, 0);
      }
      for (r = 0; r < 7; r++) {
        for (c = 0; c < 7; c++) {
          var dark = (r === 0 || r === 6 || c === 0 || c === 6 || (r >= 2 && r <= 4 && c >= 2 && c <= 4));
          setFunc(topR + r, leftC + c, dark ? 1 : 0);
        }
      }
    }
    drawFinder(0, 0);
    drawFinder(0, n - 7);
    drawFinder(n - 7, 0);
    for (var ai = 0; ai < spec.align.length; ai++) {
      for (var aj = 0; aj < spec.align.length; aj++) {
        var cr = spec.align[ai], cc = spec.align[aj];
        if ((cr <= 8 && cc <= 8) || (cr <= 8 && cc >= n - 9) || (cr >= n - 9 && cc <= 8)) continue;
        for (var dr = -2; dr <= 2; dr++) {
          for (var dc = -2; dc <= 2; dc++) {
            setFunc(cr + dr, cc + dc, (Math.abs(dr) === 2 || Math.abs(dc) === 2 || (dr === 0 && dc === 0)) ? 1 : 0);
          }
        }
      }
    }
    for (var t = 8; t <= n - 9; t++) {
      var tDark = (t % 2 === 0) ? 1 : 0;
      setFunc(6, t, tDark);
      setFunc(t, 6, tDark);
    }
    setFunc(n - 8, 8, 1);
    for (var f = 0; f <= 8; f++) { if (f !== 6) { setFunc(8, f, 0); setFunc(f, 8, 0); } }
    for (var f2 = n - 7; f2 <= n - 1; f2++) setFunc(f2, 8, 0);
    for (var f3 = n - 8; f3 <= n - 1; f3++) setFunc(8, f3, 0);
    if (spec.v >= 7) {
      var vInfo = computeVersionInfoBch(spec.v);
      for (var k = 0; k < 18; k++) {
        var vBit = (vInfo >> k) & 1;
        var rowTr = Math.floor(k / 3), colTr = n - 11 + (k % 3);
        setFunc(rowTr, colTr, vBit);
        setFunc(colTr, rowTr, vBit);
      }
    }
    var bitIdx = 0, dir = -1, col = n - 1;
    while (col > 0) {
      if (col === 6) col--;
      for (var step = 0; step < n; step++) {
        var row = (dir === -1) ? (n - 1 - step) : step;
        for (var d = 0; d < 2; d++) {
          var cc2 = col - d;
          if (!isFunc[row * n + cc2]) base[row * n + cc2] = bitIdx < bitStream.length ? bitStream[bitIdx++] : 0;
        }
      }
      col -= 2;
      dir = -dir;
    }
    var bestScore = Infinity, bestMat = null;
    for (var m = 0; m < 8; m++) {
      var cand = new Uint8Array(base);
      for (var mr = 0; mr < n; mr++) {
        for (var mc = 0; mc < n; mc++) {
          if (!isFunc[mr * n + mc] && maskMatch(m, mr, mc)) cand[mr * n + mc] ^= 1;
        }
      }
      writeFormatInfo(cand, n, m);
      var sc = scoreMaskPenalty(cand, n);
      if (sc < bestScore) { bestScore = sc; bestMat = cand; }
    }
    return { n: n, matrix: bestMat };
  }

  function renderQrSvg(text) {
    try {
      var qr = buildQrMatrix(text);
      if (!qr) return null;
      var n = qr.n, mat = qr.matrix, quiet = 4, size = n + quiet * 2;
      var parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + size + ' ' + size + '" class="qr-svg" role="img" aria-label="分享網址 QR Code" shape-rendering="crispEdges">',
        '<rect x="0" y="0" width="' + size + '" height="' + size + '" fill="#ffffff"/>'
      ];
      for (var r = 0; r < n; r++) {
        var c = 0;
        while (c < n) {
          if (mat[r * n + c] === 1) {
            var start = c;
            while (c < n && mat[r * n + c] === 1) c++;
            parts.push('<rect x="' + (start + quiet) + '" y="' + (r + quiet) + '" width="' + (c - start) + '" height="1" fill="#182230"/>');
          } else c++;
        }
      }
      parts.push('</svg>');
      return parts.join('');
    } catch (e) { return null; }
  }

  function escapeIcsText(str) {
    return String(str === null || str === undefined ? '' : str)
      .replace(/\\/g, '\\\\').replace(/\r\n/g, '\\n').replace(/\r/g, '\\n').replace(/\n/g, '\\n')
      .replace(/;/g, '\\;').replace(/,/g, '\\,');
  }

  function makeDtstampUtc() {
    var d = new Date();
    function p2(n) { return n < 10 ? '0' + n : String(n); }
    return String(d.getUTCFullYear()) + p2(d.getUTCMonth() + 1) + p2(d.getUTCDate()) + 'T' +
      p2(d.getUTCHours()) + p2(d.getUTCMinutes()) + p2(d.getUTCSeconds()) + 'Z';
  }

  function buildIcsContent(opts) {
    var cfg = opts || {};
    var dates = Array.isArray(cfg.dates) && cfg.dates.length ? cfg.dates : ['2027-01-19', '2027-01-20', '2027-01-21'];
    var durLabel = dates.length >= 4 ? '4天3夜' : '3天2夜';
    var flightLabel = cfg.flightLabel || '立榮航空 CYI 16:25→17:00 / 回程 15:10→15:45';
    var carLabel = cfg.carLabel || '澎湖機場取還汽車';
    var stayName = cfg.stayName || '澎湖精選冬日旅宿（待定）';
    var tideNote = cfg.tideNote || '請依當日澎管處綠旗時段進入奎壁山摩西分海';
    var isMorningTide = cfg.kuibishanPeriod === 'morning';
    var dtstamp = makeDtstampUtc();
    var d1C = dates[0].replace(/-/g, '');
    var lines = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//Penghu 2027 Trip//Winter Slow Travel//ZH',
      'CALSCALE:GREGORIAN',
      'METHOD:PUBLISH',
      'X-WR-CALNAME:' + escapeIcsText('2027 寒假澎湖慢旅 ' + durLabel),
      'X-WR-TIMEZONE:Asia/Taipei',
      'BEGIN:VTIMEZONE',
      'TZID:Asia/Taipei',
      'BEGIN:STANDARD',
      'TZOFFSETFROM:+0800',
      'TZOFFSETTO:+0800',
      'TZNAME:CST',
      'DTSTART:19700101T000000',
      'END:STANDARD',
      'END:VTIMEZONE'
    ];
    function addEvt(uid, dIso, sHm, eHm, sum, desc, loc) {
      var dc = dIso.replace(/-/g, '');
      lines.push('BEGIN:VEVENT');
      lines.push('UID:' + uid + '-' + d1C + '@penghu2027.local');
      lines.push('DTSTAMP:' + dtstamp);
      lines.push('DTSTART;TZID=Asia/Taipei:' + dc + 'T' + sHm + '00');
      lines.push('DTEND;TZID=Asia/Taipei:' + dc + 'T' + eHm + '00');
      lines.push('SUMMARY:' + escapeIcsText(sum));
      if (desc) lines.push('DESCRIPTION:' + escapeIcsText(desc));
      if (loc) lines.push('LOCATION:' + escapeIcsText(loc));
      lines.push('END:VEVENT');
    }
    addEvt('ph-day1', dates[0], '1500', '2130',
      'Day 1｜虎尾→嘉義→飛抵馬公＋取車＆市區海鮮',
      '交通：' + flightLabel + '\n租車：' + carLabel + '\n住宿：' + stayName + '\n提醒：必帶身分證正本、駕照正本與防風外套！',
      '馬公市區／' + stayName);
    if (dates.length === 3) {
      addEvt('ph-day2', dates[1], '0800', '2100',
        isMorningTide ? 'Day 2｜奎壁山摩西分海(上午)→及林春咖啡→北環西嶼' : 'Day 2｜北環跨海大橋/二崁→奎壁山摩西分海(下午)→市區海鮮',
        tideNote + '\n早餐：文康商圈（北新橋/鐘記）\n北環：跨海大橋、二崁杏仁茶、大菓葉玄武岩、清心或美東芳\n強風備案：澎湖水族館/生活博物館',
        '澎湖湖西奎壁山＋西嶼北環');
    } else {
      addEvt('ph-day2', dates[1], '0830', '2030',
        'Day 2｜北環＋西嶼深度慢遊（水族館/二崁/大菓葉/漁翁島夕陽）',
        '上午逛澎湖水族館或中屯風車→午餐清心飲食店/美東芳→二崁聚落喝熱杏仁茶→大菓葉玄武岩→晚餐市區蒸鍋或包棟聚會',
        '澎湖白沙＆西嶼');
      addEvt('ph-day3', dates[2], '0830', '2030',
        'Day 3｜奎壁山摩西分海＋及林春林投咖啡＋南環看海放空',
        tideNote + '\n接續湖西及林春咖啡館→南環隘門/山水沙灘聽海風→回旅宿或市區採買',
        '澎湖湖西奎壁山＆山水沙灘');
    }
    var lastD = dates[dates.length - 1];
    addEvt('ph-last', lastD, '0830', '1630',
      'Day ' + dates.length + '｜市區古蹟漫步（篤行十村/老街）＋還車返嘉義',
      '篤行十村/中央老街/伴手禮（黑糖糕、干貝醬；限託運10kg+手提7kg）→ 機場還車 → 飛返本島',
      '馬公市區＆澎湖機場 MZG');
    lines.push('END:VCALENDAR');
    return lines.join('\r\n') + '\r\n';
  }

  function downloadIcs(opts, filename) {
    var content = buildIcsContent(opts);
    var safeName = (filename && typeof filename === 'string') ? filename : 'penghu-2027-trip.ics';
    var blob = new Blob([content], { type: 'text/calendar;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = safeName;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      try { document.body.removeChild(a); } catch (e) {}
      try { URL.revokeObjectURL(url); } catch (e) {}
    }, 1000);
  }

  global.PenghuTools = {
    renderQrSvg: renderQrSvg,
    buildIcsContent: buildIcsContent,
    downloadIcs: downloadIcs
  };
})(typeof window !== 'undefined' ? window : globalThis);
"""

SYNC_JS_BLOCK = r"""(function (global) {
  'use strict';

  var DEFAULT_CHANNEL = 'penghu_2027_sync_v2';
  var DEFAULT_STORAGE_KEY = 'penghu_2027_sync_cfg_v2';
  var DEFAULT_ROOM = 'penghu2027';
  var DEFAULT_POLL_MS = 10000;
  var MIN_POLL_MS = 300;
  var PUSH_DEBOUNCE_MS = 400;

  var ROOM_RE = /^[a-zA-Z0-9_-]{2,40}$/;
  var HTTPS_ENDPOINT_RE = /^https:\/\/[^\s]+$/i;
  var LOCAL_HTTP_ENDPOINT_RE = /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?([\/?#][^\s]*)?$/i;

  function isValidEndpoint(url) {
    if (typeof url !== 'string') return false;
    var s = url.trim();
    if (!s) return false;
    if (!HTTPS_ENDPOINT_RE.test(s) && !LOCAL_HTTP_ENDPOINT_RE.test(s)) return false;
    try {
      if (typeof URL === 'function') {
        var parsed = new URL(s);
        if (parsed.protocol === 'https:') return Boolean(parsed.hostname);
        if (parsed.protocol === 'http:') return parsed.hostname === 'localhost' || parsed.hostname === '127.0.0.1';
        return false;
      }
    } catch (e) { return false; }
    return true;
  }

  function validateRoom(room) {
    if (room === null || typeof room === 'undefined') return { ok: true, room: DEFAULT_ROOM };
    var s = String(room).trim();
    if (!s) return { ok: true, room: DEFAULT_ROOM };
    if (!ROOM_RE.test(s)) return { ok: false, error: '房間代碼須為 2–40 碼英數字、底線或連字號' };
    return { ok: true, room: s };
  }

  function clampPollMs(val, fallback) {
    var fb = (typeof fallback === 'number' && isFinite(fallback)) ? fallback : DEFAULT_POLL_MS;
    if (fb < MIN_POLL_MS) fb = MIN_POLL_MS;
    if (val === null || typeof val === 'undefined' || val === '') return Math.round(fb);
    var n = Number(val);
    return isFinite(n) ? Math.max(MIN_POLL_MS, Math.round(n)) : Math.round(fb);
  }

  function parseQueryFragment(raw) {
    var out = {};
    if (!raw || typeof raw !== 'string') return out;
    var s = raw.trim();
    if (!s) return out;
    if (s.charAt(0) === '#' || s.charAt(0) === '?') s = s.slice(1);
    if (s.charAt(0) === '?') s = s.slice(1);
    if (!s) return out;
    var parts = s.split('&');
    for (var i = 0; i < parts.length; i++) {
      var part = parts[i];
      if (!part) continue;
      var eq = part.indexOf('=');
      var rawKey = eq === -1 ? part : part.slice(0, eq);
      var rawVal = eq === -1 ? '' : part.slice(eq + 1);
      try {
        out[decodeURIComponent(rawKey.replace(/\+/g, ' '))] = decodeURIComponent(rawVal.replace(/\+/g, ' '));
      } catch (e) {}
    }
    return out;
  }

  function readUrlSyncParams() {
    var merged = {};
    try {
      var loc = global && global.location ? global.location : null;
      if (loc) {
        var s1 = parseQueryFragment(loc.search || '');
        var s2 = parseQueryFragment(loc.hash || '');
        Object.keys(s1).forEach(function (k) { merged[k] = s1[k]; });
        Object.keys(s2).forEach(function (k) { merged[k] = s2[k]; });
      }
    } catch (e) {}
    return merged;
  }

  function createStorageAdapter(customStorage) {
    var mem = {};
    function get(key) {
      try {
        if (customStorage && typeof customStorage.getItem === 'function') return customStorage.getItem(key);
        if (global && global.localStorage && typeof global.localStorage.getItem === 'function') return global.localStorage.getItem(key);
      } catch (e) {}
      return Object.prototype.hasOwnProperty.call(mem, key) ? mem[key] : null;
    }
    function set(key, val) {
      var strVal = String(val);
      mem[key] = strVal;
      try {
        if (customStorage && typeof customStorage.setItem === 'function') { customStorage.setItem(key, strVal); return; }
        if (global && global.localStorage && typeof global.localStorage.setItem === 'function') global.localStorage.setItem(key, strVal);
      } catch (e) {}
    }
    function remove(key) {
      delete mem[key];
      try {
        if (customStorage && typeof customStorage.removeItem === 'function') { customStorage.removeItem(key); return; }
        if (global && global.localStorage && typeof global.localStorage.removeItem === 'function') global.localStorage.removeItem(key);
      } catch (e) {}
    }
    return { get: get, set: set, remove: remove };
  }

  function uniqueStrings(arr) {
    var out = [], seen = {};
    if (!Array.isArray(arr)) return out;
    for (var i = 0; i < arr.length; i++) {
      var s = String(arr[i] === null || typeof arr[i] === 'undefined' ? '' : arr[i]).trim();
      if (s && !Object.prototype.hasOwnProperty.call(seen, s)) { seen[s] = true; out.push(s); }
    }
    return out;
  }

  function normalizeVoterSlice(raw) {
    var slice = raw && typeof raw === 'object' ? raw : {};
    var votes = {};
    if (slice.votes && typeof slice.votes === 'object' && !Array.isArray(slice.votes)) {
      Object.keys(slice.votes).forEach(function (k) {
        if (typeof slice.votes[k] === 'string' && slice.votes[k]) votes[k] = slice.votes[k];
      });
    }
    var multiPicks = {};
    if (slice.multiPicks && typeof slice.multiPicks === 'object' && !Array.isArray(slice.multiPicks)) {
      Object.keys(slice.multiPicks).forEach(function (mk) {
        if (Array.isArray(slice.multiPicks[mk])) multiPicks[mk] = uniqueStrings(slice.multiPicks[mk]);
      });
    }
    var ts = Number(slice.updatedAt);
    return {
      votes: votes,
      multiPicks: multiPicks,
      nickname: typeof slice.nickname === 'string' ? slice.nickname.trim().slice(0, 32) : '',
      updatedAt: (typeof slice.updatedAt !== 'undefined' && slice.updatedAt !== null && isFinite(ts)) ? ts : 0
    };
  }

  function normalizeVotersMap(rawVoters) {
    var out = {};
    if (!rawVoters || typeof rawVoters !== 'object' || Array.isArray(rawVoters)) return out;
    Object.keys(rawVoters).forEach(function (vid) {
      if (rawVoters[vid] && typeof rawVoters[vid] === 'object') out[vid] = normalizeVoterSlice(rawVoters[vid]);
    });
    return out;
  }

  function normalizeChecklist(rawChecklist) {
    var out = {};
    if (!rawChecklist || typeof rawChecklist !== 'object' || Array.isArray(rawChecklist)) return out;
    Object.keys(rawChecklist).forEach(function (id) {
      var item = rawChecklist[id];
      if (item && typeof item === 'object' && !Array.isArray(item)) {
        var ts = Number(item.updatedAt);
        out[id] = { checked: Boolean(item.checked), updatedAt: isFinite(ts) ? ts : 0 };
      } else if (typeof item === 'boolean') {
        out[id] = { checked: item, updatedAt: 0 };
      }
    });
    return out;
  }

  function createSyncManager(options) {
    var opts = options || {};
    var storageKey = opts.storageKey || DEFAULT_STORAGE_KEY;
    var signalKey = storageKey + '__bc';
    var channelName = opts.channelName || DEFAULT_CHANNEL;
    var store = createStorageAdapter(opts.storage);
    var onMergeRemote = typeof opts.onMergeRemote === 'function' ? opts.onMergeRemote : function () {};
    var onStatusChange = typeof opts.onStatusChange === 'function' ? opts.onStatusChange : function () {};
    var basePollMs = clampPollMs(opts.defaultPollMs, DEFAULT_POLL_MS);
    var defaultEndpoint = (typeof opts.defaultEndpoint === 'string' && isValidEndpoint(opts.defaultEndpoint))
      ? opts.defaultEndpoint.trim()
      : '';

    var instanceId = 'sync_' + Math.random().toString(36).slice(2) + '_' + Date.now();
    var destroyed = false, sessionSeq = 0, pollTimer = null, pushTimer = null, inFlightPull = false;
    var state = { endpoint: '', room: DEFAULT_ROOM, pollMs: basePollMs, mode: 'offline', lastSyncTime: null, lastError: null };
    var lastSeenUpdatedAt = {}, lastSeenChecklist = {}, lastSeenCalcJson = '';
    var pendingVoters = {}, pendingVoterOrder = [], pendingChecklist = null, pendingCalcConfig = null, pendingCalcUpdatedAt = 0;
    var bc = null;

    function getFetch() {
      if (typeof opts.fetch === 'function') return opts.fetch;
      if (global && typeof global.fetch === 'function') return global.fetch.bind(global);
      if (typeof fetch === 'function') return fetch;
      return null;
    }

    function isDocumentHidden() {
      try {
        var doc = global && global.document ? global.document : (typeof document !== 'undefined' ? document : null);
        return Boolean(doc && doc.hidden === true);
      } catch (e) { return false; }
    }

    function emitStatus(extra) {
      var payload = {
        mode: state.mode, endpoint: state.endpoint, room: state.room,
        pollMs: state.pollMs, lastSyncTime: state.lastSyncTime, lastError: state.lastError
      };
      if (extra && typeof extra === 'object') Object.keys(extra).forEach(function (k) { payload[k] = extra[k]; });
      try { onStatusChange(payload); } catch (e) {}
    }

    function persistConfig() {
      if (!state.endpoint) { store.remove(storageKey); return; }
      try { store.set(storageKey, JSON.stringify({ endpoint: state.endpoint, room: state.room, pollMs: state.pollMs })); } catch (e) {}
    }

    function loadPersistedConfig() {
      try {
        var raw = store.get(storageKey);
        if (!raw) return null;
        var parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== 'object') return null;
        if (parsed.disabled === true) return { disabled: true };
        if (!isValidEndpoint(parsed.endpoint)) return null;
        var rRes = validateRoom(parsed.room);
        return { endpoint: parsed.endpoint.trim(), room: rRes.ok ? rRes.room : DEFAULT_ROOM, pollMs: clampPollMs(parsed.pollMs, basePollMs) };
      } catch (e) { return null; }
    }

    function stopPollTimer() { if (pollTimer !== null) { clearInterval(pollTimer); pollTimer = null; } }
    function stopPushTimer() { if (pushTimer !== null) { clearTimeout(pushTimer); pushTimer = null; } }
    function clearPendingPush() {
      stopPushTimer();
      pendingVoters = {}; pendingVoterOrder = []; pendingChecklist = null; pendingCalcConfig = null; pendingCalcUpdatedAt = 0;
    }

    function startPollTimer() {
      stopPollTimer();
      if (destroyed || !state.endpoint || isDocumentHidden()) return;
      pollTimer = setInterval(function () {
        if (destroyed || !state.endpoint || isDocumentHidden()) { stopPollTimer(); return; }
        if (!inFlightPull) pullNow(false);
      }, state.pollMs);
    }

    function processIncomingData(rawData, sourceLabel) {
      var data = rawData && typeof rawData === 'object' ? rawData : {};
      var voters = normalizeVotersMap(data.voters);
      var checklist = normalizeChecklist(data.checklist);
      var calcConfig = (data.calcConfig && typeof data.calcConfig === 'object' && !Array.isArray(data.calcConfig)) ? data.calcConfig : null;
      var calcUpdatedAt = Number(data.calcUpdatedAt) || 0;

      var changedVoters = [];
      Object.keys(voters).forEach(function (vid) {
        var prevTs = Object.prototype.hasOwnProperty.call(lastSeenUpdatedAt, vid) ? lastSeenUpdatedAt[vid] : -1;
        if (voters[vid].updatedAt > prevTs) {
          lastSeenUpdatedAt[vid] = voters[vid].updatedAt;
          changedVoters.push(vid);
        }
      });

      var checklistChanged = false;
      Object.keys(checklist).forEach(function (cid) {
        var item = checklist[cid], ex = lastSeenChecklist[cid];
        if (!ex || item.updatedAt > ex.updatedAt || (item.updatedAt === ex.updatedAt && item.checked !== ex.checked)) {
          lastSeenChecklist[cid] = { checked: item.checked, updatedAt: item.updatedAt };
          checklistChanged = true;
        }
      });

      var calcChanged = false;
      if (calcConfig) {
        var calcJson = JSON.stringify(calcConfig);
        if (calcJson !== lastSeenCalcJson) { lastSeenCalcJson = calcJson; calcChanged = true; }
      }

      var normalized = {
        ok: true, room: data.room || state.room, serverTime: data.serverTime || Date.now(),
        voters: voters, checklist: checklist, calcConfig: calcConfig, calcUpdatedAt: calcUpdatedAt,
        source: sourceLabel || 'cloud'
      };
      if (changedVoters.length > 0 || checklistChanged || calcChanged) {
        try { onMergeRemote(normalized, changedVoters); } catch (e) {}
      }
      return { normalized: normalized, changedVoters: changedVoters, checklistChanged: checklistChanged, calcChanged: calcChanged };
    }

    function pullNow(isManual) {
      if (destroyed || !state.endpoint) return Promise.resolve({ ok: false, offline: true });
      var fetchFn = getFetch();
      if (!fetchFn) {
        state.mode = 'error'; state.lastError = 'Fetch API unavailable';
        emitStatus({ isManual: Boolean(isManual) });
        return Promise.resolve({ ok: false, error: state.lastError });
      }
      var mySeq = sessionSeq;
      var sep = state.endpoint.indexOf('?') === -1 ? '?' : '&';
      var url = state.endpoint + sep + 'room=' + encodeURIComponent(state.room) + '&_=' + Date.now();
      inFlightPull = true;
      if (isManual) { state.mode = 'syncing'; emitStatus({ isManual: true }); }
      return Promise.resolve().then(function () { return fetchFn(url, { method: 'GET' }); })
        .then(function (res) { if (!res || !res.ok) throw new Error('HTTP ' + (res ? res.status : 'error')); return res.json(); })
        .then(function (data) {
          inFlightPull = false;
          if (destroyed || mySeq !== sessionSeq) return { ok: false, cancelled: true };
          if (!data || data.ok === false) throw new Error((data && data.error) || 'Sync server returned error');
          var merged = processIncomingData(data, 'cloud');
          state.lastSyncTime = Date.now(); state.lastError = null; state.mode = 'synced';
          emitStatus({ mode: 'synced', lastSyncTime: state.lastSyncTime, isManual: Boolean(isManual), changedVoters: merged.changedVoters });
          return { ok: true, mode: 'synced', lastSyncTime: state.lastSyncTime, changedVoters: merged.changedVoters, data: merged.normalized };
        })
        .catch(function (err) {
          inFlightPull = false;
          if (destroyed || mySeq !== sessionSeq) return { ok: false, cancelled: true };
          state.mode = 'error'; state.lastError = String(err && err.message ? err.message : err);
          emitStatus({ mode: 'error', error: state.lastError, isManual: Boolean(isManual) });
          return { ok: false, mode: 'error', error: state.lastError };
        });
    }

    function sendPostPayload(payloadObj, mySeq) {
      var fetchFn = getFetch();
      if (!fetchFn || destroyed || !state.endpoint || mySeq !== sessionSeq) return Promise.resolve({ ok: false, offline: true });
      return Promise.resolve().then(function () {
        return fetchFn(state.endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payloadObj) });
      })
        .then(function (res) { if (!res || !res.ok) throw new Error('HTTP ' + (res ? res.status : 'error')); return res.json(); })
        .then(function (data) {
          if (destroyed || mySeq !== sessionSeq) return { ok: false, cancelled: true };
          if (!data || data.ok === false) throw new Error((data && data.error) || 'Push failed');
          var merged = processIncomingData(data, 'cloud');
          state.lastSyncTime = Date.now(); state.lastError = null; state.mode = 'synced';
          emitStatus({ mode: 'synced', lastSyncTime: state.lastSyncTime, changedVoters: merged.changedVoters });
          return { ok: true, data: merged.normalized };
        })
        .catch(function (err) {
          if (destroyed || mySeq !== sessionSeq) return { ok: false, cancelled: true };
          state.mode = 'error'; state.lastError = String(err && err.message ? err.message : err);
          emitStatus({ mode: 'error', error: state.lastError });
          return { ok: false, error: state.lastError };
        });
    }

    function flushScheduledPush() {
      pushTimer = null;
      if (destroyed || !state.endpoint) { clearPendingPush(); return; }
      var voterIds = pendingVoterOrder.slice(), votersSnapshot = pendingVoters,
        checklistSnapshot = pendingChecklist, calcConfigSnapshot = pendingCalcConfig, calcTsSnapshot = pendingCalcUpdatedAt;
      pendingVoters = {}; pendingVoterOrder = []; pendingChecklist = null; pendingCalcConfig = null; pendingCalcUpdatedAt = 0;
      var mySeq = sessionSeq;
      if (!voterIds.length) {
        if (checklistSnapshot || calcConfigSnapshot) {
          var metaBody = { room: state.room };
          if (checklistSnapshot) metaBody.checklist = checklistSnapshot;
          if (calcConfigSnapshot) { metaBody.calcConfig = calcConfigSnapshot; metaBody.calcUpdatedAt = calcTsSnapshot; }
          sendPostPayload(metaBody, mySeq);
        }
        return;
      }
      var chain = Promise.resolve();
      voterIds.forEach(function (vid, idx) {
        chain = chain.then(function () {
          if (destroyed || mySeq !== sessionSeq || !state.endpoint) return;
          var vSlice = votersSnapshot[vid];
          var body = { room: state.room, voterId: vid, voter: vSlice, voters: {} };
          body.voters[vid] = vSlice;
          if (idx === voterIds.length - 1) {
            if (checklistSnapshot) body.checklist = checklistSnapshot;
            if (calcConfigSnapshot) { body.calcConfig = calcConfigSnapshot; body.calcUpdatedAt = calcTsSnapshot; }
          }
          return sendPostPayload(body, mySeq);
        });
      });
    }

    function broadcastLocally(voterId, normalizedSlice, sharedMeta) {
      var delta = { type: 'penghu_sync_delta', senderId: instanceId, room: state.room, voters: {}, sentAt: Date.now() };
      if (voterId && normalizedSlice) delta.voters[voterId] = normalizedSlice;
      if (sharedMeta && typeof sharedMeta === 'object') {
        if (sharedMeta.checklist) delta.checklist = normalizeChecklist(sharedMeta.checklist);
        if (sharedMeta.calcConfig) { delta.calcConfig = sharedMeta.calcConfig; delta.calcUpdatedAt = Number(sharedMeta.calcUpdatedAt) || Date.now(); }
      }
      if (bc) { try { bc.postMessage(delta); } catch (e) {} }
      try { if (global && global.localStorage) global.localStorage.setItem(signalKey, JSON.stringify(delta)); } catch (e) {}
    }

    function handleLocalDeltaMessage(msg) {
      if (destroyed || !msg || typeof msg !== 'object') return;
      if (msg.type !== 'penghu_sync_delta' || msg.senderId === instanceId) return;
      if (msg.room && msg.room !== state.room) return;
      processIncomingData(msg, 'broadcast');
    }

    function schedulePush(voterId, voterSlice, sharedMeta) {
      if (destroyed) return;
      var normalizedSlice = null;
      if (voterId && voterSlice && typeof voterSlice === 'object') {
        normalizedSlice = normalizeVoterSlice(voterSlice);
        if (!normalizedSlice.updatedAt) normalizedSlice.updatedAt = Date.now();
        var curSeen = Object.prototype.hasOwnProperty.call(lastSeenUpdatedAt, voterId) ? lastSeenUpdatedAt[voterId] : -1;
        if (normalizedSlice.updatedAt > curSeen) lastSeenUpdatedAt[voterId] = normalizedSlice.updatedAt;
      }
      if (sharedMeta && typeof sharedMeta === 'object') {
        if (sharedMeta.checklist) {
          var normChk = normalizeChecklist(sharedMeta.checklist);
          Object.keys(normChk).forEach(function (cid) {
            var ex = lastSeenChecklist[cid];
            if (!ex || normChk[cid].updatedAt >= ex.updatedAt) lastSeenChecklist[cid] = normChk[cid];
          });
        }
        if (sharedMeta.calcConfig) lastSeenCalcJson = JSON.stringify(sharedMeta.calcConfig);
      }
      broadcastLocally(voterId, normalizedSlice, sharedMeta);
      if (!state.endpoint) return;
      if (voterId && normalizedSlice) {
        if (pendingVoterOrder.indexOf(voterId) === -1) pendingVoterOrder.push(voterId);
        pendingVoters[voterId] = normalizedSlice;
      }
      if (sharedMeta && typeof sharedMeta === 'object') {
        if (sharedMeta.checklist) {
          if (!pendingChecklist) pendingChecklist = {};
          var nm = normalizeChecklist(sharedMeta.checklist);
          Object.keys(nm).forEach(function (k) { pendingChecklist[k] = nm[k]; });
        }
        if (sharedMeta.calcConfig) {
          pendingCalcConfig = sharedMeta.calcConfig;
          pendingCalcUpdatedAt = Number(sharedMeta.calcUpdatedAt) || Date.now();
        }
      }
      stopPushTimer();
      pushTimer = setTimeout(flushScheduledPush, PUSH_DEBOUNCE_MS);
    }

    function configure(cfg) {
      if (destroyed) return { ok: false, error: 'Sync manager is destroyed' };
      var input = cfg || {};
      var ep = typeof input.endpoint === 'string' ? input.endpoint.trim() : '';
      if (!isValidEndpoint(ep)) return { ok: false, error: '同步網址須為 https:// 或 http://localhost / http://127.0.0.1' };
      var roomRes = validateRoom(typeof input.room !== 'undefined' ? input.room : state.room);
      if (!roomRes.ok) return { ok: false, error: roomRes.error };
      var nextPoll = (typeof input.pollMs !== 'undefined' && input.pollMs !== null && input.pollMs !== '')
        ? clampPollMs(input.pollMs, state.pollMs) : state.pollMs;
      sessionSeq += 1; clearPendingPush(); stopPollTimer();
      if (roomRes.room !== state.room || ep !== state.endpoint) {
        lastSeenUpdatedAt = {}; lastSeenChecklist = {}; lastSeenCalcJson = '';
      }
      state.endpoint = ep; state.room = roomRes.room; state.pollMs = nextPoll; state.lastError = null; state.mode = 'syncing';
      persistConfig(); startPollTimer();
      var pullPromise = pullNow(true);
      var ret = { ok: true, endpoint: state.endpoint, room: state.room, pollMs: state.pollMs };
      Object.defineProperty(ret, 'then', { enumerable: false, configurable: true, value: function (a, b) { return pullPromise.then(a, b); } });
      Object.defineProperty(ret, 'catch', { enumerable: false, configurable: true, value: function (b) { return pullPromise.catch(b); } });
      return ret;
    }

    function disconnect() {
      sessionSeq += 1; clearPendingPush(); stopPollTimer();
      state.endpoint = ''; state.room = DEFAULT_ROOM; state.lastSyncTime = null; state.lastError = null; state.mode = 'offline';
      lastSeenUpdatedAt = {}; lastSeenChecklist = {}; lastSeenCalcJson = '';
      if (defaultEndpoint) { try { store.set(storageKey, JSON.stringify({ disabled: true })); } catch (e) {} }
      else store.remove(storageKey);
      emitStatus({ mode: 'offline' });
      return { ok: true, mode: 'offline' };
    }

    function buildSyncParams() {
      if (!state.endpoint) return '';
      if (defaultEndpoint && state.endpoint === defaultEndpoint && state.room === DEFAULT_ROOM) return '';
      return 'sync=' + encodeURIComponent(state.endpoint) + '&room=' + encodeURIComponent(state.room);
    }

    function getState() {
      return {
        endpoint: state.endpoint, room: state.room, pollMs: state.pollMs, mode: state.mode,
        lastSyncTime: state.lastSyncTime, lastError: state.lastError, isConfigured: Boolean(state.endpoint)
      };
    }

    function onStorageEvent(ev) {
      try {
        if (!ev || (ev.key !== signalKey && ev.key !== storageKey) || !ev.newValue) return;
        handleLocalDeltaMessage(JSON.parse(ev.newValue));
      } catch (e) {}
    }

    function onVisibilityChange() {
      if (destroyed) return;
      if (isDocumentHidden()) stopPollTimer();
      else if (state.endpoint) { startPollTimer(); if (!inFlightPull) pullNow(false); }
    }

    function onWindowFocus() {
      if (!destroyed && state.endpoint && !isDocumentHidden() && !inFlightPull) pullNow(false);
    }

    try {
      var BC = (global && typeof global.BroadcastChannel === 'function') ? global.BroadcastChannel : (typeof BroadcastChannel === 'function' ? BroadcastChannel : null);
      if (BC) { bc = new BC(channelName); bc.onmessage = function (ev) { handleLocalDeltaMessage(ev ? ev.data : null); }; }
    } catch (e) { bc = null; }
    try {
      if (global && typeof global.addEventListener === 'function') {
        global.addEventListener('storage', onStorageEvent);
        global.addEventListener('focus', onWindowFocus);
      }
      var docObj = global && global.document ? global.document : (typeof document !== 'undefined' ? document : null);
      if (docObj && typeof docObj.addEventListener === 'function') docObj.addEventListener('visibilitychange', onVisibilityChange);
    } catch (e) {}

    var saved = loadPersistedConfig();
    var urlParams = readUrlSyncParams();
    if (saved && !saved.disabled) { state.endpoint = saved.endpoint; state.room = saved.room; state.pollMs = saved.pollMs; }
    else if (!saved && defaultEndpoint) state.endpoint = defaultEndpoint;

    var shouldPersistFromUrl = false;
    if (urlParams.sync && isValidEndpoint(urlParams.sync)) { state.endpoint = urlParams.sync.trim(); shouldPersistFromUrl = true; }
    if (typeof urlParams.room === 'string' && urlParams.room.trim()) {
      var urlRoomRes = validateRoom(urlParams.room);
      if (urlRoomRes.ok) { state.room = urlRoomRes.room; if (state.endpoint) shouldPersistFromUrl = true; }
    }
    if (shouldPersistFromUrl && state.endpoint) persistConfig();

    if (state.endpoint) {
      state.mode = 'syncing';
      startPollTimer();
      setTimeout(function () { if (!destroyed && state.endpoint) pullNow(false); }, 0);
    } else {
      state.mode = 'offline';
    }

    function destroy() {
      if (destroyed) return;
      destroyed = true; sessionSeq += 1; clearPendingPush(); stopPollTimer();
      try { if (bc) bc.close(); } catch (e) {}
      try {
        if (global && typeof global.removeEventListener === 'function') {
          global.removeEventListener('storage', onStorageEvent);
          global.removeEventListener('focus', onWindowFocus);
        }
        var docObj2 = global && global.document ? global.document : (typeof document !== 'undefined' ? document : null);
        if (docObj2 && typeof docObj2.removeEventListener === 'function') docObj2.removeEventListener('visibilitychange', onVisibilityChange);
      } catch (e) {}
    }

    return {
      configure: configure, disconnect: disconnect, pullNow: pullNow, schedulePush: schedulePush,
      getState: getState, buildSyncParams: buildSyncParams, destroy: destroy, isValidEndpoint: isValidEndpoint
    };
  }

  global.PenghuSync = { DEFAULT_ROOM: DEFAULT_ROOM, createSyncManager: createSyncManager, isValidEndpoint: isValidEndpoint, validateRoom: validateRoom };
})(typeof window !== 'undefined' ? window : globalThis);
"""

SITE_ICONS: dict[str, str] = {
    "map": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>',
    "vote": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "calc": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>',
    "check": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
    "plus": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "ok": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>',
    "sun": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32l1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32l1.41-1.41"/></svg>',
    "wind": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.7 7.7a2.5 2.5 0 1 1 1.8 4.3H2"/><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/></svg>',
    "sync": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>',
    "link": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
    "copy": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
    "share": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>',
    "calendar": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "arrow": '<svg class="ui-ico m-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>',
    "user": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
    "download": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "trash": '<svg class="ui-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>',
}

SITE_CSS_BLOCK = r"""
    :root {
      color-scheme: light;
      --bg: #F7F5F0;
      --surface: #FFFFFF;
      --surface-alt: #F2EFE9;
      --border: #E5DFD5;
      --border-strong: #C9C0B0;
      --line: var(--border);
      --line-strong: var(--border-strong);
      --primary: #0F4C5C;
      --primary-dark: #0A3844;
      --primary-soft: #EAF3F5;
      --accent: var(--primary);
      --accent-hover: var(--primary-dark);
      --accent-soft: var(--primary-soft);
      --accent-line: rgba(15, 76, 92, 0.28);
      --terra: #C86D51;
      --terra-soft: #FDF3EF;
      --teal: var(--primary);
      --teal-deep: var(--primary-dark);
      --teal-soft: var(--primary-soft);
      --basalt: #0D3540;
      --slate: #17262E;
      --ink: #17262E;
      --ink-muted: #52646E;
      --amber: #B7791F;
      --amber-soft: #FEF8EC;
      --rose: #B83B3B;
      --rose-soft: #FDF0F0;
      --ok: #2E6F5E;
      --ok-soft: #EDF6F2;
      --v1: #0F4C5C;
      --v2: #B6524A;
      --v3: #2E6F5E;
      --v4: #6B5B45;
      --v5: #3E5C8A;
      --v6: #8B4A6B;
      --v7: #7A6320;
      --v8: #2C6E7A;
      --font-sans: "PingFang TC", "Plus Jakarta Sans", "Noto Sans TC", -apple-system, BlinkMacSystemFont, "Microsoft JhengHei", sans-serif;
      --font-serif: "Noto Serif TC", "Songti TC", "PMingLiU", Georgia, serif;
      --r-lg: 20px;
      --r-md: 14px;
      --r-sm: 10px;
      --radius: var(--r-md);
      --shadow-sm: 0 2px 10px rgba(23, 38, 46, 0.04);
      --shadow-md: 0 12px 32px rgba(15, 76, 92, 0.09);
      --shadow-hover: 0 12px 26px rgba(15, 76, 92, 0.1);
      --m-ease: cubic-bezier(0.2, 0.8, 0.2, 1);
      --m-ease-enter: cubic-bezier(0.22, 1, 0.36, 1);
    }

    *, *::before, *::after { box-sizing: border-box; }
    html { font-size: 16px; -webkit-text-size-adjust: 100%; }
    body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 1rem;
      line-height: 1.62;
      overflow-x: clip;
      -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3, h4 { text-wrap: balance; letter-spacing: -0.015em; }
    p, li, .section-desc { text-wrap: pretty; }
    .tabular { font-variant-numeric: tabular-nums; }
    code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.88em;
      background: var(--surface-alt);
      color: var(--ink);
      padding: 0.1em 0.42em;
      border-radius: 6px;
    }

    .ui-ico {
      width: 1.05em;
      height: 1.05em;
      flex: 0 0 auto;
      display: inline-block;
      vertical-align: -0.15em;
    }

    .skip-link {
      position: fixed;
      left: 16px;
      top: -120px;
      z-index: 300;
      padding: 10px 16px;
      border-radius: 999px;
      background: var(--primary-dark);
      color: #FFFFFF;
      font-size: 0.9rem;
      font-weight: 700;
      text-decoration: none;
    }
    .skip-link:focus { top: 12px; outline: 2px solid var(--primary); outline-offset: 2px; }

    :where(a, button, summary, input, select, textarea, [tabindex]):focus-visible {
      outline: 2px solid var(--primary);
      outline-offset: 2px;
      transition: none;
    }

    .wrap {
      max-width: 1040px;
      margin: 0 auto;
      padding: 16px 16px calc(68px + env(safe-area-inset-bottom));
    }

    .no-js-banner {
      background: var(--amber-soft);
      color: #5C3D0E;
      padding: 10px 16px;
      font-size: 0.88rem;
      text-align: center;
      border-bottom: 1px solid #E5C88B;
    }
    .js-ready .no-js-banner { display: none; }

    /* === Editorial Photo Hero (Sister-Site Kenting Aesthetic) === */
    .hero-wrap {
      padding: 14px 16px 0;
      max-width: 1040px;
      margin: 0 auto;
    }
    .hero {
      position: relative;
      border-radius: 24px;
      overflow: hidden;
      min-block-size: 330px;
      display: flex;
      align-items: flex-end;
      box-shadow: var(--shadow-md);
      background: #0D3540;
    }
    .hero-img {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 48%;
      transition: transform 0.6s var(--m-ease);
    }
    @media (hover: hover) and (pointer: fine) {
      .hero:hover .hero-img { transform: scale(1.02); }
    }
    .hero-scrim {
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(10, 32, 42, 0.24) 0%, rgba(10, 34, 44, 0.58) 44%, rgba(8, 25, 34, 0.90) 100%);
    }
    .hero-content {
      position: relative;
      z-index: 2;
      padding: clamp(22px, 4vw, 32px) clamp(18px, 3vw, 26px) clamp(20px, 3vw, 26px);
      color: #FFFFFF;
      width: 100%;
      max-width: 820px;
    }
    html.m-enter:not(.m-enter-done) .hero[data-enter] .hero-content {
      opacity: 0;
      transform: translateY(12px);
    }
    .hero.is-entering .hero-content {
      animation: heroFadeUp 700ms var(--m-ease-enter) both;
    }
    @keyframes heroFadeUp {
      from { opacity: 0; transform: translateY(12px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .hero-kicker {
      margin: 0 0 8px;
      font-size: 0.8125rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: rgba(255, 255, 255, 0.88);
      text-transform: uppercase;
    }
    .hero-title {
      margin: 0 0 8px;
      font-family: var(--font-serif);
      font-size: clamp(1.75rem, 1.2rem + 2.2vw, 2.75rem);
      font-weight: 700;
      line-height: 1.18;
      letter-spacing: -0.02em;
      color: #FFFFFF;
    }
    .hero-sub {
      margin: 0 0 16px;
      font-size: 0.98rem;
      line-height: 1.58;
      color: rgba(255, 255, 255, 0.92);
      max-width: 58ch;
    }
    .hero-meta-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }
    .hero-chip {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-block-size: 34px;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.25);
      font-size: 0.8125rem;
      font-weight: 600;
      color: #FFFFFF;
      backdrop-filter: blur(6px);
    }
    .hero-cta-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }
    .hero-btn-primary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 7px;
      min-block-size: 44px;
      padding: 10px 18px;
      border-radius: 999px;
      border: 0;
      background: #FFFFFF;
      color: var(--primary-dark);
      font-family: inherit;
      font-size: 0.9rem;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.16);
      transition: transform 150ms var(--m-ease), background-color 150ms var(--m-ease);
    }
    .hero-btn-ghost {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 7px;
      min-block-size: 44px;
      padding: 10px 16px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.34);
      color: #FFFFFF;
      font-family: inherit;
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
      transition: transform 150ms var(--m-ease), background-color 150ms var(--m-ease);
    }
    @media (hover: hover) and (pointer: fine) {
      .hero-btn-primary:hover { background: var(--primary-soft); transform: translateY(-1px); }
      .hero-btn-ghost:hover { background: rgba(255, 255, 255, 0.24); transform: translateY(-1px); }
    }
    .hero-btn-primary:active, .hero-btn-ghost:active { transform: translateY(1px) scale(0.985); }

    /* === Sticky Opaque Hairline Nav + Sliding Indicator === */
    .sticky-nav {
      position: sticky;
      top: 0;
      z-index: 100;
      background: var(--bg);
      border-bottom: 1px solid var(--border);
      padding: 0 16px;
      margin-top: 10px;
    }
    .nav-inner {
      max-width: 1040px;
      margin: 0 auto;
      min-block-size: 54px;
      display: flex;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
    }
    .nav-brand-mini {
      display: none;
      font-family: var(--font-serif);
      font-weight: 700;
      font-size: 0.96rem;
      color: var(--ink);
      white-space: nowrap;
    }
    .tab-bar {
      position: relative;
      display: flex;
      gap: 4px;
      flex: 1 1 auto;
      min-width: 0;
      overflow-x: auto;
      max-width: 100%;
      scrollbar-width: none;
    }
    .tab-bar::-webkit-scrollbar { display: none; }
    .tab-btn {
      min-block-size: 52px;
      padding: 8px 14px;
      border: 0;
      background: transparent;
      color: var(--ink-muted);
      font-family: inherit;
      font-size: 0.92rem;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: color 150ms var(--m-ease);
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn[aria-selected="true"] { color: var(--primary); }
    .tab-count-badge {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 24px;
      padding: 1px 7px;
      border-radius: 999px;
      background: var(--surface-alt);
      color: var(--ink-muted);
      font-size: 0.75rem;
      font-weight: 700;
    }
    .tab-btn[aria-selected="true"] .tab-count-badge {
      background: var(--primary);
      color: #FFFFFF;
    }
    .tab-indicator {
      position: absolute;
      left: 0;
      bottom: 0;
      width: 1px;
      height: 2.5px;
      background: var(--primary);
      transform-origin: 0 50%;
      transform: translate3d(0, 0, 0) scaleX(0);
      transition: transform 240ms var(--m-ease-enter);
      pointer-events: none;
    }
    .sync-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 0.8125rem;
      font-weight: 700;
      padding: 5px 11px;
      border-radius: 999px;
      background: var(--ok-soft);
      color: var(--ok);
      border: 1px solid rgba(46, 111, 94, 0.25);
      white-space: nowrap;
    }
    .sync-badge::before {
      content: "";
      width: 7px;
      height: 7px;
      border-radius: 999px;
      background: var(--ok);
      flex-shrink: 0;
    }
    .sync-badge.error {
      background: var(--rose-soft);
      color: var(--rose);
      border-color: rgba(184, 59, 59, 0.25);
    }
    .sync-badge.error::before { background: var(--rose); }
    .sync-badge.offline {
      background: var(--surface-alt);
      color: var(--ink-muted);
      border-color: var(--border);
    }
    .sync-badge.offline::before { background: var(--ink-muted); }

    /* === Story Cards (First-Impression Mood) === */
    .story-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .story-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--r-lg);
      padding: 18px;
      box-shadow: var(--shadow-sm);
      display: flex;
      flex-direction: column;
      gap: 6px;
      transition: transform 180ms var(--m-ease), border-color 180ms var(--m-ease), box-shadow 180ms var(--m-ease);
    }
    .story-num {
      font-size: 0.78rem;
      font-weight: 800;
      letter-spacing: 0.08em;
      color: var(--terra);
    }
    .story-card h3 {
      margin: 0;
      font-family: var(--font-serif);
      font-size: 1.06rem;
      font-weight: 700;
      line-height: 1.35;
      color: var(--ink);
    }
    .story-card p {
      margin: 0;
      font-size: 0.9rem;
      line-height: 1.58;
      color: var(--ink-muted);
    }

    /* === Panels, Cards & Editorial Rhythm === */
    .panel { padding-top: 4px; }
    .panel[hidden] { display: none; }
    #calc-card, #route-map-card, #vote-voter-bar, #vote-progress-box { scroll-margin-top: 68px; }

    .rule-strip {
      border-left: 3px solid var(--primary);
      padding: 8px 0 8px 14px;
      font-size: 0.92rem;
      color: var(--ink);
      margin-bottom: 16px;
    }
    .rule-strip strong { color: var(--ink); }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--r-lg);
      padding: clamp(18px, 2.5vw, 26px);
      margin-bottom: 18px;
      box-shadow: var(--shadow-sm);
    }
    .section-tag {
      font-size: 0.8125rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      color: var(--terra);
      margin: 0 0 4px;
    }
    .card h2 {
      margin: 0 0 6px;
      font-family: var(--font-serif);
      font-size: clamp(1.24rem, 1.08rem + 0.65vw, 1.56rem);
      font-weight: 700;
      color: var(--ink);
    }
    .section-desc {
      margin: 0 0 16px;
      color: var(--ink-muted);
      font-size: 0.96rem;
      max-width: 62ch;
    }

    .alert-box {
      background: var(--amber-soft);
      border: 1px solid #E5C88B;
      border-left: 3px solid var(--amber);
      padding: 12px 14px;
      border-radius: var(--r-sm);
      font-size: 0.92rem;
      color: #5C3D0E;
      margin-bottom: 14px;
    }
    .alert-danger {
      background: var(--rose-soft);
      border-color: #EBC2C2;
      border-left-color: var(--rose);
      color: #721E1E;
    }

    .vote-lock-notice { margin: 0 0 12px; padding: 10px 14px; border-radius: 12px; background: #FFF4E5; color: #7A4A12; border: 1px solid #F0C48A; font-weight: 600; font-size: 0.92rem; }
    #vote-form.is-locked .vote-opt { opacity: 0.55; cursor: not-allowed; }
    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); gap: 14px; }
    .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap: 14px; }

    /* === Unified Buttons & Controls === */
    .btn, .action-btn, .btn-pick-stay, .primary-btn, .secondary-btn {
      min-block-size: 44px;
      padding: 9px 16px;
      border-radius: var(--r-sm);
      font-family: inherit;
      font-size: 0.92rem;
      font-weight: 700;
      cursor: pointer;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 7px;
      transition: background-color 150ms var(--m-ease), border-color 150ms var(--m-ease), color 150ms var(--m-ease), transform 150ms var(--m-ease);
    }
    .btn--primary, .action-btn.primary, .primary-btn {
      background: var(--primary);
      border-color: var(--primary);
      color: #FFFFFF;
    }
    .action-btn.danger {
      background: var(--rose-soft);
      border-color: rgba(184, 59, 59, 0.28);
      color: var(--rose);
    }
    .btn-pick-stay {
      background: var(--primary-soft);
      border-color: var(--accent-line);
      color: var(--primary-dark);
      font-size: 0.88rem;
    }
    .m-arrow { transition: transform 150ms var(--m-ease); }
    @media (hover: hover) and (pointer: fine) {
      .btn:hover, .action-btn:hover, .btn-pick-stay:hover, .primary-btn:hover, .secondary-btn:hover { transform: translateY(-1px); }
      .btn--primary:hover, .action-btn.primary:hover, .primary-btn:hover {
        background: var(--primary-dark);
        border-color: var(--primary-dark);
      }
      .action-btn:hover, .secondary-btn:hover {
        background: var(--surface-alt);
        border-color: var(--ink-muted);
      }
      .action-btn.danger:hover { background: #F8DFDF; border-color: var(--rose); }
      .btn-pick-stay:hover { background: #D7E8EC; border-color: var(--primary); }
      .btn:hover .m-arrow, .action-btn:hover .m-arrow { transform: translateX(3px); }
      .stay-card:hover, .story-card:hover {
        transform: translateY(-2px);
        border-color: var(--border-strong);
        box-shadow: var(--shadow-hover);
      }
    }
    .btn:active, .action-btn:active, .btn-pick-stay:active, .primary-btn:active, .secondary-btn:active {
      transform: translateY(1px) scale(0.985);
      transition-duration: 90ms;
    }

    .ctrl-group { margin-bottom: 14px; }
    .ctrl-label {
      display: block;
      font-size: 0.86rem;
      font-weight: 700;
      color: var(--ink-muted);
      margin-bottom: 6px;
    }
    .seg-row { display: flex; flex-wrap: wrap; gap: 8px; }
    .seg-btn, .filter-btn {
      min-block-size: 44px;
      padding: 8px 14px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--ink);
      font-family: inherit;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: background-color 150ms var(--m-ease), border-color 150ms var(--m-ease), color 150ms var(--m-ease), transform 90ms var(--m-ease);
    }
    .seg-btn:hover, .filter-btn:hover { background: #E7E2D8; }
    .seg-btn:active, .filter-btn:active { transform: scale(0.985); }
    .seg-btn.active, .filter-btn.active {
      background: var(--primary);
      color: #FFFFFF;
      border-color: var(--primary);
    }
    select.ui-select, input.sync-input {
      width: 100%;
      min-block-size: 46px;
      padding: 9px 12px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      font-family: inherit;
      font-size: 1rem;
    }

    /* Quick In-Page Jump Strip */
    .quick-jump-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
    }
    .jump-chip {
      min-block-size: 38px;
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--primary-dark);
      font-family: inherit;
      font-size: 0.84rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: background-color 150ms var(--m-ease), border-color 150ms var(--m-ease);
    }
    .jump-chip:hover { background: var(--primary-soft); border-color: var(--accent-line); }

    /* === Single Dark Contrast Budget Hero === */
    .budget-hero {
      background: var(--basalt);
      color: #FFFFFF;
      border-radius: var(--r-md);
      padding: 18px 20px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      margin: 14px 0 18px;
    }
    .budget-hero .ctrl-label { color: rgba(255, 255, 255, 0.78); margin-bottom: 4px; }
    .budget-big {
      font-size: clamp(1.7rem, 1.35rem + 1.2vw, 2.25rem);
      font-weight: 800;
      color: #FFFFFF;
      line-height: 1.12;
      letter-spacing: -0.02em;
    }
    .budget-group-val { font-size: 1.32rem; font-weight: 800; color: #B4E0DF; }

    .table-scroll {
      overflow-x: auto;
      max-width: 100%;
      -webkit-overflow-scrolling: touch;
      border-radius: var(--r-sm);
    }
    .budget-table, .tide-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.92rem;
    }
    .budget-table th, .budget-table td,
    .tide-table th, .tide-table td {
      padding: 11px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }
    .budget-table th, .tide-table th {
      font-size: 0.8125rem;
      font-weight: 700;
      color: var(--ink-muted);
      background: var(--surface-alt);
      text-wrap: balance;
    }
    .budget-table tbody tr:hover, .tide-table tbody tr:hover { background: var(--bg); }
    .budget-table td:last-child { text-align: right; font-weight: 700; white-space: nowrap; }
    .tide-row-prime { background: var(--primary-soft); }
    .tide-row-prime td { font-weight: 600; }

    /* === Stays Cards === */
    .stay-card {
      border: 1px solid var(--border);
      border-radius: var(--r-md);
      padding: 16px;
      background: var(--surface);
      display: flex;
      flex-direction: column;
      gap: 9px;
      transition: transform 180ms var(--m-ease), border-color 180ms var(--m-ease), box-shadow 180ms var(--m-ease);
    }
    .stay-card.is-top3 { border-top: 3px solid var(--primary); }
    .stay-card.selected {
      border: 2px solid var(--primary);
      background: #F4FAFB;
      box-shadow: var(--shadow-md);
    }
    .stay-head { display: flex; gap: 6px; flex-wrap: wrap; }
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 0.8125rem;
      font-weight: 600;
      line-height: 1.3;
    }
    .badge-top3 { background: var(--primary); color: #FFFFFF; }
    .badge-track { background: var(--primary-soft); color: var(--primary-dark); }
    .badge-tier { background: var(--surface-alt); color: var(--ink); }
    .badge-ok { background: var(--ok-soft); color: var(--ok); }
    .badge-warn { background: var(--rose-soft); color: var(--rose); }

    .stay-card h3 {
      margin: 0;
      font-family: var(--font-serif);
      font-size: 1.12rem;
      color: var(--ink);
    }
    .stay-tagline { margin: 0; font-size: 0.9rem; font-weight: 700; color: var(--primary); }
    .stay-meta, .stay-note { margin: 0; font-size: 0.88rem; color: var(--ink-muted); }
    .stay-price {
      margin: 0;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      font-size: 0.92rem;
      color: var(--ink);
    }
    .stay-v16-box {
      border-top: 1px solid var(--border);
      padding-top: 8px;
      font-size: 0.86rem;
      color: var(--ink);
      line-height: 1.55;
      display: grid;
      gap: 4px;
    }
    .stay-v16-box strong { color: var(--ink); }
    .stay-links { display: flex; flex-wrap: wrap; gap: 8px; margin-top: auto; padding-top: 6px; }
    .stay-links a {
      min-block-size: 44px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 8px 13px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      text-decoration: none;
      font-size: 0.88rem;
      font-weight: 600;
      transition: background-color 150ms var(--m-ease), transform 150ms var(--m-ease);
    }
    @media (hover: hover) and (pointer: fine) {
      .stay-links a:hover { background: var(--surface-alt); transform: translateY(-1px); }
    }
    .stay-links a:active { transform: translateY(1px) scale(0.985); }

    /* === Collapsible Guides & Mini Cards === */
    .v16-details { padding: 14px 20px; }
    details summary {
      cursor: pointer;
      font-weight: 700;
      min-block-size: 44px;
      display: flex;
      align-items: center;
    }
    .v16-details > summary {
      list-style: none;
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 1rem;
      font-weight: 700;
      color: var(--ink);
    }
    .v16-details > summary::-webkit-details-marker { display: none; }
    .v16-details > summary::before {
      content: "▸";
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 26px;
      height: 26px;
      border-radius: 999px;
      background: var(--surface-alt);
      color: var(--ink);
      font-size: 0.85rem;
      flex-shrink: 0;
      transition: transform 200ms var(--m-ease);
    }
    .v16-details[open] > summary::before { transform: rotate(90deg); background: var(--primary-soft); color: var(--primary-dark); }
    .v16-details-body {
      padding-top: 14px;
      border-top: 1px solid var(--border);
      margin-top: 10px;
      display: grid;
      gap: 14px;
    }
    .v16-mini-card {
      border: 1px solid var(--border);
      border-radius: var(--r-sm);
      padding: 13px 14px;
      background: var(--bg);
      display: grid;
      gap: 5px;
      font-size: 0.9rem;
    }
    .v16-mini-card h3 { margin: 0; font-size: 1rem; color: var(--ink); }
    .v16-chip-row { display: flex; flex-wrap: wrap; gap: 8px; }
    .v16-chip {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: var(--r-sm);
      padding: 6px 10px;
      font-size: 0.86rem;
      font-weight: 600;
    }

    /* === Route Map & Itinerary === */
    .tide-quick-bar {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: var(--r-md);
      padding: 14px 16px;
      margin-bottom: 16px;
    }
    .tide-quick-bar .ctrl-group { margin-bottom: 0; }
    .route-toolbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 12px;
    }
    .weather-toggle {
      display: inline-flex;
      flex-wrap: wrap;
      gap: 4px;
      padding: 4px;
      background: var(--surface-alt);
      border-radius: var(--r-sm);
      border: 1px solid var(--border);
    }
    .weather-btn {
      min-block-size: 40px;
      padding: 7px 14px;
      border-radius: 7px;
      border: 0;
      background: transparent;
      color: var(--ink);
      font-family: inherit;
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: background-color 150ms var(--m-ease), color 150ms var(--m-ease);
    }
    .weather-btn.active[data-weather-mode="sunny"] { background: var(--primary); color: #FFFFFF; }
    .weather-btn.active[data-weather-mode="windy"] { background: var(--basalt); color: #FFFFFF; }
    .day-pills { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; }
    .day-pill {
      min-block-size: 44px;
      padding: 7px 14px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      font-family: inherit;
      font-size: 0.88rem;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 150ms var(--m-ease), color 150ms var(--m-ease);
    }
    .day-pill:hover { background: var(--surface-alt); }
    .day-pill.active { background: var(--primary); border-color: var(--primary); color: #FFFFFF; font-weight: 700; }

    .zone-legend { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 12px; font-size: 0.8125rem; align-items: center; }
    .zone-pill {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 10px;
      border-radius: 999px;
      font-weight: 600;
      border: 1px solid rgba(23, 38, 46, 0.1);
    }
    .zone-dot { width: 9px; height: 9px; border-radius: 999px; display: inline-block; flex-shrink: 0; }

    .route-map-stage {
      position: relative;
      isolation: isolate;
      z-index: 1;
      width: 100%;
      height: clamp(360px, 56vh, 520px);
      border: 1px solid var(--border-strong);
      border-radius: var(--r-md);
      overflow: hidden;
      background: #E0F2FE;
    }
    #route-leaflet-map { width: 100%; height: 100%; }
    .svg-map-wrap {
      width: 100%;
      height: 100%;
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(180deg, #E0F2FE 0%, #ECFEFF 100%);
    }
    .svg-map-wrap[hidden], #route-leaflet-map[hidden] { display: none; }
    .route-svg { width: 100%; height: 100%; display: block; touch-action: manipulation; }
    .svg-stop-btn { cursor: pointer; }
    .svg-popup-card {
      position: absolute;
      left: 10px;
      right: 10px;
      bottom: 10px;
      z-index: 20;
      background: rgba(255, 255, 255, 0.98);
      border: 1px solid var(--border-strong);
      border-radius: var(--r-sm);
      padding: 12px 14px;
      box-shadow: var(--shadow-md);
      font-size: 0.88rem;
      max-height: 55%;
      overflow-y: auto;
    }
    .svg-popup-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 4px; }
    .svg-popup-close {
      min-width: 44px;
      min-height: 44px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border);
      background: var(--surface-alt);
      font-weight: 700;
      cursor: pointer;
      flex-shrink: 0;
    }
    .leaflet-div-pin { background: transparent; border: 0; }
    .map-pin-badge {
      width: 28px; height: 28px; border-radius: 999px; color: #fff;
      display: flex; align-items: center; justify-content: center;
      font-weight: 800; font-size: 13px; border: 2px solid #fff;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.35);
    }
    .map-pin-hub {
      padding: 2px 7px; border-radius: 999px; background: var(--basalt); color: #fff;
      font-size: 11px; font-weight: 700; border: 2px solid #fff; white-space: nowrap;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.3); display: inline-flex; align-items: center; gap: 3px;
    }
    .map-pin-hub-sm {
      width: 24px; height: 24px; border-radius: 999px; background: #334155; color: #fff;
      font-size: 12px; font-weight: 700; border: 2px solid #fff;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.3); display: flex; align-items: center; justify-content: center;
    }
    .map-day-bar {
      margin-top: 14px;
      padding: 13px 15px;
      border-radius: var(--r-sm);
      background: var(--bg);
      border: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .timeline-day {
      border-left: 2px solid var(--primary);
      padding-left: 16px;
      margin-bottom: 20px;
    }
    .timeline-day:last-child { margin-bottom: 0; }
    .timeline-day-head {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 6px;
    }
    .timeline-day h3 { margin: 0; font-family: var(--font-serif); font-size: 1.14rem; color: var(--ink); }
    .stop-list { display: grid; gap: 8px; margin-top: 10px; }
    .stop-item {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: flex-start;
      justify-content: space-between;
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: var(--r-sm);
      background: var(--bg);
    }
    .stop-main { display: flex; gap: 10px; align-items: flex-start; flex: 1; min-width: min(100%, 220px); }
    .stop-num-badge {
      width: 28px; height: 28px; border-radius: 999px; color: #fff; font-weight: 800; font-size: 13px;
      display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px;
    }
    .stop-actions { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
    .mini-btn {
      min-block-size: 42px;
      padding: 6px 12px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      text-decoration: none;
      font-family: inherit;
      font-size: 0.84rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: background-color 140ms var(--m-ease);
    }
    .mini-btn:hover { background: var(--surface-alt); }
    .spot-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      padding: 12px 0;
      border-bottom: 1px solid var(--border);
    }
    .spot-row:last-child { border-bottom: 0; }

    /* === Open Friend Join Bar (Kenting-Style Unlimited Friends + Color Swatches) === */
    .voter-bar {
      margin-bottom: 14px;
      padding: 14px 16px;
      border-radius: var(--r-md);
      background: var(--surface);
      border: 1px solid var(--border);
      box-shadow: var(--shadow-sm);
    }
    .voter-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 0.84rem;
      font-weight: 700;
      color: var(--ink-muted);
    }
    .join-inline-form {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 10px;
      padding: 11px 12px;
      border-radius: var(--r-sm);
      background: var(--primary-soft);
      border: 1px solid #C3DCE2;
      align-items: center;
    }
    .nick-input {
      flex: 1 1 180px;
      min-block-size: 44px;
      padding: 8px 12px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border-strong);
      background: var(--surface);
      font-family: inherit;
      font-size: 1rem;
      color: var(--ink);
    }
    .color-swatches {
      display: inline-flex;
      gap: 7px;
      align-items: center;
      flex-wrap: wrap;
    }
    .swatch-btn {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      border: 2px solid #FFFFFF;
      box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.18);
      cursor: pointer;
      transition: transform 140ms var(--m-ease);
    }
    .swatch-btn.is-active {
      box-shadow: 0 0 0 2px #FFFFFF, 0 0 0 4px var(--ink);
      transform: scale(1.1);
    }
    .voter-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 12px;
    }
    .voter-btn {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      min-block-size: 44px;
      padding: 7px 14px;
      border-radius: 999px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--ink);
      font-family: inherit;
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
      transition: background-color 150ms var(--m-ease), color 150ms var(--m-ease), border-color 150ms var(--m-ease);
    }
    .voter-btn:hover { border-color: var(--border-strong); }
    .voter-dot { width: 9px; height: 9px; border-radius: 50%; flex: 0 0 auto; }
    .voter-count {
      font-size: 0.78rem;
      padding: 1px 7px;
      border-radius: 999px;
      background: rgba(23, 38, 46, 0.08);
    }
    .voter-btn.is-active { color: #FFFFFF; border-color: transparent; }
    .voter-btn.is-active .voter-dot { background: #FFFFFF !important; }
    .voter-btn.is-active .voter-count { background: rgba(255, 255, 255, 0.22); color: #FFFFFF; }
    .bar-actions {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px solid var(--border);
      font-size: 0.84rem;
      color: var(--ink-muted);
    }
    .tools-drawer {
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: var(--r-sm);
      background: var(--surface-alt);
      border: 1px solid var(--border);
      display: none;
    }
    .tools-drawer.is-open { display: block; }
    .live-budget-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 11px 16px;
      border-radius: var(--r-md);
      background: var(--basalt);
      color: #FFFFFF;
      font-size: 0.9rem;
      margin-bottom: 14px;
    }
    .live-budget-strip strong { color: #B4E0DF; font-size: 1rem; }

    .vote-progress-box {
      background: var(--primary-soft);
      border: 1px solid var(--accent-line);
      border-radius: var(--r-md);
      padding: 14px 16px;
      margin-bottom: 16px;
    }
    .vote-progress-head {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 6px;
      font-size: 0.92rem;
      font-weight: 700;
      color: var(--primary-dark);
    }
    .vote-q {
      border: 0;
      border-top: 1px solid var(--border);
      border-radius: 0;
      padding: 16px 0 0;
      margin: 0 0 16px;
    }
    .vote-q:first-of-type { border-top: 0; padding-top: 4px; }
    .vote-q legend {
      font-weight: 700;
      padding: 0;
      font-size: 1rem;
      color: var(--ink);
    }
    .vote-opts { display: grid; gap: 8px; margin-top: 10px; }
    .vote-opt {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      min-block-size: 44px;
      padding: 11px 14px;
      border: 1px solid var(--border-strong);
      border-radius: var(--r-sm);
      cursor: pointer;
      background: var(--surface);
      font-size: 0.95rem;
      transition: background-color 140ms var(--m-ease), border-color 140ms var(--m-ease);
    }
    .vote-opt:hover { background: var(--bg); }
    .vote-opt input { width: 20px; height: 20px; margin-top: 3px; flex-shrink: 0; accent-color: var(--primary); }
    .vote-opt:has(input:checked) {
      border-color: var(--primary);
      background: var(--primary-soft);
      font-weight: 700;
      color: var(--ink);
    }
    .vote-optional-details {
      border: 1px solid var(--border);
      border-radius: var(--r-md);
      padding: 12px 16px;
      background: var(--bg);
      margin-top: 12px;
    }
    .vote-optional-details summary { justify-content: space-between; gap: 10px; }
    .vote-optional-body { margin-top: 12px; }
    .opt-pill {
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 0.8125rem;
      font-weight: 600;
      background: var(--surface-alt);
      color: var(--ink-muted);
      flex-shrink: 0;
    }
    .opt-pill.has-picks { background: var(--primary-soft); color: var(--primary-dark); }

    /* === Consensus Leaderboard & Colored Voter Chips === */
    .voter-summary-card {
      border: 1px solid var(--border);
      border-radius: var(--r-sm);
      padding: 14px;
      background: var(--bg);
      display: grid;
      gap: 5px;
      font-size: 0.9rem;
    }
    .voter-summary-head {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 1rem;
      font-weight: 700;
      color: var(--ink);
    }
    .consensus-q-block {
      padding: 14px 0;
      border-bottom: 1px solid var(--border);
    }
    .consensus-q-block:last-child { border-bottom: 0; padding-bottom: 0; }
    .consensus-row { margin-top: 10px; }
    .consensus-row.is-leader .consensus-fill { background: var(--primary); }
    .consensus-row.is-leader .consensus-row-head strong { color: var(--primary-dark); }
    .consensus-row-head {
      display: flex;
      justify-content: space-between;
      gap: 10px;
      font-size: 0.92rem;
    }
    .consensus-bar {
      height: 10px;
      background: var(--surface-alt);
      border-radius: 999px;
      overflow: hidden;
      margin-top: 5px;
    }
    .consensus-fill { height: 100%; background: #6B7D88; border-radius: 999px; transition: width 260ms var(--m-ease-enter); }
    .voter-chip-list {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 6px;
    }
    .voter-chip {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 2px 9px;
      border-radius: 999px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--ink);
    }

    .code-textarea {
      width: 100%;
      padding: 12px;
      border-radius: var(--r-sm);
      border: 1px solid var(--border-strong);
      background: var(--surface-alt);
      color: var(--ink);
      font-family: inherit;
      font-size: 0.88rem;
      line-height: 1.58;
      margin-top: 10px;
      resize: vertical;
    }

    .chk-row {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      min-block-size: 44px;
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      cursor: pointer;
      font-size: 0.95rem;
    }
    .chk-row:hover { background: var(--bg); }
    .chk-row input { width: 20px; height: 20px; margin-top: 3px; flex-shrink: 0; accent-color: var(--primary); }
    .pack-group h4 { margin: 16px 0 6px; color: var(--primary-dark); font-size: 1rem; }
    .qr-wrap {
      max-width: 210px;
      margin: 14px auto 0;
      padding: 10px;
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: var(--r-md);
    }
    .qr-svg { width: 100%; height: auto; display: block; }

    .panel-next-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--r-md);
      padding: 14px 18px;
      margin-top: 8px;
    }
    .panel-next-hint { font-size: 0.92rem; color: var(--ink-muted); font-weight: 600; }
    .panel-next-actions { display: flex; flex-wrap: wrap; gap: 8px; }

    /* === Site Footer & Toast === */
    .site-footer {
      border-top: 1px solid var(--border);
      background: var(--bg);
      padding: 20px 16px calc(32px + env(safe-area-inset-bottom));
      font-size: 0.875rem;
      color: var(--ink-muted);
    }
    .footer-inner {
      max-width: 1040px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .footer-links { display: flex; flex-wrap: wrap; gap: 12px; }
    .footer-link {
      min-block-size: 44px;
      padding: 6px 2px;
      border: 0;
      background: transparent;
      color: var(--ink);
      font-family: inherit;
      font-size: 0.875rem;
      font-weight: 600;
      cursor: pointer;
      text-decoration: underline;
      text-decoration-color: var(--border-strong);
      text-underline-offset: 4px;
    }
    .footer-link:hover { color: var(--primary); text-decoration-color: var(--primary); }

    .toast {
      position: fixed;
      left: 50%;
      bottom: calc(20px + env(safe-area-inset-bottom));
      transform: translateX(-50%) translateY(20px);
      background: rgba(23, 38, 46, 0.94);
      color: #FFFFFF;
      padding: 10px 18px;
      border-radius: 999px;
      font-size: 0.86rem;
      font-weight: 700;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.2s ease, transform 0.2s ease;
      z-index: 200;
      max-width: calc(100vw - 32px);
      text-align: center;
    }
    .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

    .mobile-bottom-nav { display: none; }

    @media (max-width: 920px) {
      .tab-btn { padding: 8px 10px; font-size: 0.86rem; }
      .sync-time { display: none; }
    }

    @media (max-width: 640px) {
      .hero-wrap { padding: 10px 12px 0; }
      .hero { min-block-size: 270px; border-radius: 18px; }
      .wrap { padding: 14px 12px calc(76px + env(safe-area-inset-bottom)); }
      .site-footer { padding-bottom: calc(82px + env(safe-area-inset-bottom)); }
      .toast { bottom: calc(74px + env(safe-area-inset-bottom)); }
      #calc-card, #route-map-card, #vote-voter-bar, #vote-progress-box { scroll-margin-top: 62px; }
      .sticky-nav { padding: 0 12px; }
      .nav-inner { min-block-size: 50px; gap: 8px; }
      .sticky-nav .tab-bar { display: none; }
      .nav-brand-mini { display: inline-block; }
      .card { padding: 16px; border-radius: var(--r-md); }
      .v16-details { padding: 12px 14px; }
      .budget-table, .tide-table { font-size: 0.84rem; }
      .hero-cta-row { display: grid; grid-template-columns: 1fr; }
      .hero-cta-row button { width: 100%; }
      .route-map-stage { height: 360px; }
      .weather-toggle { width: 100%; }
      .weather-btn { flex: 1; padding: 8px 6px; font-size: 0.86rem; }
      .panel-next-bar { flex-direction: column; align-items: stretch; }
      .panel-next-actions .action-btn { flex: 1 1 auto; }
      .mobile-bottom-nav {
        position: fixed;
        left: 0;
        right: 0;
        bottom: 0;
        z-index: 120;
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 4px;
        background: var(--surface);
        border-top: 1px solid var(--border);
        padding: 5px 8px calc(6px + env(safe-area-inset-bottom));
      }
      .mobile-nav-btn {
        position: relative;
        min-block-size: 46px;
        border: 0;
        border-radius: var(--r-sm);
        background: transparent;
        color: var(--ink-muted);
        font-family: inherit;
        font-size: 0.8125rem;
        font-weight: 600;
        cursor: pointer;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 2px;
      }
      .mobile-nav-btn.active {
        background: var(--primary-soft);
        color: var(--primary-dark);
        font-weight: 700;
      }
      .mobile-nav-btn.active::before {
        content: "";
        position: absolute;
        top: 0;
        left: 25%;
        right: 25%;
        height: 2px;
        border-radius: 999px;
        background: var(--primary);
      }
    }

    @media (max-width: 400px) {
      .sync-time { display: none; }
    }

    @media (max-width: 360px) {
      .nav-brand-mini { font-size: 0.875rem; }
      .sync-badge { font-size: 0.78rem; padding: 4px 8px; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }
      html.m-enter:not(.m-enter-done) .hero[data-enter] .hero-content {
        opacity: 1;
        transform: none;
      }
      .hero-btn-primary:active, .hero-btn-ghost:active,
      .btn:active, .action-btn:active, .btn-pick-stay:active,
      .seg-btn:active, .filter-btn:active, .stay-links a:active { transform: none; }
    }

    @media (forced-colors: active) {
      .hero, .budget-hero, .card, .story-card, .stay-card, .tab-btn, .mobile-nav-btn {
        border: 1px solid ButtonText;
      }
      .tab-btn[aria-selected="true"], .seg-btn.active, .filter-btn.active,
      .day-pill.active, .voter-btn.is-active, .mobile-nav-btn.active {
        outline: 2px solid Highlight;
      }
    }
"""

ROUTE_MAP_JS_BLOCK = r"""(function (global) {
  'use strict';

  var CIRCLED_NUMS = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩', '⑪', '⑫'];
  var WEEKDAY_ZH = ['日', '一', '二', '三', '四', '五', '六'];
  var SVG_W = 680;
  var SVG_H = 540;
  var COS_LAT = Math.cos(23.59 * Math.PI / 180);
  var FULL_BOUNDS = { minLat: 23.504, maxLat: 23.682, minLng: 119.462, maxLng: 119.702 };

  function hasReducedMotion() {
    try {
      return Boolean(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) { return false; }
  }

  function escapeHtml(s) {
    return String(s === null || typeof s === 'undefined' ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function numLabel(n) {
    return (n >= 1 && n <= CIRCLED_NUMS.length) ? CIRCLED_NUMS[n - 1] : String(n);
  }

  function projectFull(lat, lng) {
    var pad = 26;
    var spanLng = (FULL_BOUNDS.maxLng - FULL_BOUNDS.minLng) * COS_LAT;
    var spanLat = FULL_BOUNDS.maxLat - FULL_BOUNDS.minLat;
    var scale = Math.min((SVG_W - pad * 2) / spanLng, (SVG_H - pad * 2) / spanLat);
    var drawW = spanLng * scale;
    var drawH = spanLat * scale;
    var ox = (SVG_W - drawW) / 2;
    var oy = (SVG_H - drawH) / 2;
    var x = ox + (lng - FULL_BOUNDS.minLng) * COS_LAT * scale;
    var y = oy + (FULL_BOUNDS.maxLat - lat) * scale;
    return [Number(x.toFixed(1)), Number(y.toFixed(1))];
  }

  function createRouteMapController(opts) {
    var routeData = opts.routeData;
    var canonicalData = opts.canonicalData;
    var leafletEl = document.getElementById('route-leaflet-map');
    var svgWrapEl = document.getElementById('route-svg-map');
    var enginePillEl = document.getElementById('map-engine-pill');
    var engineToggleBtn = document.getElementById('map-engine-toggle-btn');
    var dayBarEl = document.getElementById('map-day-action-bar');

    var leafletMap = null;
    var leafletLayer = null;
    var markerByKey = {};
    var tileLoadedCount = 0;
    var tileErrorCount = 0;
    var forceSvgFallback = false;
    var preferSvg = false;
    var lastOpts = null;

    function isLeafletAvailable() {
      return !forceSvgFallback && !preferSvg && typeof global.L !== 'undefined' && typeof global.L.map === 'function';
    }

    function getZoneColor(zone) {
      var zc = routeData.zoneColors || {};
      return (zc[zone] && zc[zone].color) ? zc[zone].color : '#475569';
    }

    function getZoneLabel(zone) {
      var zc = routeData.zoneColors || {};
      return (zc[zone] && zc[zone].label) ? zc[zone].label : '澎湖據點';
    }

    function getClosedWarning(node, activeDates) {
      var closed = Array.isArray(node.closedDays) ? node.closedDays : [];
      var hits = [];
      (activeDates || []).forEach(function (dIso) {
        var t = canonicalData.tides && canonicalData.tides[dIso];
        if (t && closed.indexOf(t.weekday) !== -1) {
          hits.push(dIso.slice(5) + '(週' + t.weekdayZh + ')');
        }
      });
      var msgs = [];
      if (hits.length) {
        msgs.push('⚠️ 本梯次撞公休：' + hits.join('、'));
      } else if (closed.length) {
        msgs.push('固定公休：週' + closed.map(function (wd) { return WEEKDAY_ZH[wd]; }).join('、'));
      }
      if (node.id === 'qingxin_seafood') {
        msgs.push('⚠️ 週一～五僅供午餐（11:00–14:00），只收現金');
      }
      return { isHit: hits.length > 0, text: msgs.join(' ｜ ') };
    }

    function buildPopupHtml(node, stopInfo, activeDates) {
      var zColor = getZoneColor(node.zone);
      var warn = getClosedWarning(node, activeDates);
      var warnHtml = warn.text
        ? '<div style="margin-top:6px;padding:5px 8px;border-radius:6px;font-size:12px;font-weight:700;' +
          (warn.isHit ? 'background:#FFE4E6;color:#BE123C;' : 'background:#FEF3C7;color:#92400E;') + '">' +
          escapeHtml(warn.text) + '</div>'
        : '';
      var timeLine = stopInfo
        ? '<div style="font-size:12.5px;font-weight:700;color:#0F766E;margin-top:3px">Day ' +
          stopInfo.dayNum + ' ' + numLabel(stopInfo.order) + ' ｜ ' + escapeHtml(stopInfo.timeSlot) +
          '（' + escapeHtml(stopInfo.duration) + '）</div>'
        : '';
      var tipLine = stopInfo && stopInfo.note ? stopInfo.note : (node.tip || '');
      return '<div style="min-width:210px;max-width:270px;line-height:1.45">' +
        '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">' +
        '<span style="display:inline-block;padding:2px 7px;border-radius:999px;font-size:11px;font-weight:700;color:#fff;background:' + zColor + '">' +
        escapeHtml(getZoneLabel(node.zone)) + '</span></div>' +
        '<strong style="display:block;font-size:14px;margin-top:4px">' + escapeHtml(node.name) + '</strong>' +
        timeLine +
        '<div style="font-size:12px;color:#475569;margin-top:4px">🕒 ' + escapeHtml(node.winterHours || '') + '</div>' +
        (node.parkingNote ? '<div style="font-size:12px;color:#475569;margin-top:2px">🅿️ ' + escapeHtml(node.parkingNote) + '</div>' : '') +
        (tipLine ? '<div style="font-size:12px;color:#182230;margin-top:4px">' + escapeHtml(tipLine) + '</div>' : '') +
        warnHtml +
        '<div style="margin-top:8px"><a href="' + escapeHtml(node.gmapsUrl) + '" target="_blank" rel="noopener noreferrer" ' +
        'style="display:inline-block;padding:5px 10px;border-radius:8px;background:#0F766E;color:#fff;text-decoration:none;font-size:12px;font-weight:700">📍 開啟 Google 單點地圖</a></div>' +
        '</div>';
    }

    function ensureLeaflet() {
      if (!isLeafletAvailable() || !leafletEl) return false;
      if (leafletMap) return true;
      try {
        leafletMap = global.L.map(leafletEl, {
          center: [23.585, 119.575],
          zoom: 12,
          zoomControl: true,
          scrollWheelZoom: false
        });
        var tiles = global.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
          maxZoom: 18,
          attribution: '&copy; OpenStreetMap'
        });
        tiles.on('tileload', function () { tileLoadedCount += 1; });
        tiles.on('tileerror', function () {
          tileErrorCount += 1;
          if (tileLoadedCount === 0 && tileErrorCount >= 4 && !forceSvgFallback) {
            forceSvgFallback = true;
            if (lastOpts) render(lastOpts);
          }
        });
        tiles.addTo(leafletMap);
        leafletLayer = global.L.layerGroup().addTo(leafletMap);
        return true;
      } catch (e) {
        forceSvgFallback = true;
        return false;
      }
    }

    function renderDayActionBar(days, activeDays, selectedDay, weatherMode) {
      if (!dayBarEl) return;
      var modeTag = weatherMode === 'windy' ? '💨 強風／雨天備案' : '☀️ 晴天戶外版';
      if (selectedDay !== 'all' && activeDays.length === 1) {
        var d = activeDays[0];
        dayBarEl.innerHTML =
          '<div style="flex:1;min-width:min(100%,240px)">' +
          '<strong>' + escapeHtml(d.title) + '</strong>' +
          '<div style="font-size:13px;color:var(--ink-muted)">' + escapeHtml(modeTag) + ' ｜ 🚗 預估車程約 ' + d.driveMinutesEst + ' 分鐘 ｜ 共 ' + d.stops.length + ' 站</div>' +
          '</div>' +
          '<a class="action-btn primary" href="' + escapeHtml(d.multiStopGmapsUrl) + '" target="_blank" rel="noopener noreferrer">🗺️ 一鍵開啟當日 Google Maps 多點導航</a>';
      } else {
        dayBarEl.innerHTML =
          '<div style="flex:1;min-width:min(100%,220px)">' +
          '<strong>全行程總覽（' + escapeHtml(modeTag) + '）</strong>' +
          '<div style="font-size:13px;color:var(--ink-muted)">點選上方 Day 1–Day ' + days.length + ' 可聚焦縮放該日路線並開啟單日導航：</div>' +
          '</div>' +
          '<div style="display:flex;flex-wrap:wrap;gap:6px">' +
          days.map(function (d) {
            return '<a class="mini-btn" href="' + escapeHtml(d.multiStopGmapsUrl) + '" target="_blank" rel="noopener noreferrer">🗺️ Day ' + d.dayNum + ' 導航</a>';
          }).join('') +
          '</div>';
      }
    }

    function renderLeaflet(days, activeDays, activeDates, selectedDay, focusNodeId) {
      leafletEl.hidden = false;
      svgWrapEl.hidden = true;
      leafletLayer.clearLayers();
      markerByKey = {};
      var fitPts = [];

      // Always render MZG + 3 city parkings as reference hubs
      var activeNodeSet = {};
      activeDays.forEach(function (d) {
        d.stops.forEach(function (st) { activeNodeSet[st.nodeId] = true; });
      });
      var hubIds = ['mzg_airport', 'pkg_zhongzheng', 'pkg_county', 'pkg_wenguang'];
      hubIds.forEach(function (hid) {
        var node = routeData.nodes[hid];
        if (!node) return;
        var isMzg = hid === 'mzg_airport';
        var icon = isMzg
          ? global.L.divIcon({
              className: 'leaflet-div-pin',
              html: '<div class="map-pin-hub" title="' + escapeHtml(node.name) + '">✈️ MZG</div>',
              iconSize: [68, 22],
              iconAnchor: activeNodeSet[hid] ? [34, 34] : [34, 11]
            })
          : global.L.divIcon({
              className: 'leaflet-div-pin',
              html: '<div class="map-pin-hub-sm" title="' + escapeHtml(node.name) + '">🅿️</div>',
              iconSize: [24, 24],
              iconAnchor: [12, 12]
            });
        var m = global.L.marker([node.lat, node.lng], { icon: icon, zIndexOffset: isMzg ? 250 : 80 });
        m.bindPopup(buildPopupHtml(node, null, activeDates));
        m.addTo(leafletLayer);
        markerByKey['hub:' + hid] = m;
        if (selectedDay === 'all') fitPts.push([node.lat, node.lng]);
      });

      // Draw day polylines & numbered stops
      activeDays.forEach(function (day) {
        var latlngs = [];
        day.stops.forEach(function (st) {
          var node = routeData.nodes[st.nodeId];
          if (!node) return;
          latlngs.push([node.lat, node.lng]);
          fitPts.push([node.lat, node.lng]);
        });
        if (latlngs.length >= 2) {
          var firstZone = routeData.nodes[day.stops[0].nodeId] ? routeData.nodes[day.stops[0].nodeId].zone : 'A';
          var lineColor = getZoneColor(firstZone);
          global.L.polyline(latlngs, {
            color: lineColor,
            weight: selectedDay === 'all' ? 3.5 : 5,
            opacity: 0.85,
            dashArray: selectedDay === 'all' ? '6 6' : null
          }).addTo(leafletLayer);
        }
        day.stops.forEach(function (st) {
          var node = routeData.nodes[st.nodeId];
          if (!node) return;
          var color = getZoneColor(node.zone);
          var badgeHtml = '<div class="map-pin-badge" style="background:' + color + '">' + escapeHtml(numLabel(st.order)) + '</div>';
          var icon = global.L.divIcon({
            className: 'leaflet-div-pin',
            html: badgeHtml,
            iconSize: [28, 28],
            iconAnchor: [14, 14]
          });
          var m = global.L.marker([node.lat, node.lng], { icon: icon, zIndexOffset: 300 + st.order });
          var stopInfo = { dayNum: day.dayNum, order: st.order, timeSlot: st.timeSlot, duration: st.duration, note: st.note };
          m.bindPopup(buildPopupHtml(node, stopInfo, [day.date]));
          m.addTo(leafletLayer);
          markerByKey['d' + day.dayNum + ':' + node.id] = m;
          markerByKey[node.id] = m;
        });
      });

      if (fitPts.length) {
        try {
          leafletMap.fitBounds(fitPts, { padding: [36, 36], maxZoom: 15, animate: !hasReducedMotion() });
        } catch (e) {}
      }
      if (focusNodeId) {
        var key = (selectedDay !== 'all' ? 'd' + selectedDay + ':' + focusNodeId : focusNodeId);
        var targetM = markerByKey[key] || markerByKey[focusNodeId] || markerByKey['hub:' + focusNodeId];
        if (targetM) {
          try {
            leafletMap.setView(targetM.getLatLng(), 15, { animate: !hasReducedMotion() });
            targetM.openPopup();
          } catch (e) {}
        }
      }
    }

    function renderSvgFallback(days, activeDays, activeDates, selectedDay, focusNodeId) {
      leafletEl.hidden = true;
      svgWrapEl.hidden = false;

      var zoomPts = [];
      activeDays.forEach(function (day) {
        day.stops.forEach(function (st) {
          var n = routeData.nodes[st.nodeId];
          if (n) zoomPts.push(projectFull(n.lat, n.lng));
        });
      });
      var vbX = 0, vbY = 0, vbW = SVG_W, vbH = SVG_H;
      if (selectedDay !== 'all' && zoomPts.length >= 1) {
        var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
        zoomPts.forEach(function (p) {
          if (p[0] < minX) minX = p[0];
          if (p[0] > maxX) maxX = p[0];
          if (p[1] < minY) minY = p[1];
          if (p[1] > maxY) maxY = p[1];
        });
        var pad = 55;
        minX -= pad; maxX += pad; minY -= pad; maxY += pad;
        var w = Math.max(220, maxX - minX);
        var h = Math.max(180, maxY - minY);
        var targetRatio = SVG_W / SVG_H;
        if (w / h > targetRatio) h = w / targetRatio;
        else w = h * targetRatio;
        var cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
        vbX = Math.max(0, Math.min(SVG_W - w, cx - w / 2));
        vbY = Math.max(0, Math.min(SVG_H - h, cy - h / 2));
        vbW = Math.min(SVG_W, w);
        vbH = Math.min(SVG_H, h);
      }
      var zFactor = vbW / SVG_W;
      var rStop = Math.max(6.5, 11.5 * zFactor);
      var fontStop = Math.max(5.5, 9.5 * zFactor);
      var strokeLine = Math.max(1.8, 3.2 * zFactor);

      var svgParts = [
        '<svg class="route-svg" viewBox="' + vbX.toFixed(1) + ' ' + vbY.toFixed(1) + ' ' + vbW.toFixed(1) + ' ' + vbH.toFixed(1) + '" role="img" aria-label="澎湖冬日慢旅互動向量路線地圖">',
        '<defs><linearGradient id="phSea" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#E0F2FE"/><stop offset="100%" stop-color="#CCFBF1"/></linearGradient></defs>',
        '<rect x="0" y="0" width="' + SVG_W + '" height="' + SVG_H + '" fill="url(#phSea)"/>'
      ];

      // Coastline polygons
      var outline = routeData.penghuOutline || {};
      Object.keys(outline).forEach(function (islandKey) {
        var pts = (outline[islandKey] || []).map(function (ll) {
          var p = projectFull(ll[0], ll[1]);
          return p[0] + ',' + p[1];
        }).join(' ');
        if (pts) {
          svgParts.push('<polygon points="' + pts + '" fill="#FAF7F2" stroke="#94A3B8" stroke-width="' + (1.4 * zFactor).toFixed(2) + '" stroke-linejoin="round"/>');
        }
      });

      // Region watermarks
      var labels = [
        [23.605, 119.515, '西嶼'],
        [23.655, 119.585, '白沙'],
        [23.585, 119.655, '湖西'],
        [23.562, 119.567, '馬公'],
        [23.522, 119.582, '南環']
      ];
      labels.forEach(function (lb) {
        var lp = projectFull(lb[0], lb[1]);
        svgParts.push('<text x="' + lp[0] + '" y="' + lp[1] + '" font-size="' + (11 * zFactor).toFixed(1) + '" font-weight="700" fill="#64748B" text-anchor="middle" opacity="0.65">' + lb[2] + '</text>');
      });

      // Polylines
      activeDays.forEach(function (day) {
        var polyPts = [];
        day.stops.forEach(function (st) {
          var n = routeData.nodes[st.nodeId];
          if (n) {
            var p = projectFull(n.lat, n.lng);
            polyPts.push(p[0] + ',' + p[1]);
          }
        });
        if (polyPts.length >= 2) {
          var fz = routeData.nodes[day.stops[0].nodeId] ? routeData.nodes[day.stops[0].nodeId].zone : 'A';
          svgParts.push('<polyline points="' + polyPts.join(' ') + '" fill="none" stroke="' + getZoneColor(fz) + '" stroke-width="' + strokeLine.toFixed(2) + '" stroke-linecap="round" stroke-linejoin="round" ' + (selectedDay === 'all' ? 'stroke-dasharray="' + (5 * zFactor).toFixed(1) + ' ' + (4 * zFactor).toFixed(1) + '"' : '') + ' opacity="0.88"/>');
        }
      });

      var popupPayloads = {};
      var activeSvgNodeSet = {};
      activeDays.forEach(function (d) {
        d.stops.forEach(function (st) { activeSvgNodeSet[st.nodeId] = true; });
      });
      // Reference hubs
      ['mzg_airport', 'pkg_zhongzheng', 'pkg_county', 'pkg_wenguang'].forEach(function (hid) {
        var node = routeData.nodes[hid];
        if (!node) return;
        var p = projectFull(node.lat, node.lng);
        var key = 'hub:' + hid;
        popupPayloads[key] = buildPopupHtml(node, null, activeDates);
        var isMzg = hid === 'mzg_airport';
        var badge = isMzg ? '✈️ MZG' : '🅿️';
        var bw = (isMzg ? 46 : 20) * zFactor;
        var bh = 18 * zFactor;
        var py = (isMzg && activeSvgNodeSet[hid]) ? (p[1] - 20 * zFactor) : p[1];
        if (isMzg && activeSvgNodeSet[hid]) {
          svgParts.push('<line x1="' + p[0] + '" y1="' + p[1] + '" x2="' + p[0] + '" y2="' + py.toFixed(1) + '" stroke="#1E293B" stroke-width="' + (1.2 * zFactor).toFixed(2) + '"/>');
        }
        svgParts.push(
          '<g class="svg-stop-btn" tabindex="0" role="button" aria-label="' + escapeHtml(node.name) + '" data-svg-pin="' + escapeHtml(key) + '">' +
          '<rect x="' + (p[0] - bw / 2).toFixed(1) + '" y="' + (py - bh / 2).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + bh.toFixed(1) + '" rx="' + (bh / 2).toFixed(1) + '" fill="#1E293B" stroke="#FFFFFF" stroke-width="' + (1.4 * zFactor).toFixed(2) + '"/>' +
          '<text x="' + p[0] + '" y="' + (py + 3.2 * zFactor).toFixed(1) + '" font-size="' + (9.2 * zFactor).toFixed(1) + '" font-weight="700" fill="#FFFFFF" text-anchor="middle">' + badge + '</text>' +
          '</g>'
        );
      });

      // Numbered stops
      activeDays.forEach(function (day) {
        day.stops.forEach(function (st) {
          var node = routeData.nodes[st.nodeId];
          if (!node) return;
          var p = projectFull(node.lat, node.lng);
          var zc = getZoneColor(node.zone);
          var key = 'd' + day.dayNum + ':' + node.id;
          popupPayloads[key] = buildPopupHtml(node, {
            dayNum: day.dayNum, order: st.order, timeSlot: st.timeSlot, duration: st.duration, note: st.note
          }, [day.date]);
          popupPayloads[node.id] = popupPayloads[key];
          svgParts.push(
            '<g class="svg-stop-btn" tabindex="0" role="button" aria-label="Day ' + day.dayNum + ' ' + escapeHtml(node.name) + '" data-svg-pin="' + escapeHtml(key) + '">' +
            '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="' + rStop.toFixed(1) + '" fill="' + zc + '" stroke="#FFFFFF" stroke-width="' + (2 * zFactor).toFixed(2) + '"/>' +
            '<text x="' + p[0] + '" y="' + (p[1] + fontStop * 0.36).toFixed(1) + '" font-size="' + fontStop.toFixed(1) + '" font-weight="800" fill="#FFFFFF" text-anchor="middle">' + escapeHtml(numLabel(st.order)) + '</text>' +
            '</g>'
          );
        });
      });

      svgParts.push('</svg><div id="map-svg-popup" class="svg-popup-card" hidden></div>');
      svgWrapEl.innerHTML = svgParts.join('');

      var popEl = document.getElementById('map-svg-popup');
      function openSvgPopup(key) {
        var html = popupPayloads[key];
        if (!html || !popEl) return;
        popEl.hidden = false;
        popEl.innerHTML = '<div class="svg-popup-head"><span>點位詳情</span><button type="button" class="svg-popup-close" aria-label="關閉詳情">✕</button></div>' + html;
        popEl.querySelector('.svg-popup-close').addEventListener('click', function () { popEl.hidden = true; });
      }
      svgWrapEl.querySelectorAll('[data-svg-pin]').forEach(function (el) {
        el.addEventListener('click', function () { openSvgPopup(el.getAttribute('data-svg-pin')); });
        el.addEventListener('keydown', function (ev) {
          if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); openSvgPopup(el.getAttribute('data-svg-pin')); }
        });
      });
      if (focusNodeId) {
        var fk = (selectedDay !== 'all' ? 'd' + selectedDay + ':' + focusNodeId : focusNodeId);
        if (popupPayloads[fk]) openSvgPopup(fk);
        else if (popupPayloads[focusNodeId]) openSvgPopup(focusNodeId);
      }
    }

    function render(renderOpts) {
      lastOpts = renderOpts;
      var windowId = renderOpts.windowId;
      var duration = renderOpts.duration;
      var weatherMode = renderOpts.weatherMode || 'sunny';
      var selectedDay = renderOpts.selectedDay || 'all';
      var focusNodeId = renderOpts.focusNodeId || null;

      var itinWin = routeData.itineraries[windowId] || routeData.itineraries.winA;
      var days = (itinWin[duration] && itinWin[duration][weatherMode]) ? itinWin[duration][weatherMode] : [];
      if (selectedDay !== 'all' && Number(selectedDay) > days.length) selectedDay = 'all';

      var activeDays = selectedDay === 'all' ? days : days.filter(function (d) { return d.dayNum === Number(selectedDay); });
      var activeDates = activeDays.map(function (d) { return d.date; });

      var day4Btn = document.querySelector('[data-map-day="4"]');
      if (day4Btn) day4Btn.hidden = (days.length < 4);
      document.querySelectorAll('[data-map-day]').forEach(function (b) {
        var isActive = b.getAttribute('data-map-day') === String(selectedDay);
        b.classList.toggle('active', isActive);
        b.setAttribute('aria-pressed', String(isActive));
      });
      document.querySelectorAll('[data-weather-mode]').forEach(function (b) {
        var isActive = b.getAttribute('data-weather-mode') === weatherMode;
        b.classList.toggle('active', isActive);
        b.setAttribute('aria-pressed', String(isActive));
      });

      renderDayActionBar(days, activeDays, selectedDay, weatherMode);

      var hasLeafletLib = typeof global.L !== 'undefined' && typeof global.L.map === 'function';
      if (engineToggleBtn) {
        engineToggleBtn.hidden = !hasLeafletLib || forceSvgFallback;
        engineToggleBtn.textContent = preferSvg ? '切回實景圖磚' : '切換離線向量圖';
      }

      if (ensureLeaflet()) {
        if (enginePillEl) {
          enginePillEl.textContent = 'Leaflet 實景路線圖（離線自動切換向量圖）';
          enginePillEl.className = 'sync-badge';
        }
        renderLeaflet(days, activeDays, activeDates, selectedDay, focusNodeId);
      } else {
        if (enginePillEl) {
          enginePillEl.textContent = hasLeafletLib ? '離線向量路線圖模式' : '離線向量路線圖（無需網路）';
          enginePillEl.className = 'sync-badge offline';
        }
        renderSvgFallback(days, activeDays, activeDates, selectedDay, focusNodeId);
      }
    }

    function invalidateSize() {
      if (leafletMap && isLeafletAvailable()) {
        try {
          leafletMap.invalidateSize();
          if (lastOpts) render(lastOpts);
        } catch (e) {}
      }
    }

    function toggleEngine() {
      preferSvg = !preferSvg;
      if (lastOpts) render(lastOpts);
    }

    return { render: render, invalidateSize: invalidateSize, toggleEngine: toggleEngine };
  }

  global.PenghuRouteMap = { createRouteMapController: createRouteMapController };
})(typeof window !== 'undefined' ? window : globalThis);
"""


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = FONT_BOLD if (bold and FONT_BOLD.is_file()) else FONT_REG
    if path.is_file():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def load_hero_data_uri(script_dir: Path) -> str:
    hero_path = script_dir / "hero-penghu.jpg"
    if hero_path.is_file():
        b64 = base64.b64encode(hero_path.read_bytes()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    return ""


def generate_images(out_dir: Path, canonical: dict[str, Any]) -> None:
    """Generate og-cover.jpg (1200x630) using editorial photo backdrop and apple-touch-icon.png (180x180)."""
    hero_path = Path(__file__).resolve().parent / "hero-penghu.jpg"
    if hero_path.is_file():
        bg_photo = Image.open(hero_path).convert("RGBA")
        # Cover crop to 1200x630
        bw, bh = bg_photo.size
        target_ratio = 1200 / 630
        if bw / bh > target_ratio:
            new_w = int(bh * target_ratio)
            left = (bw - new_w) // 2
            bg_photo = bg_photo.crop((left, 0, left + new_w, bh))
        else:
            new_h = int(bw / target_ratio)
            top = (bh - new_h) // 2
            bg_photo = bg_photo.crop((0, top, bw, top + new_h))
        bg_photo = bg_photo.resize((1200, 630), Image.Resampling.LANCZOS)

        # Deep-teal editorial scrim for high contrast text
        scrim = Image.new("RGBA", (1200, 630), (10, 38, 46, 0))
        sdraw = ImageDraw.Draw(scrim)
        for y in range(630):
            alpha = int(75 + (y / 630) * 145)
            sdraw.line([(0, y), (1200, y)], fill=(8, 28, 36, alpha))
        img = Image.alpha_composite(bg_photo, scrim).convert("RGB")
    else:
        img = Image.new("RGB", (1200, 630), "#0D3540")

    draw = ImageDraw.Draw(img)
    # Warm sand bottom bar with subtle terracotta accent line
    draw.rectangle([0, 558, 1200, 630], fill="#F7F5F0")
    draw.rectangle([0, 554, 1200, 558], fill="#C86D51")

    f_badge = load_font(25, bold=True)
    f_title = load_font(68, bold=True)
    f_sub = load_font(32, bold=True)
    f_meta = load_font(25, bold=False)

    badge_txt = "2027 寒假澎湖慢旅 · 開放朋友揪團提案"
    bx0, by0, bx1, by1 = draw.textbbox((96, 86), badge_txt, font=f_badge)
    draw.rounded_rectangle([72, 76, bx1 + 26, by1 + 14], radius=22, fill="#0F4C5C")
    draw.text((96, 86), badge_txt, font=f_badge, fill="#FFFFFF")

    draw.text((72, 166), "一起去澎湖看海吃海鮮", font=f_title, fill="#FFFFFF")
    draw.text((72, 260), "3天2夜 vs 4天3夜 · 互動路線地圖 × 人均試算 × 5 秒表態", font=f_sub, fill="#EAF3F5")
    draw.text((72, 340), "人數與日期都還沒急著拍板，歡迎點進來看看行程再填意願！", font=f_meta, fill="#E2E8F0")
    draw.text((72, 386), "嘉義 CYI 直飛（布袋港冬休）· 租汽車避冬風 · 11 家海景住宿", font=f_meta, fill="#CBD5E1")
    draw.text((72, 578), canonical["meta"]["siteUrl"], font=f_meta, fill="#0F4C5C")

    img.save(out_dir / "og-cover.jpg", "JPEG", quality=92)

    # 2. Apple Touch Icon (180x180)
    icon = Image.new("RGB", (180, 180), "#0F4C5C")
    idraw = ImageDraw.Draw(icon)
    idraw.ellipse([112, 22, 156, 66], fill="#C86D51")
    idraw.rectangle([0, 118, 180, 180], fill="#0A3844")
    idraw.rectangle([0, 148, 180, 180], fill="#F7F5F0")
    f_icon_big = load_font(54, bold=True)
    f_icon_sm = load_font(20, bold=True)
    idraw.text((22, 32), "澎湖", font=f_icon_big, fill="#FFFFFF")
    idraw.text((24, 121), "2027 冬旅", font=f_icon_sm, fill="#EAF3F5")
    icon.save(out_dir / "apple-touch-icon.png", "PNG")


def escape_ics(text: str) -> str:
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace("\r\n", "\\n")
        .replace("\r", "\\n")
        .replace("\n", "\\n")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )


def build_static_ics(canonical: dict[str, Any], duration_id: str) -> str:
    win = next(w for w in canonical["windows"] if w["id"] == "winA")
    dates = win["dates3d2n"] if duration_id == "3d2n" else win["dates4d3n"]
    dur_label = "3天2夜" if duration_id == "3d2n" else "4天3夜"
    dtstamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    d1c = dates[0].replace("-", "")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Penghu 2027 Trip//Winter Slow Travel//ZH",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{escape_ics('2027 寒假澎湖慢旅 ' + dur_label + '（首選梯次 A）')}",
        "X-WR-TIMEZONE:Asia/Taipei",
        "BEGIN:VTIMEZONE",
        "TZID:Asia/Taipei",
        "BEGIN:STANDARD",
        "TZOFFSETFROM:+0800",
        "TZOFFSETTO:+0800",
        "TZNAME:CST",
        "DTSTART:19700101T000000",
        "END:STANDARD",
        "END:VTIMEZONE",
    ]

    def add_evt(uid: str, d_iso: str, s_hm: str, e_hm: str, summary: str, desc: str, loc: str) -> None:
        dc = d_iso.replace("-", "")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}-{d1c}@penghu2027.local",
            f"DTSTAMP:{dtstamp}",
            f"DTSTART;TZID=Asia/Taipei:{dc}T{s_hm}00",
            f"DTEND;TZID=Asia/Taipei:{dc}T{e_hm}00",
            f"SUMMARY:{escape_ics(summary)}",
            f"DESCRIPTION:{escape_ics(desc)}",
            f"LOCATION:{escape_ics(loc)}",
            "END:VEVENT",
        ])

    add_evt(
        "ph-d1",
        dates[0],
        "1500",
        "2130",
        "Day 1｜虎尾→嘉義→立榮 CYI 16:25 飛馬公＋取車＆市區海鮮",
        "必帶身分證正本、駕照正本與防風連帽外套。\n航班：B7-8661 16:25 CYI→17:00 MZG",
        "嘉義航空站 CYI → 澎湖馬公",
    )
    if duration_id == "3d2n":
        tide_d2 = canonical["tides"][dates[1]]["openWindow"]
        add_evt(
            "ph-d2",
            dates[1],
            "0800",
            "2100",
            f"Day 2｜北環西嶼慢遊＋奎壁山摩西分海（開放 {tide_d2}）",
            f"奎壁山官方安全通行時段：{tide_d2}\n早餐文康商圈→跨海大橋→二崁→清心或美東芳→奎壁山→及林春咖啡",
            "澎湖西嶼北環＆湖西奎壁山",
        )
    else:
        tide_d3 = canonical["tides"][dates[2]]["openWindow"]
        add_evt(
            "ph-d2",
            dates[1],
            "0830",
            "2030",
            "Day 2｜北環＋西嶼深度慢遊（水族館/二崁/大菓葉/外垵夕陽）",
            "水族館/中屯風車→美東芳或清心飲食店→二崁杏仁茶→大菓葉柱狀玄武岩→漁翁島夕陽",
            "澎湖白沙＆西嶼",
        )
        add_evt(
            "ph-d3",
            dates[2],
            "0900",
            "2030",
            f"Day 3｜奎壁山摩西分海（開放 {tide_d3}）＋及林春咖啡＋南環沙灘",
            f"奎壁山官方通行時段：{tide_d3}\n林投及林春咖啡館→隘門/山水沙灘聽海風→市區自由活動",
            "澎湖湖西奎壁山＆山水沙灘",
        )

    add_evt(
        "ph-last",
        dates[-1],
        "0830",
        "1600",
        f"Day {len(dates)}｜篤行十村/中央老街＋機場還車 B7-8662 15:10 返嘉義",
        "市區古蹟漫步＆採買伴手禮（限託運 10kg＋手提 7kg）→ 14:15 還車報到 → 15:10 起飛返嘉義",
        "馬公市區＆澎湖機場 MZG",
    )
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"



# 115 學年度國中小寒假為 2027/01/21–02/10、02/11 開學（TVBS、funjia 等整理，2026-12 查詢）。
# 00-budget-canonical.json 不在 repo 內，這裡在建置時修正梯次標籤，重建也不會蓋回舊文字。
# 只做「舊字串 → 新字串」替換；新字串不含舊字串，重複執行結果相同。
CANONICAL_TEXT_FIXES = [
    ('梯次 A｜寒假首週（最推薦）', '梯次 A｜寒假前夕（需請假・最推薦）'),
    ('梯次 A（寒假首週）', '梯次 A（寒假前夕・需請假）'),
    ('1 月中寒假首週人少好訂', '1 月中寒假前夕人少好訂'),
    ('寒假第一週人潮極少', '寒假前夕人潮極少'),
    ('梯次 D｜初七剛出春節管制', '梯次 D｜初七年後（已開學・需請假）'),
    ('梯次 D（初七年後）', '梯次 D（初七年後・已開學）'),
    ('梯次 B｜年後開學前（次推薦）', '梯次 B｜年後已開學（需請假・次推薦）'),
    ('梯次 B（年後開學前）', '梯次 B（年後已開學・需請假）'),
]


def apply_canonical_text_fixes(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: apply_canonical_text_fixes(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [apply_canonical_text_fixes(v) for v in obj]
    if isinstance(obj, str):
        for old, new in CANONICAL_TEXT_FIXES:
            obj = obj.replace(old, new)
    return obj


def render_html(canonical: dict[str, Any], route_data: dict[str, Any]) -> str:
    meta = canonical["meta"]
    site_url = html.escape(meta["siteUrl"])
    endpoint = html.escape(meta["appsScriptEndpoint"])
    room = html.escape(meta["defaultRoom"])
    canonical_json = json.dumps(canonical, ensure_ascii=False).replace("</", "<\\/")
    route_json = json.dumps(route_data, ensure_ascii=False).replace("</", "<\\/")
    hero_data_uri = load_hero_data_uri(Path(__file__).resolve().parent)
    hero_img_html = (
        f'<img class="hero-img" src="{hero_data_uri}" width="1280" height="720" alt="澎湖西嶼冬日玄武岩海崖與海岸公路景致" />'
        if hero_data_uri
        else ""
    )

    v16 = route_data.get("v16Highlights", {})
    top3_map = {item["id"]: item for item in v16.get("top3Stays", [])}

    # Pre-render static fallback stay list & vote form HTML so even no-JS readers see complete content
    stays_static_cards = []
    for s in canonical["stays"]:
        sid = s["id"]
        t3 = top3_map.get(sid)
        elev = "有電梯" if s["elevator"] else "無電梯"
        p4 = round(s["nightlyTotalBySize"]["4"] / 4)
        p5 = round(s["nightlyTotalBySize"]["5"] / 5)
        p6 = round(s["nightlyTotalBySize"]["6"] / 6)
        top3_badge = f'<span class="badge badge-top3">{html.escape(t3["badge"])}</span>' if t3 else ""
        top3_extra = ""
        if t3:
            top3_extra = (
                f'<p class="stay-tagline">{html.escape(t3["tagline"])}</p>'
                f'<div class="stay-v16-box">'
                f'<div><strong>🛏️ 分房床型：</strong>{html.escape(t3["bedSummary"])}</div>'
                f'<div><strong>🔥 暖氣與設施：</strong>{html.escape(t3["heatingSummary"])}</div>'
                f'<div><strong>📞 訂前確認：</strong>{html.escape(t3["phoneCheckTips"])}</div>'
                f'</div>'
            )
        else:
            top3_extra = (
                f'<div class="stay-v16-box">'
                f'<div><strong>🛏️ 建議房型：</strong>4人 {html.escape(s["roomConfigBySize"]["4"])}｜6人 {html.escape(s["roomConfigBySize"]["6"])}</div>'
                f'<div><strong>🔥 暖氣與停車：</strong>{html.escape(s["heating"])}・{elev}・{html.escape(s["parking"])}</div>'
                f'</div>'
            )
        card_cls = "stay-card is-top3" if t3 else "stay-card"
        stays_static_cards.append(
            f'<article class="{card_cls}" data-track="{html.escape(s["track"])}" data-stay-id="{html.escape(sid)}" data-top3="{"true" if t3 else "false"}">'
            f'<div class="stay-head">{top3_badge}<span class="badge badge-track">{html.escape(s["trackLabel"])}</span>'
            f'<span class="badge badge-tier">{html.escape(s["tier"])}</span></div>'
            f'<h3>{html.escape(s["name"])}</h3>'
            f'<p class="stay-meta">{html.escape(s["heating"])} ・ {elev} ・ {html.escape(s["parking"])}</p>'
            f'<p class="stay-price tabular">4人 <strong>NT${p4:,}</strong> / 5人 <strong>NT${p5:,}</strong> / 6人 <strong>NT${p6:,}</strong> <small>人/晚</small></p>'
            f'{top3_extra}'
            f'<p class="stay-note">{html.escape(s["note"])}</p>'
            f'<div class="stay-links">'
            f'<a href="{html.escape(s["mapsUrl"])}" target="_blank" rel="noopener">地圖</a>'
            f'<a href="tel:{html.escape(s["phone"])}">電話 {html.escape(s["phone"])}</a>'
            f'<button type="button" class="btn-pick-stay" data-pick-stay="{html.escape(sid)}">套用至試算器</button>'
            f'</div></article>'
        )

    car_v = v16.get("carVendors", {})
    car_rate_chips = "".join(
        f'<span class="v16-chip">{html.escape(lbl)}</span>'
        for lbl in car_v.get("ssotRates", {}).values()
    )
    car_vendor_cards = []
    for v in car_v.get("vendors", []):
        car_vendor_cards.append(
            f'<div class="v16-mini-card">'
            f'<h3>{html.escape(v["name"])}</h3>'
            f'<div><strong>聯絡：</strong>{html.escape(v["phone"])}</div>'
            f'<div><strong>冬日營業：</strong>{html.escape(v["winterHours"])}</div>'
            f'<div><strong>5 人座 SUV：</strong>{html.escape(v["suvRate"])}</div>'
            f'<div><strong>9 人座商旅：</strong>{html.escape(v["mpv9Rate"])}</div>'
            f'<div><strong>CYI 17:00 接機：</strong>{html.escape(v["cyi1700Fit"])}</div>'
            f'<div style="color:var(--teal);font-weight:700">✨ {html.escape(v["highlight"])}</div>'
            f'</div>'
        )

    bag_v = v16.get("baggageAndSouvenirs", {})
    bag_rules_li = "".join(f'<li>{html.escape(r)}</li>' for r in bag_v.get("packingRules", []))
    souvenir_cards = "".join(
        f'<div class="v16-mini-card">'
        f'<h3>{html.escape(sv["item"])}</h3>'
        f'<div><strong>保存期限：</strong>{html.escape(sv["shelfLife"])}</div>'
        f'<div><strong>帶回攻略：</strong>{html.escape(sv["strategy"])}</div>'
        f'</div>'
        for sv in bag_v.get("souvenirStrategy", [])
    )

    CORE_QIDS = {"q_party", "q_duration", "q_window", "q_stay_track"}
    core_vote_blocks = []
    opt_vote_blocks = []
    for q in canonical["voteQuestions"]:
        is_multi = q["mode"] == "multi"
        inp_type = "checkbox" if is_multi else "radio"
        q_id = html.escape(q["id"])
        opts_html = []
        for opt in q["options"]:
            oid = html.escape(opt["id"])
            input_id = f"vote_{q_id}_{oid}"
            opts_html.append(
                f'<label class="vote-opt" for="{input_id}">'
                f'<input id="{input_id}" type="{inp_type}" name="q_{q_id}" value="{oid}" data-qid="{q_id}" data-mode="{q["mode"]}" data-mkey="{html.escape(q.get("multiKey", ""))}">'
                f'<span>{html.escape(opt["label"])}</span>'
                f'</label>'
            )
        scooter_warn = ""
        if q["id"] == "q_party":
            scooter_warn = (
                '<div id="vote-scooter-warning" class="alert-box alert-danger" style="margin:10px 0 0" hidden>'
                '<strong>⚠️ 選擇「改租機車」前請先確認這 4 件事：</strong>'
                '<ul style="margin:6px 0 0;padding-left:20px">'
                '<li><strong>強側風風險：</strong>1–2 月東北季風常態 4–6 級、陣風 7–9 級，騎經<strong>跨海大橋、白沙海堤、西嶼、風櫃洞</strong>側風極強，雙載易飄移。</li>'
                '<li><strong>風寒體感僅 10–12°C：</strong>馬公→西嶼單程 45–50 分鐘，寒風吹拂手腳易凍僵，遇冷雨也無法像汽車直接進暖氣車內。</li>'
                '<li><strong>行李無處載＋5 人須 1 人獨騎：</strong>4–6 人冬衣行李箱無法用機車載，機場往返＆退房後必須另找民宿接駁寄放；5 人團第 3 台機車須有 1 人單獨騎乘。</li>'
                '<li><strong>整趟其實沒省多少：</strong>雙載 2–3 台每人整趟約 NT$400–600，只比租汽車（約 NT$988–1,008/人）省約 <strong>NT$450–600</strong>；僅建議「只待馬公市區＋湖西近郊」時考慮。</li>'
                '</ul></div>'
            )
        block_html = (
            f'<fieldset class="vote-q" data-qid="{q_id}">'
            f'<legend>{html.escape(q["title"])}</legend>'
            f'<div class="vote-opts">{"".join(opts_html)}</div>'
            f'{scooter_warn}'
            f'</fieldset>'
        )
        if q["id"] in CORE_QIDS:
            core_vote_blocks.append(block_html)
        else:
            opt_vote_blocks.append(block_html)

    pack_groups: dict[str, list[dict[str, str]]] = {}
    for item in canonical["packingChecklist"]:
        pack_groups.setdefault(item["group"], []).append(item)
    pack_html = []
    for gname, items in pack_groups.items():
        rows = []
        for it in items:
            iid = html.escape(it["id"])
            rows.append(
                f'<label class="chk-row" for="chk_{iid}">'
                f'<input id="chk_{iid}" type="checkbox" data-chk-id="{iid}">'
                f'<span>{html.escape(it["label"])}</span>'
                f'</label>'
            )
        pack_html.append(f'<div class="pack-group"><h4>{html.escape(gname)}</h4>{"".join(rows)}</div>')

    return f"""<!DOCTYPE html>
<html lang="zh-Hant" data-radius="soft">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>2027 寒假澎湖慢旅｜行程路線・預算試算＆朋友投票網</title>
  <meta name="description" content="2027 寒假澎湖慢旅提案（4–6人｜3天2夜/4天3夜）：先看路線地圖與人均預算，再填你有空的日期與住宿偏好，隨時可回來調整。" />
  <meta name="theme-color" content="#F7F4EE" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="2027 寒假澎湖慢旅｜一起來看路線＆填有空時段" />
  <meta property="og:description" content="4–6 人 3天2夜／4天3夜人均試算、互動路線地圖與跨手機投票，不急著馬上決定，有空點進來看看！" />
  <meta property="og:url" content="{site_url}" />
  <meta property="og:image" content="{site_url}og-cover.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Crect width='24' height='24' rx='6' fill='%23151E27'/%3E%3Cpath d='M3 16c3-2 6 2 9 0s6-2 9 0v5H3z' fill='%230E6B64'/%3E%3Ccircle cx='17' cy='7.5' r='2.5' fill='%23F7F4EE'/%3E%3C/svg%3E" />
  <link rel="apple-touch-icon" href="apple-touch-icon.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700&family=Noto+Serif+TC:wght@600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.min.css" crossorigin="" />
  <style>
{SITE_CSS_BLOCK}
  </style>
  <script>document.documentElement.classList.add('m-enter');setTimeout(function(){{document.documentElement.classList.add('m-enter-done');}},750);</script>
</head>
<body>
  <a class="skip-link" href="#main-content">跳至主要內容</a>
  <div class="no-js-banner">
    目前為純靜態預覽模式（可能是在 iPhone「檔案」或雲端硬碟 App 內開啟）。若要啟用即時試算、動態公休與跨手機雲端投票，請改用 <strong>Safari</strong> 或電腦瀏覽器開啟線上網址。
  </div>

  <header class="hero-wrap">
    <div class="hero" data-enter>
      {hero_img_html}
      <div class="hero-scrim" aria-hidden="true"></div>
      <div class="hero-content">
        <p class="hero-kicker">2027 寒假澎湖慢旅 · 4–6 人揪團提案</p>
        <h1 class="hero-title">澎湖冬日玄武岩慢旅。</h1>
        <p class="hero-sub">人數與日期都還沒急著拍板！先看看 4 區路線、算算嘉義直飛＋包車分攤預算，有空隨時加入名單填一下你方便的時段與住宿偏好。</p>
        <div class="hero-meta-row">
          <span class="hero-chip">嘉義 CYI 直飛 35 分 · 避開春節連假 02/04–02/10 前後</span>
          <span class="hero-chip" id="hero-budget-chip">預估 NT$ 8,900／人起（3天2夜・4人）</span>
          <span class="hero-chip" id="hero-count-chip">目前 0 人加入表態</span>
        </div>
        <div class="hero-cta-row">
          <button type="button" class="hero-btn-primary" data-jump-tab="vote" data-jump-target="vote-voter-bar">{SITE_ICONS["plus"]}<span>我有興趣・5 秒加入表態</span></button>
          <button type="button" class="hero-btn-ghost" data-jump-tab="tides" data-jump-target="route-map-card">{SITE_ICONS["map"]}<span>看 4 區互動路線地圖</span></button>
          <button type="button" class="hero-btn-ghost" id="hero-share-btn">{SITE_ICONS["link"]}<span>複製網址丟群組</span></button>
          <span id="hero-share-fb" style="font-size:0.84rem;color:#B4E0DF;font-weight:700" aria-live="polite"></span>
        </div>
      </div>
    </div>
  </header>

  <nav class="sticky-nav" aria-label="主導覽">
    <div class="nav-inner">
      <span class="nav-brand-mini">2027 澎湖慢旅</span>
      <div class="tab-bar" role="tablist">
        <button class="tab-btn" role="tab" id="tab-overview" aria-selected="true" aria-controls="panel-overview" data-tab="overview">{SITE_ICONS["calc"]}<span>1. 旅程亮點・試算</span></button>
        <button class="tab-btn" role="tab" id="tab-tides" aria-selected="false" aria-controls="panel-tides" data-tab="tides">{SITE_ICONS["map"]}<span>2. 路線地圖・行程</span></button>
        <button class="tab-btn" role="tab" id="tab-vote" aria-selected="false" aria-controls="panel-vote" data-tab="vote">{SITE_ICONS["vote"]}<span>3. 我要參加</span></button>
        <button class="tab-btn" role="tab" id="tab-consensus" aria-selected="false" aria-controls="panel-consensus" data-tab="consensus">{SITE_ICONS["check"]}<span>4. 共識＆清單</span><span class="tab-count-badge" id="tab-count-badge">0人</span></button>
        <span class="tab-indicator" id="tab-indicator" aria-hidden="true"></span>
      </div>
      <div id="sync-status-pill" class="sync-badge">連線同步中（{room}）</div>
    </div>
  </nav>

  <main class="wrap" id="main-content">
    <!-- PANEL 1: OVERVIEW & LIVE CALCULATOR -->
    <section id="panel-overview" class="panel" role="tabpanel" aria-labelledby="tab-overview">
      <div class="story-grid" aria-label="這趟澎湖慢旅的三個特色">
        <article class="story-card">
          <span class="story-num">01 / 35 分直飛</span>
          <h3>嘉義直飛免搭船</h3>
          <p>每年 10 月中～3 月底布袋港客輪停航，直接從嘉義 CYI 搭立榮 35 分鐘抵馬公（台中 RMQ／高雄 KHH 皆有備援），省時又免暈船。</p>
        </article>
        <article class="story-card">
          <span class="story-num">02 / 暖氣汽車與海鮮</span>
          <h3>汽車慢遊配現流海鮮</h3>
          <p>東北季風下不騎機車吹冷風，開暖氣汽車跑跨海大橋、二崁與大菓葉玄武岩，晚上大啖市區清蒸海鮮與熱甜湯。</p>
        </article>
        <article class="story-card">
          <span class="story-num">03 / 人數日期都彈性</span>
          <h3>先表態再慢慢敲梯次</h3>
          <p>4 到 6 人、3 天 2 夜或 4 天 3 夜都能算，寒假各梯次可複選，讓朋友有空點開 5 秒留下意願就好。</p>
        </article>
      </div>

      <div class="rule-strip">
        <strong>這趟冬遊先幫大家做好的功課：</strong>① 每年 10 月中～3 月底<strong>嘉義布袋港客輪全面停航</strong>，交通採<strong>嘉義機場（CYI）立榮直飛（16:25 去 / 15:10 回）</strong>，台中（RMQ）/ 高雄（KHH）可作備援；② 避開 <code>02/03–02/11</code> 春節管制期（1 月底 <code>01/26–02/01</code> 檔期皆可選）；③ 寒假東北季風較強（體感 10–13°C），島內<strong>推薦租汽車保暖</strong>（試算與投票仍保留機車選項，點選可見完整冬風安全與行李說明）。
      </div>

      <article class="card" id="calc-card">
        <p class="section-tag">01 · 費用試算</p>
        <h2>即時費用試算器（4 / 5 / 6 人 × 3D2N / 4D3N）</h2>
        <p class="section-desc">切換下方人數、天數與住宿，即時算給大家看每人分攤與整團花費（機票先以立榮全額表抓上限，訂到早鳥只會更省）。</p>

        <div class="grid-2">
          <div class="ctrl-group">
            <span class="ctrl-label">同行人數</span>
            <div class="seg-row" id="calc-size-btns">
              <button type="button" class="seg-btn active" data-calc-size="4">4 人團</button>
              <button type="button" class="seg-btn" data-calc-size="5">5 人團</button>
              <button type="button" class="seg-btn" data-calc-size="6">6 人團</button>
            </div>
          </div>
          <div class="ctrl-group">
            <span class="ctrl-label">旅遊天數</span>
            <div class="seg-row" id="calc-dur-btns">
              <button type="button" class="seg-btn active" data-calc-dur="3d2n">3 天 2 夜（精實剛好）</button>
              <button type="button" class="seg-btn" data-calc-dur="4d3n">4 天 3 夜（放空緩衝）</button>
            </div>
          </div>
        </div>

        <div class="grid-3">
          <div class="ctrl-group">
            <label class="ctrl-label" for="calc-flight-select">出發機場航線</label>
            <select id="calc-flight-select" class="ui-select"></select>
          </div>
          <div class="ctrl-group">
            <label class="ctrl-label" for="calc-car-select">澎湖租車配置</label>
            <select id="calc-car-select" class="ui-select"></select>
          </div>
          <div class="ctrl-group">
            <label class="ctrl-label" for="calc-stay-select">試算旅宿選擇</label>
            <select id="calc-stay-select" class="ui-select"></select>
          </div>
        </div>

        <div id="calc-car-warning" class="alert-box alert-danger" hidden></div>

        <div class="budget-hero">
          <div>
            <div class="ctrl-label" id="calc-summary-tag">4 人 × 3 天 2 夜 × 嘉義 CYI 直飛</div>
            <div class="budget-big tabular" id="calc-per-person">NT$ 8,900 <span style="font-size:1rem;font-weight:600">/ 人</span></div>
          </div>
          <div class="tabular" style="text-align:right">
            <div class="ctrl-label">整團預估總額（含機票＋車＋宿＋餐飲）</div>
            <div class="budget-group-val" id="calc-group-total">NT$ 35,600</div>
          </div>
        </div>

        <div class="table-scroll" tabindex="0" role="region" aria-label="費用項目明細表">
          <table class="budget-table tabular">
            <thead><tr><th>費用項目</th><th>明細說明</th><th style="text-align:right">每人金額</th></tr></thead>
            <tbody id="calc-breakdown-body"></tbody>
          </table>
        </div>

        <div class="quick-jump-row" aria-label="頁內快速跳轉">
          <button type="button" class="jump-chip" data-jump-tab="overview" data-jump-target="stays-section">看 11 家冬季有營業旅宿 ↓</button>
          <button type="button" class="jump-chip" data-jump-tab="overview" data-jump-target="v16-car-rental-details" data-open-details="v16-car-rental-details">車行比價（排除 7 座）↓</button>
          <button type="button" class="jump-chip" data-jump-tab="overview" data-jump-target="v16-baggage-details" data-open-details="v16-baggage-details">立榮 10+7kg ＆ 伴手禮 ↓</button>
          <button type="button" class="jump-chip" data-jump-tab="tides" data-jump-target="route-map-card">看 4 區路線地圖 →</button>
        </div>
      </article>

      <article class="card" id="stays-section">
        <p class="section-tag">02 · 精選旅宿</p>
        <h2>三大住宿賽道實查總覽（11 家冬季有營業）</h2>
        <p class="section-desc">所有旅宿皆已排除冬季休館店家，並整理好精選 Top 3（<strong>好漫行旅／澎澄飯店／朗朗山水</strong>）及各家床型、暖氣與停車條件，點「套用至試算器」就能直接算房價。</p>
        <div class="seg-row" id="stay-track-filters" style="margin-bottom:0.9rem">
          <button type="button" class="filter-btn active" data-track-filter="top3">精選 Top 3</button>
          <button type="button" class="filter-btn" data-track-filter="all">全部 11 家</button>
          <button type="button" class="filter-btn" data-track-filter="city">賽道 1｜馬公市區</button>
          <button type="button" class="filter-btn" data-track-filter="south">賽道 2｜山水南環＆包棟</button>
          <button type="button" class="filter-btn" data-track-filter="north">賽道 3｜湖西白沙西嶼</button>
        </div>
        <div class="grid-3" id="stays-grid">
          {"".join(stays_static_cards)}
        </div>
      </article>

      <details class="card v16-details" id="v16-car-rental-details">
        <summary>馬公機場 4 家車行比價（祥發／博明／六合／中興樂夏＋AVIS 備援・排除 7 人座 Sienta）</summary>
        <div class="v16-details-body">
          <div class="alert-box alert-danger" style="margin:0">
            <strong>車型提醒：</strong>{html.escape(car_v.get("exclusionWarning", ""))}
          </div>
          <div class="alert-box" style="margin:0">
            <strong>保險與冬風提醒：</strong>{html.escape(car_v.get("insuranceTip", ""))}
          </div>
          <div class="v16-chip-row">{car_rate_chips}</div>
          <div class="grid-2">{"".join(car_vendor_cards)}</div>
        </div>
      </details>

      <details class="card v16-details" id="v16-baggage-details">
        <summary>立榮 10kg 託運＋7kg 手提＆伴手禮不超重攻略（黑糖糕 vs 干貝醬宅配）</summary>
        <div class="v16-details-body">
          <div class="v16-mini-card">
            <div><strong>執飛機型：</strong>{html.escape(bag_v.get("aircraft", ""))}</div>
            <div><strong>免費託運：</strong>{html.escape(bag_v.get("checkedLimit", ""))}</div>
            <div><strong>免費手提：</strong>{html.escape(bag_v.get("carryOnLimit", ""))}</div>
            <div><strong>超重費率：</strong>{html.escape(bag_v.get("excessFee", ""))}</div>
          </div>
          <div class="alert-box" style="margin:0">
            <strong>打包不超重守則：</strong>
            <ul style="margin:6px 0 0;padding-left:20px">{bag_rules_li}</ul>
          </div>
          <div class="grid-3">{"".join(souvenir_cards)}</div>
        </div>
      </details>

      <div class="panel-next-bar">
        <span class="panel-next-hint">對人均預算與住宿有個概念了？接著看看每天實際路線怎麼跑：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="tides">{SITE_ICONS["map"]}<span>下一步：看 4 區互動路線地圖</span>{SITE_ICONS["arrow"]}</button>
          <button type="button" class="action-btn" data-jump-tab="vote">{SITE_ICONS["vote"]}<span>直接去填意願</span></button>
        </div>
      </div>
    </section>

    <!-- PANEL 2: TIDES, CLOSURES & ITINERARY -->
    <section id="panel-tides" class="panel" role="tabpanel" aria-labelledby="tab-tides" hidden>
      <article class="card" id="route-map-card">
        <div class="tide-quick-bar">
          <div class="grid-2">
            <div class="ctrl-group">
              <label class="ctrl-label" for="tide-window-select">預覽候選梯次（皆避開春節連假 02/04–02/10 前後）</label>
              <select id="tide-window-select" class="ui-select"></select>
            </div>
            <div class="ctrl-group">
              <span class="ctrl-label">天數視角</span>
              <div class="seg-row" id="tide-dur-btns">
                <button type="button" class="seg-btn active" data-tide-dur="3d2n">3 天 2 夜</button>
                <button type="button" class="seg-btn" data-tide-dur="4d3n">4 天 3 夜</button>
              </div>
            </div>
          </div>
        </div>

        <div class="route-toolbar">
          <div>
            <p class="section-tag">03 · 互動地圖</p>
            <h2 style="margin:0 0 0.25rem">互動路線地圖＆晴雨切換</h2>
            <p class="section-desc" style="margin:0">依所選梯次與天數繪製分區動線（<code>MZG</code> 機場、<code>P</code> 市區停車場、<code>①②③④</code> 順序站點），離線時自動切換為向量澎湖地圖。</p>
          </div>
          <div id="map-engine-pill" class="sync-badge offline">載入路線地圖中...</div>
        </div>

        <div class="route-toolbar">
          <div class="weather-toggle" id="weather-mode-toggle" role="group" aria-label="晴雨行程模式切換">
            <button type="button" class="weather-btn active" data-weather-mode="sunny" aria-pressed="true">{SITE_ICONS["sun"]}<span>晴天戶外版</span></button>
            <button type="button" class="weather-btn" data-weather-mode="windy" aria-pressed="false">{SITE_ICONS["wind"]}<span>強風／雨天備案</span></button>
          </div>
          <button type="button" id="map-engine-toggle-btn" class="mini-btn" hidden>切換離線向量圖</button>
        </div>

        <div class="day-pills" id="map-day-pills" role="group" aria-label="地圖天數篩選">
          <button type="button" class="day-pill active" data-map-day="all" aria-pressed="true">全部天數</button>
          <button type="button" class="day-pill" data-map-day="1" aria-pressed="false">Day 1</button>
          <button type="button" class="day-pill" data-map-day="2" aria-pressed="false">Day 2</button>
          <button type="button" class="day-pill" data-map-day="3" aria-pressed="false">Day 3</button>
          <button type="button" class="day-pill" data-map-day="4" aria-pressed="false" hidden>Day 4</button>
        </div>

        <div class="zone-legend" aria-label="分區圖例">
          <span class="zone-pill" style="background:#CCFBF1;color:#0F766E"><span class="zone-dot" style="background:#0D9488"></span>A 馬公市區</span>
          <span class="zone-pill" style="background:#FEF3C7;color:#92400E"><span class="zone-dot" style="background:#D97706"></span>B 湖西奎壁山</span>
          <span class="zone-pill" style="background:#DBEAFE;color:#1D4ED8"><span class="zone-dot" style="background:#2563EB"></span>C 北環西嶼</span>
          <span class="zone-pill" style="background:#FFE4E6;color:#BE123C"><span class="zone-dot" style="background:#E11D48"></span>D 南環山水</span>
          <span class="zone-pill" style="background:#F1F5F9;color:#334155">MZG 機場 ／ 市區停車場</span>
        </div>

        <div class="route-map-stage">
          <div id="route-leaflet-map" hidden></div>
          <div id="route-svg-map" class="svg-map-wrap"></div>
        </div>

        <div id="map-day-action-bar" class="map-day-bar"></div>
      </article>

      <article class="card" id="itinerary-card">
        <div class="route-toolbar" style="margin-bottom:0.5rem">
          <div>
            <p class="section-tag">04 · 行程時間軸</p>
            <h2 id="itinerary-title" style="margin:0">動態慢旅時間軸（依所選梯次潮汐自動編排）</h2>
          </div>
          <div class="weather-toggle" role="group" aria-label="時間軸晴雨切換">
            <button type="button" class="weather-btn active" data-weather-mode="sunny" aria-pressed="true">{SITE_ICONS["sun"]}<span>晴天戶外版</span></button>
            <button type="button" class="weather-btn" data-weather-mode="windy" aria-pressed="false">{SITE_ICONS["wind"]}<span>強風／雨天備案</span></button>
          </div>
        </div>
        <div id="itinerary-body"></div>
      </article>

      <article class="card">
        <p class="section-tag">05 · 潮汐與公休</p>
        <h2>梯次連動｜奎壁山官方潮汐 × 餐廳週休引擎</h2>
        <p class="section-desc">切換上方候選梯次與天數，立即對齊澎管處 116 年 1–2 月官方潮汐表與週一～週日公休警戒。</p>
        <div id="tide-window-summary" class="alert-box"></div>
        <div class="table-scroll" tabindex="0" role="region" aria-label="奎壁山官方潮汐表">
          <table class="tide-table tabular">
            <thead><tr><th>日期</th><th>滿潮</th><th>乾潮</th><th>官方安全通行時段</th><th>CYI 行程建議</th></tr></thead>
            <tbody id="tide-table-body"></tbody>
          </table>
        </div>
      </article>

      <article class="card">
        <p class="section-tag">06 · 冬季餐廳與咖啡</p>
        <h2>澎湖冬季實營美食、咖啡與強風備案（即時公休偵測）</h2>
        <div class="alert-box alert-danger">
          <strong>冬季停業排雷：</strong>① <strong>玉冠嫩仙草</strong>（11–2 月冬休放寒假）已排除，改排冬季有開的<strong>紫玉仙草</strong>；② <strong>澎湖龜雞蛋糕</strong>停業不納入；③ 西嶼<strong>清心飲食店</strong>冬季週一～五無晚餐（僅開午餐 11:00–14:00），且僅收現金。
        </div>
        <div id="spots-closure-list"></div>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">看完每天動線與晴雨備案了嗎？有空可以投下你方便的梯次與想法：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="vote">{SITE_ICONS["vote"]}<span>去填寫投票意願</span>{SITE_ICONS["arrow"]}</button>
        </div>
      </div>
    </section>

    <!-- PANEL 3: MULTI-VOTER VOTE -->
    <section id="panel-vote" class="panel" role="tabpanel" aria-labelledby="tab-vote" hidden>
      <article class="card">
        <p class="section-tag">07 · 開放朋友加入</p>
        <h2>我要參加・5 秒加入名單與表態（隨時可改）</h2>
        <p class="section-desc">不限人數！輸入你的名字、選一個喜歡的小圓點顏色，再勾選核心 4 題（約 1 分鐘），系統會自動同步至房間 <code>{room}</code>；時間或想法有變動隨時回來微調就好。</p>

        <div class="voter-bar" id="vote-voter-bar">
          <div class="voter-top">
            <span id="voter-mode-badge">跨裝置雲端同步・即時更新</span>
            <span id="progress-readout">核心 4 題進度：0 / 4 題</span>
          </div>
          <div class="join-inline-form" id="join-friend-bar">
            <input id="new-friend-nick" class="nick-input" type="text" maxlength="20" placeholder="輸入你的名字或暱稱（例：阿明 / 小美）" aria-label="輸入你的名字或暱稱" />
            <div class="color-swatches" id="color-swatches" role="group" aria-label="選擇代表色"></div>
            <button type="button" id="join-friend-btn" class="action-btn primary">{SITE_ICONS["plus"]}<span>加入／開始填寫</span></button>
          </div>
          <div class="voter-tabs" id="voter-tabs-container" role="group" aria-label="切換填寫成員"></div>
          <div class="bar-actions">
            <span id="active-voter-hint">輸入名字加入，或點上方朋友頭像切換編輯</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button type="button" id="manual-sync-btn" class="action-btn">{SITE_ICONS["sync"]}<span>立即同步</span></button>
              <button type="button" id="tools-toggle-btn" class="action-btn" aria-expanded="false" aria-controls="voter-tools-drawer">管理身分</button>
            </div>
          </div>
          <div class="tools-drawer" id="voter-tools-drawer">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
              <span style="font-size:0.86rem;color:var(--ink-muted)">想重填或清空目前選取朋友的紀錄，可在這裡清除（不影響他人）：</span>
              <button type="button" id="reset-active-voter-btn" class="action-btn danger">{SITE_ICONS["trash"]}<span>清空目前身分投票</span></button>
            </div>
          </div>
        </div>

        <div class="live-budget-strip" id="vote-budget-pill" aria-live="polite">
          <span id="vote-budget-tags">目前試算條件：4 人 × 3天2夜 × 嘉義 CYI 直飛</span>
          <strong id="vote-budget-figure" class="tabular">預估 NT$ 8,900／人（整團 NT$ 35,600）</strong>
        </div>

        <div id="vote-progress-box" class="vote-progress-box">
          <div class="vote-progress-head">
            <span id="vote-progress-text">核心 4 題進度：0 / 4 題（約 1 分鐘完成）</span>
            <button type="button" class="mini-btn" id="vote-done-jump-btn" data-jump-tab="consensus" hidden>查看大家共識排行 →</button>
          </div>
          <div class="consensus-bar"><div class="consensus-fill" id="vote-progress-fill" style="width:0%"></div></div>
        </div>

        <p id="vote-lock-notice" class="vote-lock-notice" hidden>🔒 請先在上方輸入你的名字並按「加入／開始填寫」，選項才會開放勾選（避免改到別人的答案）。</p>
        <form id="vote-form">
          {"".join(core_vote_blocks)}
          <details class="vote-optional-details" id="vote-optional-details">
            <summary>
              <span>進階偏好與飲食忌口（選填：必吃美食／過敏忌口／雨天備案）</span>
              <span id="vote-opt-badge" class="opt-pill">選填</span>
            </summary>
            <div class="vote-optional-body">
              {"".join(opt_vote_blocks)}
            </div>
          </details>
        </form>

        <details id="sync-advanced-details" style="margin-top:1rem;padding:0.65rem 0.85rem;background:var(--surface-alt);border-radius:10px">
          <summary>進階雲端同步設定（預設已連線共用房間 {room}）</summary>
          <div class="grid-2" style="margin-top:0.65rem">
            <div>
              <label class="ctrl-label" for="sync-endpoint-input">Apps Script Web App 網址</label>
              <input id="sync-endpoint-input" class="sync-input" type="url" value="{endpoint}" />
            </div>
            <div>
              <label class="ctrl-label" for="sync-room-input">房間代碼（2–40 碼）</label>
              <input id="sync-room-input" class="sync-input" type="text" maxlength="40" value="{room}" />
            </div>
          </div>
          <div style="display:flex;gap:0.5rem;margin-top:0.65rem;flex-wrap:wrap">
            <button type="button" id="apply-sync-cfg-btn" class="action-btn primary">套用並同步</button>
            <button type="button" id="offline-sync-btn" class="action-btn">切換為單機離線</button>
          </div>
        </details>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">勾選後已自動即時儲存，來看看目前大家的交集情況：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="consensus">{SITE_ICONS["check"]}<span>下一步：看目前共識＆分享連結</span>{SITE_ICONS["arrow"]}</button>
        </div>
      </div>
    </section>

    <!-- PANEL 4: CONSENSUS, BOOKING TIMELINE, ICS & CHECKLIST -->
    <section id="panel-consensus" class="panel" role="tabpanel" aria-labelledby="tab-consensus" hidden>
      <article class="card">
        <p class="section-tag">08 · 即時共識</p>
        <h2>目前大家選了什麼？即時共識＆交集排行</h2>
        <div id="consensus-diet-alert" class="alert-box" hidden></div>
        <div id="consensus-voters-summary" class="grid-3" style="margin-bottom:1rem"></div>
        <div id="consensus-leaderboard"></div>
      </article>

      <article class="card">
        <p class="section-tag">09 · 分享給朋友</p>
        <h2>丟給朋友一起看＆離線 QR Code</h2>
        <p class="section-desc">複製共用網址貼到 LINE 群組，或掃描下方 QR Code，每位朋友打開就能看到同一份行程與投票房間。</p>
        <div class="seg-row" id="share-actions-row">
          <button type="button" id="copy-room-url-btn" class="action-btn primary">{SITE_ICONS["link"]}<span>複製共用投票網址</span></button>
          <button type="button" id="copy-voter-url-btn" class="action-btn">{SITE_ICONS["user"]}<span>複製目前成員直連</span></button>
          <button type="button" id="copy-relay-url-btn" class="action-btn">{SITE_ICONS["download"]}<span>複製離線快照網址</span></button>
        </div>
        <div id="copy-feedback" style="font-size:0.84rem;color:var(--teal-deep);margin-top:0.45rem;min-height:20px" aria-live="polite"></div>
        <div class="qr-wrap" id="qr-container"></div>
      </article>

      <article class="card" id="line-summary-card">
        <p class="section-tag">09B · LINE 群組速報</p>
        <h2>LINE 群組揪團進度摘要（一鍵貼群組催票）</h2>
        <p class="section-desc">自動彙整目前已加入人數、最熱門梯次與住宿共識，點一鍵複製直接貼進 LINE 群組就能繼續揪朋友。</p>
        <div class="seg-row">
          <button type="button" id="copy-summary-btn" class="action-btn primary">{SITE_ICONS["copy"]}<span>一鍵複製 LINE 群組摘要</span></button>
          <button type="button" id="share-summary-btn" class="action-btn" hidden>{SITE_ICONS["share"]}<span>用手機分享給朋友</span></button>
        </div>
        <textarea id="summary-output" class="code-textarea" readonly rows="8" aria-label="LINE 群組揪團進度摘要"></textarea>
      </article>

      <article class="card" id="phased-booking-card">
        <p class="section-tag">10 · 預訂順序與行事曆</p>
        <h2>確定人數與日期後的預訂步驟＆行事曆匯出（.ics）</h2>
        <p class="section-desc">不急著現在就訂！等大家人數與梯次都對好之後，再依這 4 個順序處理機票、住宿、租車與餐廳即可（立榮國內線一般開放起飛前 60 天訂位）。</p>
        <ol style="padding-left:1.25rem;margin:0 0 0.95rem;font-size:0.92rem;display:grid;gap:0.4rem">
          <li><strong>Step 1｜確定人數與梯次後訂機票</strong>：優先查立榮 <strong>嘉義 CYI ⇄ 馬公 MZG</strong>（每日僅 1 班 70 座，若該日滿位可切換台中 RMQ / 高雄 KHH）。</li>
          <li><strong>Step 2｜機票確定後同日鎖定住宿＆租車</strong>：下訂 4–6 人旅宿／包棟（先問清楚<strong>暖氣與天候退改條款</strong>）＋ 預訂馬公機場汽車（9 人座數量較少優先訂）。</li>
          <li><strong>Step 3｜出發前 2–3 週預約熱門餐廳</strong>：LINE 預約阿華漁村（<code>@733bhsme</code>）、來福海鮮或鮮食堂；如有不吃牛／全熟需求可一併備註。</li>
          <li><strong>Step 4｜出發前 72 小時看風力與潮汐</strong>：核對中央氣象署風力預報與澎管處奎壁山公告；提醒全員攜帶<strong>身分證正本＆防風連帽外套</strong>。</li>
        </ol>
        <div class="seg-row">
          <button type="button" id="download-dynamic-ics-btn" class="action-btn primary">{SITE_ICONS["calendar"]}<span>下載目前試算梯次 .ics 行事曆</span></button>
          <a class="action-btn" href="penghu-2027-3d2n.ics" download>{SITE_ICONS["download"]}<span>3天2夜範本 .ics</span></a>
          <a class="action-btn" href="penghu-2027-4d3n.ics" download>{SITE_ICONS["download"]}<span>4天3夜範本 .ics</span></a>
        </div>
      </article>

      <article class="card">
        <p class="section-tag">11 · 打包檢查清單</p>
        <h2>冬日澎湖防風打包＆行前共用檢查清單（跨手機同步）</h2>
        <p class="section-desc">出發前再慢慢對就好，勾選後自動同步至房間 <code>{room}</code>。（重要備註：請備妥耳塞＋眼罩防海風聲與機上小憩。）</p>
        <div id="packing-checklist-box">
          {"".join(pack_html)}
        </div>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">想再確認每天路線與晴雨備案，或重算分攤費用？</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="tides">{SITE_ICONS["map"]}<span>回到互動路線地圖</span></button>
          <button type="button" class="action-btn" data-jump-tab="overview">{SITE_ICONS["calc"]}<span>回試算＆旅宿</span></button>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div>2027 寒假澎湖慢旅提案 · 共用同步房間 <code>{room}</code> · 所有時刻與票價依實查資料建置</div>
      <div class="footer-links">
        <button type="button" class="footer-link" data-jump-tab="overview">試算與住宿</button>
        <button type="button" class="footer-link" data-jump-tab="tides">路線地圖・行程</button>
        <button type="button" class="footer-link" data-jump-tab="vote">我要投票</button>
        <button type="button" class="footer-link" data-jump-tab="consensus">共識與清單</button>
      </div>
    </div>
  </footer>

  <nav class="mobile-bottom-nav" aria-label="手機快捷導覽">
    <button type="button" class="mobile-nav-btn active" data-mobile-tab="overview" aria-current="page">{SITE_ICONS["calc"]}<span>試算</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="tides">{SITE_ICONS["map"]}<span>地圖</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="vote">{SITE_ICONS["vote"]}<span>參加</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="consensus">{SITE_ICONS["check"]}<span>共識</span></button>
  </nav>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="canonical-data" type="application/json">{canonical_json}</script>
  <script id="route-map-data" type="application/json">{route_json}</script>
  <script>{QR_JS_BLOCK}</script>
  <script>{SYNC_JS_BLOCK}</script>
  <script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.min.js" crossorigin=""></script>
  <script>{ROUTE_MAP_JS_BLOCK}</script>
  <script>(function () {{
    'use strict';
    document.documentElement.classList.add('js-ready');
    var DATA = JSON.parse(document.getElementById('canonical-data').textContent);
    var ROUTE_DATA = JSON.parse(document.getElementById('route-map-data').textContent);
    var routeMapCtrl = window.PenghuRouteMap.createRouteMapController({{ routeData: ROUTE_DATA, canonicalData: DATA }});
    var DEFAULT_ENDPOINT = DATA.meta.appsScriptEndpoint;
    var DEFAULT_ROOM = DATA.meta.defaultRoom || 'penghu2027';
    var LOCAL_STATE_KEY = 'penghu_2027_app_state_v1';
    var PRESET_VOTER_IDS = ['v1', 'v2', 'v3', 'v4', 'v5', 'v6'];
    var DEFAULT_NAMES = {{ v1: '成員 1', v2: '成員 2', v3: '成員 3', v4: '成員 4', v5: '成員 5', v6: '成員 6' }};
    var SWATCH_COLORS = ['#0F4C5C', '#B6524A', '#2E6F5E', '#6B5B45', '#3E5C8A', '#8B4A6B', '#7A6320', '#2C6E7A'];
    var VOTER_ID_RE = /^[a-zA-Z0-9_-]{{1,32}}$/;
    var WEEKDAY_ZH = ['日', '一', '二', '三', '四', '五', '六'];
    var CIRCLED_NUMS = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩', '⑪', '⑫'];

    var app = {{
      activeTab: 'overview',
      activeVoter: '',
      selectedColorIdx: 0,
      calc: {{ size: 4, duration: '3d2n', flightId: 'cyi', carId: 'c1_suv4', stayId: 'S03', windowId: 'winA' }},
      voters: {{}},
      checklist: {{}},
      trackFilter: 'top3',
      weatherMode: 'sunny',
      mapDay: 'all'
    }};

    function getRealVoteKeys(v) {{
      if (!v || !v.votes) return [];
      return Object.keys(v.votes).filter(function (k) {{
        return k.charAt(0) !== '_' && Boolean(v.votes[k]);
      }});
    }}

    function getVoterPickCount(v) {{
      if (!v) return 0;
      var multi = 0;
      if (v.multiPicks) {{
        Object.keys(v.multiPicks).forEach(function (k) {{
          if (Array.isArray(v.multiPicks[k]) && v.multiPicks[k].length > 0) multi += 1;
        }});
      }}
      return getRealVoteKeys(v).length + multi;
    }}

    function hasRealVotes(v) {{
      return getVoterPickCount(v) > 0;
    }}

    function getCoreProgressCount(v) {{
      if (!v) return 0;
      var c = 0;
      if (v.votes && v.votes.q_party) c += 1;
      if (v.votes && v.votes.q_duration) c += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.window) && v.multiPicks.window.length > 0) c += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.stay) && v.multiPicks.stay.length > 0) c += 1;
      return c;
    }}

    function getVoterDisplayName(vid) {{
      var v = app.voters[vid];
      if (v && v.nickname) return v.nickname;
      return DEFAULT_NAMES[vid] || vid;
    }}

    function getVoterColor(vid, fallbackIdx) {{
      var v = app.voters[vid];
      if (v && v.votes && v.votes._color !== undefined) {{
        var ci = parseInt(v.votes._color, 10);
        if (!isNaN(ci) && ci >= 0 && ci < SWATCH_COLORS.length) return SWATCH_COLORS[ci];
      }}
      var presetIdx = PRESET_VOTER_IDS.indexOf(vid);
      if (presetIdx !== -1) return SWATCH_COLORS[presetIdx % SWATCH_COLORS.length];
      return SWATCH_COLORS[(fallbackIdx || 0) % SWATCH_COLORS.length];
    }}

    function getOrderedAllVoterKeys() {{
      var seen = {{}};
      var out = [];
      PRESET_VOTER_IDS.forEach(function (vid) {{
        if (app.voters[vid]) {{ seen[vid] = true; out.push(vid); }}
      }});
      Object.keys(app.voters).forEach(function (vid) {{
        if (!seen[vid] && app.voters[vid]) {{ seen[vid] = true; out.push(vid); }}
      }});
      return out;
    }}

    function getRosterVoterIds() {{
      return getOrderedAllVoterKeys().filter(function (vid) {{
        var v = app.voters[vid];
        if (!v) return false;
        if (hasRealVotes(v)) return true;
        if (PRESET_VOTER_IDS.indexOf(vid) === -1) return Boolean(v.nickname || v.updatedAt > 0);
        return Boolean(v.updatedAt > 0 && v.nickname && v.nickname !== DEFAULT_NAMES[vid]);
      }});
    }}

    function getSubmittedVoterIds() {{
      return getOrderedAllVoterKeys().filter(function (vid) {{
        return hasRealVotes(app.voters[vid]);
      }});
    }}

    function loadLocal() {{
      try {{
        var raw = localStorage.getItem(LOCAL_STATE_KEY);
        if (raw) {{
          var p = JSON.parse(raw);
          if (p && typeof p === 'object') {{
            if (p.calc) Object.assign(app.calc, p.calc);
            if (p.voters) app.voters = p.voters;
            if (p.checklist) app.checklist = p.checklist;
            // 舊版會把預設的 v1 存進來；只還原本機真的選過的身分，避免新訪客蓋掉「成員 1」
            if (p.activeVoter && VOTER_ID_RE.test(p.activeVoter) &&
                (p.activeVoterChosen || PRESET_VOTER_IDS.indexOf(p.activeVoter) === -1)) {{
              app.activeVoter = p.activeVoter;
            }}
          }}
        }}
      }} catch (e) {{}}
      try {{
        var qs = new URLSearchParams(location.search || '');
        var asV = qs.get('as') || qs.get('voter');
        if (asV && VOTER_ID_RE.test(asV)) app.activeVoter = asV;
        var snap = qs.get('snap');
        if (snap) {{
          var dec = JSON.parse(decodeURIComponent(escape(atob(snap))));
          if (dec && dec.voters) {{
            Object.keys(dec.voters).forEach(function (vid) {{
              var inc = dec.voters[vid], cur = app.voters[vid];
              if (!cur || (inc.updatedAt || 0) >= (cur.updatedAt || 0)) app.voters[vid] = inc;
            }});
          }}
        }}
      }} catch (e) {{}}
    }}

    function saveLocal() {{
      try {{
        localStorage.setItem(LOCAL_STATE_KEY, JSON.stringify({{
          activeVoter: app.activeVoter, activeVoterChosen: hasActiveVoter(),
          calc: app.calc, voters: app.voters, checklist: app.checklist
        }}));
      }} catch (e) {{}}
    }}

    var syncMgr = window.PenghuSync.createSyncManager({{
      storageKey: 'penghu_2027_sync_cfg_v2',
      defaultEndpoint: DEFAULT_ENDPOINT,
      defaultPollMs: 10000,
      onStatusChange: function (st) {{
        var pill = document.getElementById('sync-status-pill');
        if (!pill) return;
        pill.className = 'sync-badge' + (st.mode === 'error' ? ' error' : (st.mode === 'offline' ? ' offline' : ''));
        if (st.mode === 'synced') {{
          var t = st.lastSyncTime ? new Date(st.lastSyncTime).toLocaleTimeString('zh-TW', {{ hour12: false }}) : '';
          pill.innerHTML = '已同步 ' + escapeUi(st.room) + (t ? '<span class="sync-time">（' + escapeUi(t) + '）</span>' : '');
        }} else if (st.mode === 'syncing') pill.textContent = '同步中（' + st.room + '）...';
        else if (st.mode === 'error') pill.textContent = '同步異常：' + (st.lastError || '重試中');
        else pill.textContent = '單機離線模式';
      }},
      onMergeRemote: function (norm) {{
        var changed = false;
        Object.keys(norm.voters || {{}}).forEach(function (vid) {{
          var inc = norm.voters[vid], cur = app.voters[vid];
          if (!cur || (inc.updatedAt || 0) > (cur.updatedAt || 0)) {{
            app.voters[vid] = inc;
            changed = true;
          }}
        }});
        Object.keys(norm.checklist || {{}}).forEach(function (cid) {{
          var incC = norm.checklist[cid], curC = app.checklist[cid];
          if (!curC || (incC.updatedAt || 0) > (curC.updatedAt || 0)) {{
            app.checklist[cid] = incC;
            changed = true;
          }}
        }});
        if (changed) {{
          saveLocal();
          renderCalculator();
          renderVoteForm();
          renderConsensus();
          renderChecklist();
        }}
      }}
    }});

    function fmtNtd(v) {{ return 'NT$ ' + Math.round(v).toLocaleString('en-US'); }}

    function initSelects() {{
      var fSel = document.getElementById('calc-flight-select');
      DATA.flights.forEach(function (f) {{
        var o = document.createElement('option');
        o.value = f.id; o.textContent = f.shortLabel + '（來回 ' + fmtNtd(f.roundTripFare) + '）';
        fSel.appendChild(o);
      }});
      var cSel = document.getElementById('calc-car-select');
      DATA.carConfigs.forEach(function (c) {{
        var o = document.createElement('option');
        o.value = c.id;
        o.textContent = c.isScooter
          ? (c.name + '（' + fmtNtd(c.dailyRatePerScooter || c.dailyRate) + '/日/台）')
          : (c.shortLabel + '（' + fmtNtd(c.dailyRate) + '/日）');
        cSel.appendChild(o);
      }});
      var sSel = document.getElementById('calc-stay-select');
      DATA.stays.forEach(function (s) {{
        var o = document.createElement('option');
        o.value = s.id; o.textContent = s.name + '（' + s.tier + '）';
        sSel.appendChild(o);
      }});
      var wSel = document.getElementById('tide-window-select');
      DATA.windows.forEach(function (w) {{
        var o = document.createElement('option');
        o.value = w.id; o.textContent = w.label;
        wSel.appendChild(o);
      }});
    }}

    function renderCalculator() {{
      var sz = app.calc.size;
      var dur = app.calc.duration;
      var flight = DATA.flights.find(function (x) {{ return x.id === app.calc.flightId; }}) || DATA.flights[0];
      var car = DATA.carConfigs.find(function (x) {{ return x.id === app.calc.carId; }}) || DATA.carConfigs[0];
      var stay = DATA.stays.find(function (x) {{ return x.id === app.calc.stayId; }}) || DATA.stays[0];

      document.querySelectorAll('[data-calc-size]').forEach(function (b) {{
        b.classList.toggle('active', Number(b.getAttribute('data-calc-size')) === sz);
      }});
      document.querySelectorAll('[data-calc-dur]').forEach(function (b) {{
        b.classList.toggle('active', b.getAttribute('data-calc-dur') === dur);
      }});
      document.getElementById('calc-flight-select').value = flight.id;
      document.getElementById('calc-car-select').value = car.id;
      document.getElementById('calc-stay-select').value = stay.id;

      var nights = dur === '3d2n' ? 2 : 3;
      var calDays = dur === '3d2n' ? 3 : 4;
      var carDays = flight.carDaysByDuration[dur];
      var flightPer = flight.roundTripFare;
      var isScooter = Boolean(car.isScooter);
      var scooterCount = isScooter ? Math.ceil(sz / 2) : 0;
      var mainlandCars = isScooter ? (sz <= 4 ? 1 : 2) : car.mainlandCars;
      var mainlandTotal = mainlandCars * (calDays * flight.mainlandParkingPerCarPerDay + flight.mainlandFuelPerCar);
      var mainlandPer = mainlandTotal / sz;
      var phCarTotal = isScooter
        ? scooterCount * (carDays * (car.dailyRatePerScooter || car.dailyRate) + ((car.fuelPerScooterByCarDays && car.fuelPerScooterByCarDays[String(carDays)]) || 100))
        : (carDays * car.dailyRate + (car.fuelByCarDays[String(carDays)] || 500));
      var phCarPer = phCarTotal / sz;
      var stayTotal = stay.nightlyTotalBySize[String(sz)] * nights;
      var stayPer = stayTotal / sz;
      var diningPer = DATA.meta.diningTotalByDuration[dur];
      var totalPer = Math.round(flightPer + mainlandPer + phCarPer + stayPer + diningPer);
      var groupTotal = totalPer * sz;

      var warnBox = document.getElementById('calc-car-warning');
      if (isScooter) {{
        var recCarId = sz <= 4 ? 'c1_suv4' : 'c2_mpv9';
        var recCar = DATA.carConfigs.find(function (x) {{ return x.id === recCarId; }}) || DATA.carConfigs[0];
        var recCarTotal = carDays * recCar.dailyRate + (recCar.fuelByCarDays[String(carDays)] || 500);
        var savePer = Math.round((recCarTotal - phCarTotal) / sz);
        warnBox.hidden = false;
        warnBox.innerHTML =
          '<strong>⚠️ 冬季租機車必讀（為何不建議跑全島？）：</strong>' +
          '<ul style="margin:6px 0 0;padding-left:20px">' +
          '<li><strong>強側風危險：</strong>1–2 月東北季風常態 4–6 級、陣風 7–9 級，騎過<strong>跨海大橋、白沙海堤、西嶼、風櫃洞</strong>側風極強，雙載車身易飄移。</li>' +
          '<li><strong>風寒體感僅 10–12°C：</strong>馬公→西嶼單程 45–50 分鐘手腳易凍僵，遇冷雨也無法在車內開暖氣避寒。</li>' +
          '<li><strong>行李無處載：</strong>' + sz + ' 人冬季厚衣行李箱無法用機車載（須另安排民宿機場接駁＋退房寄放' + (sz === 5 ? '；且 5 人須有 1 人獨騎第 3 台' : '') + '）。</li>' +
          '<li><strong>整趟其實沒省多少：</strong>目前 ' + sz + ' 人租 ' + scooterCount + ' 台機車每人約 <strong>' + fmtNtd(Math.round(phCarPer)) + '</strong>，只比「' + escapeUi(recCar.shortLabel) + '」<strong>每人省約 ' + fmtNtd(savePer) + '</strong>，僅建議「只待馬公市區＋湖西近郊」時考慮。</li>' +
          '</ul>';
      }} else if (car.fitSizes.indexOf(sz) === -1) {{
        warnBox.hidden = false;
        warnBox.textContent = sz >= 5
          ? '⚠️ 5–6 人同行無法擠進 1 台 5 人座車（且 7 人座 Sienta 滿載無行李箱空間），請切換為「1 台 9 人座商旅」或「2 台 5 人座雙車」。'
          : '💡 目前為 4 人團，建議選「1 台 5 人座 SUV」每人車資最省（9 人座或雙車費用較高）。';
      }} else {{
        warnBox.hidden = true;
      }}

      document.getElementById('calc-summary-tag').textContent =
        sz + ' 人團 × ' + (dur === '3d2n' ? '3天2夜（' + nights + '晚）' : '4天3夜（' + nights + '晚）') + ' × ' + flight.shortLabel;
      document.getElementById('calc-per-person').innerHTML =
        fmtNtd(totalPer) + ' <span style="font-size:1rem;font-weight:600">/ 人</span>';
      document.getElementById('calc-group-total').textContent = fmtNtd(groupTotal);

      var rows = [
        ['機票來回（' + flight.shortLabel + '）', flight.outbound + ' / ' + flight.inbound, fmtNtd(flightPer)],
        ['台灣本島車資＋機場停車', mainlandCars + ' 車共 ' + calDays + ' 日停車＋虎尾嘉義油資 ' + fmtNtd(mainlandTotal), fmtNtd(Math.round(mainlandPer))],
        [isScooter ? '澎湖租機車＋油資（⚠️ 冬季慎選）' : '澎湖租汽車＋油資',
          isScooter
            ? (scooterCount + ' 台 125cc（計 ' + carDays + ' 日，另須處理行李接駁）合計 ' + fmtNtd(phCarTotal))
            : (car.shortLabel + '（計 ' + carDays + ' 日）合計 ' + fmtNtd(phCarTotal)),
          fmtNtd(Math.round(phCarPer))],
        ['住宿（' + stay.name + '）', stay.roomConfigBySize[String(sz)] + ' × ' + nights + ' 晚 = ' + fmtNtd(stayTotal), fmtNtd(Math.round(stayPer))],
        ['澎湖餐飲咖啡＆小吃抓估', dur === '3d2n' ? '3天2夜美食＋咖啡抓估' : '4天3夜美食＋咖啡抓估', fmtNtd(diningPer)]
      ];
      document.getElementById('calc-breakdown-body').innerHTML = rows.map(function (r) {{
        return '<tr><td><strong>' + r[0] + '</strong></td><td style="color:var(--ink-muted)">' + r[1] + '</td><td>' + r[2] + '</td></tr>';
      }}).join('');

      document.querySelectorAll('.stay-card').forEach(function (el) {{
        var sid = el.getAttribute('data-stay-id');
        var tr = el.getAttribute('data-track');
        var isTop3 = el.getAttribute('data-top3') === 'true';
        el.classList.toggle('selected', sid === stay.id);
        var show = (app.trackFilter === 'all') || (app.trackFilter === 'top3' ? isTop3 : app.trackFilter === tr);
        el.style.display = show ? '' : 'none';
      }});
      document.querySelectorAll('[data-track-filter]').forEach(function (b) {{
        b.classList.toggle('active', b.getAttribute('data-track-filter') === app.trackFilter);
      }});

      var durLabel = dur === '3d2n' ? '3天2夜' : '4天3夜';
      var heroBudgetChip = document.getElementById('hero-budget-chip');
      if (heroBudgetChip) {{
        heroBudgetChip.textContent = '預估 ' + fmtNtd(totalPer) + '／人（' + durLabel + '・' + sz + '人）';
      }}
      var voteTagsEl = document.getElementById('vote-budget-tags');
      if (voteTagsEl) {{
        voteTagsEl.textContent = '目前試算：' + sz + ' 人 × ' + durLabel + ' × ' + flight.shortLabel + ' × ' + stay.name;
      }}
      var voteFigEl = document.getElementById('vote-budget-figure');
      if (voteFigEl) {{
        voteFigEl.textContent = '預估 ' + fmtNtd(totalPer) + '／人（整團 ' + fmtNtd(groupTotal) + '）';
      }}
    }}

    function escapeUi(s) {{
      return String(s === null || typeof s === 'undefined' ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }}

    function renderTidesAndClosures(focusNodeId) {{
      var w = DATA.windows.find(function (x) {{ return x.id === app.calc.windowId; }}) || DATA.windows[0];
      var dur = app.calc.duration;
      var dates = dur === '3d2n' ? w.dates3d2n : w.dates4d3n;
      document.getElementById('tide-window-select').value = w.id;
      document.querySelectorAll('[data-tide-dur]').forEach(function (b) {{
        b.classList.toggle('active', b.getAttribute('data-tide-dur') === dur);
      }});

      document.getElementById('tide-window-summary').innerHTML =
        '<strong>' + w.label + '（' + (dur === '3d2n' ? w.spanText3d2n : w.spanText4d3n) + '）</strong><br>' +
        '訂位狀態：' + w.bookingStatus + '｜奎壁山最佳時段：<strong>' + w.bestKuibishanDay + '</strong><br>' +
        '<span style="color:var(--ink-muted)">檔期與公休提醒：' + w.kentingConflict + '</span>';

      var tBody = document.getElementById('tide-table-body');
      tBody.innerHTML = dates.map(function (dIso, idx) {{
        var t = DATA.tides[dIso];
        var isPrime = (idx === 1 || (dur === '4d3n' && idx === 2));
        return '<tr class="' + (isPrime ? 'tide-row-prime' : '') + '">' +
          '<td>' + dIso + '（' + t.weekdayZh + '）<br><small style="color:var(--ink-muted)">農曆 ' + t.lunar + '</small></td>' +
          '<td>' + t.high + '</td><td>' + t.low + '</td>' +
          '<td><strong>' + t.openWindow + '</strong></td><td>' + t.cyiNote + '</td></tr>';
      }}).join('');

      routeMapCtrl.render({{
        windowId: w.id,
        duration: dur,
        weatherMode: app.weatherMode,
        selectedDay: app.mapDay,
        focusNodeId: focusNodeId || null
      }});

      var itTitle = document.getElementById('itinerary-title');
      var itBody = document.getElementById('itinerary-body');
      var modeTitle = app.weatherMode === 'windy' ? '💨 強風／雨天備案動線' : '☀️ 晴天戶外動線';
      itTitle.textContent = (dur === '3d2n' ? '3 天 2 夜' : '4 天 3 夜') + ' 慢旅時間軸（' + modeTitle + '）';

      var itinWin = ROUTE_DATA.itineraries[w.id] || ROUTE_DATA.itineraries.winA;
      var itinDays = (itinWin[dur] && itinWin[dur][app.weatherMode]) ? itinWin[dur][app.weatherMode] : [];
      var zoneColors = ROUTE_DATA.zoneColors || {{}};

      itBody.innerHTML = itinDays.map(function (day) {{
        var tideInfo = DATA.tides[day.date];
        var dayWd = tideInfo ? tideInfo.weekday : -1;
        var stopsHtml = day.stops.map(function (st) {{
          var node = ROUTE_DATA.nodes[st.nodeId] || {{ name: st.nodeId, zone: 'A', closedDays: [], gmapsUrl: '#' }};
          var zInfo = zoneColors[node.zone] || {{ color: '#475569', label: '據點' }};
          var numChar = (st.order >= 1 && st.order <= CIRCLED_NUMS.length) ? CIRCLED_NUMS[st.order - 1] : String(st.order);
          var isClosedToday = dayWd !== -1 && Array.isArray(node.closedDays) && node.closedDays.indexOf(dayWd) !== -1;
          var closureBadge = '';
          if (isClosedToday) {{
            closureBadge = '<span class="badge badge-warn">⚠️ 週' + day.weekdayZh + '公休警戒</span>';
          }} else if (node.id === 'qingxin_seafood') {{
            closureBadge = '<span class="badge" style="background:#FEF3C7;color:#92400E">僅供午餐・只收現金</span>';
          }} else if (Array.isArray(node.closedDays) && node.closedDays.length) {{
            closureBadge = '<span class="badge badge-ok">🟢 週' + day.weekdayZh + '營業</span>';
          }}
          return '<div class="stop-item">' +
            '<div class="stop-main">' +
              '<span class="stop-num-badge" style="background:' + zInfo.color + '">' + escapeUi(numChar) + '</span>' +
              '<div>' +
                '<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center">' +
                  '<strong>' + escapeUi(node.name) + '</strong>' +
                  '<span class="badge" style="background:' + (zInfo.bg || '#F1F5F9') + ';color:' + zInfo.color + '">' + escapeUi(st.timeSlot) + '・' + escapeUi(st.duration) + '</span>' +
                  closureBadge +
                '</div>' +
                '<div style="font-size:13.5px;margin-top:3px">' + escapeUi(st.note) + '</div>' +
                (st.indoorAltNote ? '<div style="font-size:12.5px;color:var(--ink-muted);margin-top:2px">🛡️ ' + escapeUi(st.indoorAltNote) + '</div>' : '') +
              '</div>' +
            '</div>' +
            '<div class="stop-actions">' +
              '<button type="button" class="mini-btn" data-focus-node="' + escapeUi(st.nodeId) + '" data-focus-day="' + day.dayNum + '">📌 圖上定位</button>' +
              '<a class="mini-btn" href="' + escapeUi(node.gmapsUrl) + '" target="_blank" rel="noopener noreferrer">📍 單點地圖</a>' +
            '</div>' +
          '</div>';
        }}).join('');

        return '<div class="timeline-day">' +
          '<div class="timeline-day-head">' +
            '<h3 style="margin:0">' + escapeUi(day.title) + ' <small style="color:var(--ink-muted);font-weight:600">(' + escapeUi(day.date) + ' 週' + escapeUi(day.weekdayZh) + '｜🚗 約 ' + day.driveMinutesEst + ' 分)</small></h3>' +
            '<a class="action-btn primary" href="' + escapeUi(day.multiStopGmapsUrl) + '" target="_blank" rel="noopener noreferrer">🗺️ 一鍵開啟當日 Google Maps 多點導航</a>' +
          '</div>' +
          '<p style="margin:0 0 8px;font-size:14px;color:var(--ink-muted)">' + escapeUi(day.summary) + '</p>' +
          '<div class="stop-list">' + stopsHtml + '</div>' +
        '</div>';
      }}).join('');

      var activeWeekdays = dates.map(function (dIso) {{ return DATA.tides[dIso].weekday; }});
      document.getElementById('spots-closure-list').innerHTML = DATA.diningAndSpots.map(function (sp) {{
        var hitClosed = [];
        dates.forEach(function (dIso) {{
          var wd = DATA.tides[dIso].weekday;
          if (sp.closedWeekdays.indexOf(wd) !== -1) hitClosed.push(dIso.slice(5) + '(週' + WEEKDAY_ZH[wd] + ')');
        }});
        var badge = hitClosed.length
          ? '<span class="badge badge-warn">⚠️ ' + hitClosed.join('、') + ' 公休（請排其他天）</span>'
          : '<span class="badge badge-ok">🟢 所選梯次皆有開（' + (sp.closedWeekdays.length ? '週' + sp.closedWeekdays.map(function (x) {{ return WEEKDAY_ZH[x]; }}).join('、') + '休' : '無固定公休') + '）</span>';
        return '<div class="spot-row">' +
          '<div style="flex:1;min-width:230px"><strong>' + sp.name + '</strong> <small style="color:var(--ink-muted)">[' + sp.category + '・' + sp.area + ']</small><br>' +
          '<small style="color:var(--ink-muted)">' + sp.hours + '｜約 NT$' + sp.pricePerPerson + '/人｜' + sp.note + '</small></div>' +
          '<div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px">' + badge +
          '<div style="display:flex;gap:8px;font-size:13px"><a href="' + sp.mapsUrl + '" target="_blank" rel="noopener">地圖</a>' +
          (sp.phone.indexOf('0') === 0 ? '<a href="tel:' + sp.phone + '">' + sp.phone + '</a>' : '<span>' + sp.phone + '</span>') + '</div></div></div>';
      }}).join('');
    }}

    function ensureVoter(vid) {{
      if (!app.voters[vid]) {{
        app.voters[vid] = {{
          votes: {{ _color: String(app.selectedColorIdx || 0) }},
          multiPicks: {{}},
          nickname: DEFAULT_NAMES[vid] || vid,
          updatedAt: 0
        }};
      }} else if (!app.voters[vid].votes) {{
        app.voters[vid].votes = {{}};
      }}
      return app.voters[vid];
    }}

    function renderColorSwatches() {{
      var box = document.getElementById('color-swatches');
      if (!box) return;
      box.innerHTML = SWATCH_COLORS.map(function (hex, idx) {{
        var active = idx === app.selectedColorIdx;
        return '<button type="button" class="swatch-btn' + (active ? ' is-active' : '') + '" data-swatch-idx="' + idx + '" style="background:' + hex + '" aria-label="選擇代表色 ' + (idx + 1) + '" aria-pressed="' + (active ? 'true' : 'false') + '"></button>';
      }}).join('');
    }}

    function renderVoterBar() {{
      renderColorSwatches();
      var container = document.getElementById('voter-tabs-container');
      var roster = getRosterVoterIds();
      if (container) {{
        container.innerHTML = roster.map(function (vid, idx) {{
          var v = app.voters[vid];
          var label = getVoterDisplayName(vid);
          var color = getVoterColor(vid, idx);
          var coreCnt = getCoreProgressCount(v);
          var isActive = (vid === app.activeVoter);
          var styleAttr = isActive ? ' style="background:' + color + ';border-color:' + color + '"' : '';
          return '<button type="button" class="voter-btn' + (isActive ? ' is-active' : '') + '" data-voter="' + escapeUi(vid) + '"' + styleAttr + '>' +
            '<span class="voter-dot" style="background:' + color + '"></span>' +
            '<span>' + escapeUi(label) + '</span>' +
            '<span class="voter-count">' + coreCnt + '/4</span>' +
          '</button>';
        }}).join('');
      }}
      var hintEl = document.getElementById('active-voter-hint');
      if (hintEl) {{
        if (!roster.length) {{
          hintEl.textContent = '尚未有朋友加入：先輸入名字、選代表色並點「加入／開始填寫」';
        }} else if (!hasActiveVoter()) {{
          hintEl.textContent = '請先輸入你的名字並按「加入／開始填寫」；如果你已經填過，點上方自己的名字即可修改';
        }} else if (roster.indexOf(app.activeVoter) !== -1) {{
          hintEl.textContent = '目前正在幫「' + getVoterDisplayName(app.activeVoter) + '」填寫（每次勾選自動雲端同步）';
        }} else {{
          hintEl.textContent = '點上方朋友姓名可切換編輯，或輸入新朋友名字直接加入';
        }}
      }}
    }}

    function joinOrUpdateFriend() {{
      var nickInput = document.getElementById('new-friend-nick');
      var nick = (nickInput ? nickInput.value.trim() : '').slice(0, 20);
      if (!nick) {{
        if (nickInput) nickInput.focus();
        showToast('請先輸入你的名字或暱稱！');
        return;
      }}
      var matchedVid = null;
      var lowerNick = nick.toLowerCase();
      getOrderedAllVoterKeys().some(function (vid) {{
        var v = app.voters[vid];
        if (v && v.nickname && v.nickname.trim().toLowerCase() === lowerNick) {{
          matchedVid = vid;
          return true;
        }}
        return false;
      }});
      var toastMsg = '';
      if (matchedVid) {{
        app.activeVoter = matchedVid;
        var mv = ensureVoter(matchedVid);
        mv.votes._color = String(app.selectedColorIdx);
        mv.updatedAt = Date.now();
        toastMsg = '已切換為「' + mv.nickname + '」，可直接修改意願';
      }} else {{
        var vid = 'f_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 5);
        while (app.voters[vid]) {{
          vid = 'f_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 6);
        }}
        app.voters[vid] = {{
          votes: {{ _color: String(app.selectedColorIdx) }},
          multiPicks: {{}},
          nickname: nick,
          updatedAt: Date.now()
        }};
        app.activeVoter = vid;
        toastMsg = '已加入「' + nick + '」！請在下方勾選 4 題意願';
      }}
      if (nickInput) nickInput.value = '';
      saveLocal();
      renderVoteForm();
      renderConsensus();
      syncMgr.schedulePush(app.activeVoter, app.voters[app.activeVoter]);
      showToast(toastMsg);
    }}

    function updateVoteProgress(v) {{
      var coreCount = getCoreProgressCount(v);
      var optCount = 0;
      if (v.multiPicks && Array.isArray(v.multiPicks.food) && v.multiPicks.food.length > 0) optCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.diet) && v.multiPicks.diet.length > 0) optCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.backup) && v.multiPicks.backup.length > 0) optCount += 1;
      var pct = Math.round((coreCount / 4) * 100);
      var txtEl = document.getElementById('vote-progress-text');
      var readoutEl = document.getElementById('progress-readout');
      var fillEl = document.getElementById('vote-progress-fill');
      var jumpEl = document.getElementById('vote-done-jump-btn');
      var optBadge = document.getElementById('vote-opt-badge');
      if (txtEl) {{
        txtEl.textContent = coreCount === 4
          ? '✅ 核心 4 題已完成（4 / 4）！可繼續選填下方偏好或直接看共識'
          : '核心 4 題進度：' + coreCount + ' / 4 題（約 1 分鐘完成）';
      }}
      if (readoutEl) {{
        readoutEl.textContent = '目前進度：' + coreCount + ' / 4 核心題';
      }}
      if (fillEl) fillEl.style.width = pct + '%';
      if (jumpEl) jumpEl.hidden = (coreCount < 4);
      if (optBadge) {{
        optBadge.textContent = optCount > 0 ? '已填 ' + optCount + ' 題' : '選填';
        optBadge.classList.toggle('has-picks', optCount > 0);
      }}
      var vScooterWarn = document.getElementById('vote-scooter-warning');
      if (vScooterWarn) {{
        vScooterWarn.hidden = !(v.votes && v.votes.q_party === 'scooter_budget');
      }}
    }}

    function hasActiveVoter() {{
      return Boolean(app.activeVoter && VOTER_ID_RE.test(app.activeVoter));
    }}

    function promptJoinFirst() {{
      var nickInput = document.getElementById('new-friend-nick');
      if (nickInput) {{
        nickInput.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        nickInput.focus();
      }}
      showToast('請先輸入你的名字並按「加入／開始填寫」，再開始投票！');
    }}

    function renderVoteForm() {{
      renderVoterBar();
      var locked = !hasActiveVoter();
      var formEl = document.getElementById('vote-form');
      if (formEl) formEl.classList.toggle('is-locked', locked);
      var lockEl = document.getElementById('vote-lock-notice');
      if (lockEl) lockEl.hidden = !locked;
      var v = (!locked && app.voters[app.activeVoter]) || {{ votes: {{}}, multiPicks: {{}} }};
      document.querySelectorAll('#vote-form input[data-qid]').forEach(function (inp) {{
        var qid = inp.getAttribute('data-qid');
        var mode = inp.getAttribute('data-mode');
        var mkey = inp.getAttribute('data-mkey');
        inp.disabled = locked;
        if (mode === 'single') inp.checked = Boolean(v.votes && v.votes[qid] === inp.value);
        else {{
          var arr = (v.multiPicks && v.multiPicks[mkey]) ? v.multiPicks[mkey] : [];
          inp.checked = arr.indexOf(inp.value) !== -1;
        }}
      }});
      updateVoteProgress(v);
    }}

    function renderLineSummary(activeList, topLeaders) {{
      var outEl = document.getElementById('summary-output');
      if (!outEl) return;
      var base = location.href.split('?')[0].split('#')[0];
      var p = syncMgr.buildSyncParams();
      var shareUrl = base + (p ? '?' + p : '');
      var w = DATA.windows.find(function (x) {{ return x.id === app.calc.windowId; }}) || DATA.windows[0];
      var durTxt = app.calc.duration === '3d2n' ? '3天2夜' : '4天3夜';
      var heroBudgetEl = document.getElementById('hero-budget-chip');
      var budgetStr = heroBudgetEl ? heroBudgetEl.textContent : '';
      var lines = ['🏝️ 【2027 寒假澎湖慢旅】揪團表態進度'];
      if (!activeList || !activeList.length) {{
        lines.push('目前還沒有人填表態（時間與人數都還很彈性，歡迎 5 秒先卡意願！）');
      }} else {{
        var names = activeList.map(function (vid) {{ return getVoterDisplayName(vid); }});
        lines.push('👥 已表態（' + activeList.length + ' 人）：' + names.join('、'));
        if (topLeaders) {{
          if (topLeaders.q_window) lines.push('📅 最夯梯次：' + topLeaders.q_window);
          if (topLeaders.q_duration) lines.push('⏱️ 天數傾向：' + topLeaders.q_duration);
          if (topLeaders.q_stay) lines.push('🏡 住宿偏好：' + topLeaders.q_stay);
        }}
      }}
      lines.push('💰 試算參考（' + app.calc.size + '人・' + durTxt + '・' + w.label + '）：' + budgetStr);
      lines.push('👉 點開 5 秒加入表態＆看地圖：' + shareUrl);
      outEl.value = lines.join('\\n');
    }}

    function renderConsensus() {{
      var activeList = getSubmittedVoterIds();
      var heroCountChip = document.getElementById('hero-count-chip');
      if (heroCountChip) heroCountChip.textContent = '目前 ' + activeList.length + ' 人已表態';
      var tabBadge = document.getElementById('tab-count-badge');
      if (tabBadge) tabBadge.textContent = activeList.length + '人';

      var sumEl = document.getElementById('consensus-voters-summary');
      if (!activeList.length) {{
        sumEl.innerHTML = '<div class="alert-box" style="grid-column:1/-1">尚無成員提交投票，請先到「3. 我要參加」輸入名字並勾選你的選項。</div>';
        document.getElementById('consensus-leaderboard').innerHTML = '';
        document.getElementById('consensus-diet-alert').hidden = true;
        renderLineSummary([], null);
        return;
      }}

      function optLabel(qid, oid) {{
        var q = DATA.voteQuestions.find(function (x) {{ return x.id === qid; }});
        var o = q && q.options.find(function (x) {{ return x.id === oid; }});
        return o ? o.label.split('（')[0].split('｜')[0] : oid;
      }}

      sumEl.innerHTML = activeList.map(function (vid, idx) {{
        var v = app.voters[vid];
        var name = getVoterDisplayName(vid);
        var color = getVoterColor(vid, idx);
        var wins = (v.multiPicks && v.multiPicks.window && v.multiPicks.window.length)
          ? v.multiPicks.window.map(function (wid) {{ return optLabel('q_window', wid); }}).join('、')
          : '未選梯次';
        var pTxt = (v.votes && v.votes.q_party) ? optLabel('q_party', v.votes.q_party) : '未選';
        var dTxt = (v.votes && v.votes.q_duration) ? optLabel('q_duration', v.votes.q_duration) : '未選';
        return '<div class="voter-summary-card"><div class="voter-summary-head"><span class="voter-dot" style="background:' + color + '"></span><strong>' + escapeUi(name) + '</strong></div><div>人數偏好：' + escapeUi(pTxt) +
          '</div><div>天數：' + escapeUi(dTxt) + '</div><div>可配合梯次：' + escapeUi(wins) + '</div></div>';
      }}).join('');

      var dietAlerts = [];
      activeList.forEach(function (vid) {{
        var v = app.voters[vid], name = getVoterDisplayName(vid);
        var d = (v.multiPicks && v.multiPicks.diet) || [];
        if (d.indexOf('no_raw') !== -1) dietAlerts.push(name + '：不吃生食');
        if (d.indexOf('no_beef') !== -1) dietAlerts.push(name + '：不吃牛');
        if (d.indexOf('no_shell') !== -1) dietAlerts.push(name + '：甲殼類過敏');
        if (d.indexOf('veg_flex') !== -1) dietAlerts.push(name + '：偏素食');
      }});
      var dietBox = document.getElementById('consensus-diet-alert');
      if (dietAlerts.length) {{
        dietBox.hidden = false;
        dietBox.innerHTML = '<strong>🍽️ 全團飲食忌口交集提醒：</strong>' + dietAlerts.join(' ｜ ');
      }} else dietBox.hidden = true;

      var topLeaders = {{}};
      var lbHtml = [];
      DATA.voteQuestions.forEach(function (q) {{
        if (q.id === 'q_dietary') return;
        var counts = {{}};
        var votersByOpt = {{}};
        q.options.forEach(function (o) {{ counts[o.id] = 0; votersByOpt[o.id] = []; }});
        activeList.forEach(function (vid, idx) {{
          var v = app.voters[vid];
          var voterMeta = {{ name: getVoterDisplayName(vid), color: getVoterColor(vid, idx) }};
          if (q.mode === 'single') {{
            var picked = v.votes && v.votes[q.id];
            if (picked && counts.hasOwnProperty(picked)) {{
              counts[picked] += 1;
              votersByOpt[picked].push(voterMeta);
            }}
          }} else {{
            var arr = (v.multiPicks && v.multiPicks[q.multiKey]) || [];
            arr.forEach(function (oid) {{
              if (counts.hasOwnProperty(oid)) {{
                counts[oid] += 1;
                votersByOpt[oid].push(voterMeta);
              }}
            }});
          }}
        }});
        var ranked = q.options.slice().sort(function (a, b) {{ return counts[b.id] - counts[a.id]; }}).slice(0, 3);
        if (ranked.length && counts[ranked[0].id] > 0) {{
          topLeaders[q.id] = optLabel(q.id, ranked[0].id) + '（' + counts[ranked[0].id] + '票）';
        }}
        lbHtml.push('<div class="consensus-q-block"><strong>' + escapeUi(q.title) + '</strong>' +
          ranked.map(function (o, rIdx) {{
            var c = counts[o.id], pct = Math.round((c / activeList.length) * 100);
            var isLeader = (rIdx === 0 && c > 0);
            var chips = votersByOpt[o.id].length
              ? '<div class="voter-chip-list">' + votersByOpt[o.id].map(function (vp) {{
                  return '<span class="voter-chip"><span class="voter-dot" style="background:' + vp.color + '"></span>' + escapeUi(vp.name) + '</span>';
                }}).join('') + '</div>'
              : '';
            return '<div class="consensus-row' + (isLeader ? ' is-leader' : '') + '"><div class="consensus-row-head"><span>' + escapeUi(o.label) + '</span><strong>' + c + '/' + activeList.length + ' 票</strong></div>' +
              '<div class="consensus-bar"><div class="consensus-fill" style="width:' + pct + '%"></div></div>' + chips + '</div>';
          }}).join('') + '</div>');
      }});
      document.getElementById('consensus-leaderboard').innerHTML = lbHtml.join('');
      renderLineSummary(activeList, topLeaders);
    }}

    function renderChecklist() {{
      document.querySelectorAll('#packing-checklist-box input[data-chk-id]').forEach(function (inp) {{
        var cid = inp.getAttribute('data-chk-id');
        inp.checked = Boolean(app.checklist[cid] && app.checklist[cid].checked);
      }});
    }}

    function renderShareQr() {{
      var base = location.href.split('?')[0].split('#')[0];
      var qrBox = document.getElementById('qr-container');
      var svg = window.PenghuTools.renderQrSvg(base);
      if (svg) qrBox.innerHTML = svg;
    }}

    function updateTabIndicator() {{
      var ind = document.getElementById('tab-indicator');
      var bar = document.querySelector('.tab-bar');
      var activeBtn = document.querySelector('.tab-btn[aria-selected="true"]');
      if (!ind || !bar || !activeBtn) return;
      var left = activeBtn.offsetLeft;
      var width = activeBtn.offsetWidth;
      if (width <= 0) {{
        ind.style.transform = 'translate3d(0,0,0) scaleX(0)';
        return;
      }}
      ind.style.transform = 'translate3d(' + left + 'px, 0, 0) scaleX(' + width + ')';
    }}

    var toastTimer = null;
    function showToast(msg) {{
      var el = document.getElementById('toast');
      if (!el || !msg) return;
      el.textContent = msg;
      el.classList.add('show');
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () {{ el.classList.remove('show'); }}, 2200);
    }}

    function switchTab(tabId, scrollTargetId, openDetailsId) {{
      app.activeTab = tabId;
      document.querySelectorAll('.tab-btn').forEach(function (b) {{
        b.setAttribute('aria-selected', String(b.getAttribute('data-tab') === tabId));
      }});
      updateTabIndicator();
      document.querySelectorAll('.mobile-nav-btn').forEach(function (b) {{
        var active = b.getAttribute('data-mobile-tab') === tabId;
        b.classList.toggle('active', active);
        if (active) b.setAttribute('aria-current', 'page');
        else b.removeAttribute('aria-current');
      }});
      document.querySelectorAll('.panel').forEach(function (p) {{
        p.hidden = (p.id !== 'panel-' + tabId);
      }});
      if (tabId === 'tides') {{
        setTimeout(function () {{ routeMapCtrl.invalidateSize(); }}, 50);
      }}
      if (openDetailsId) {{
        var det = document.getElementById(openDetailsId);
        if (det) det.open = true;
      }}
      if (scrollTargetId) {{
        setTimeout(function () {{
          var target = document.getElementById(scrollTargetId);
          if (target && typeof target.scrollIntoView === 'function') {{
            target.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
          }}
        }}, 60);
      }} else if (scrollTargetId === null) {{
        setTimeout(function () {{
          var nav = document.querySelector('.sticky-nav');
          if (nav && typeof nav.scrollIntoView === 'function') {{
            nav.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
          }}
        }}, 40);
      }}
    }}

    var OK_ICON_HTML = '{SITE_ICONS["ok"]}';
    function flashCopyBtn(btn, doneText) {{
      if (!btn) return;
      if (!btn.dataset.origHtml) btn.dataset.origHtml = btn.innerHTML;
      if (btn._copyTimer) clearTimeout(btn._copyTimer);
      btn.innerHTML = OK_ICON_HTML + '<span>' + escapeUi(doneText || '已複製連結') + '</span>';
      btn._copyTimer = setTimeout(function () {{
        if (btn.dataset.origHtml) btn.innerHTML = btn.dataset.origHtml;
      }}, 1800);
    }}

    function copyText(txt, msg, btn, btnLabel) {{
      var fb = document.getElementById('copy-feedback');
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(txt).then(function () {{
          if (fb) fb.textContent = msg;
          flashCopyBtn(btn, btnLabel);
          showToast(msg);
        }}).catch(function () {{
          if (fb) fb.textContent = txt;
          flashCopyBtn(btn, btnLabel);
          showToast(msg);
        }});
      }} else {{
        if (fb) fb.textContent = msg + '：' + txt;
        flashCopyBtn(btn, btnLabel);
        showToast(msg);
      }}
    }}

    // Bind Events
    document.querySelectorAll('.tab-btn').forEach(function (b) {{
      b.addEventListener('click', function () {{ switchTab(b.getAttribute('data-tab')); }});
    }});
    document.querySelectorAll('[data-mobile-tab]').forEach(function (b) {{
      b.addEventListener('click', function () {{ switchTab(b.getAttribute('data-mobile-tab'), null); }});
    }});
    document.querySelectorAll('[data-jump-tab]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        var t = b.getAttribute('data-jump-tab');
        var target = b.getAttribute('data-jump-target');
        var openDet = b.getAttribute('data-open-details');
        switchTab(t, target ? target : null, openDet || '');
      }});
    }});
    document.querySelectorAll('[data-calc-size]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        var sz = Number(b.getAttribute('data-calc-size'));
        app.calc.size = sz;
        app.calc.carId = sz === 4 ? 'c1_suv4' : 'c2_mpv9';
        saveLocal(); renderCalculator();
      }});
    }});
    document.querySelectorAll('[data-calc-dur]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        app.calc.duration = b.getAttribute('data-calc-dur');
        saveLocal(); renderCalculator(); renderTidesAndClosures();
      }});
    }});
    document.querySelectorAll('[data-tide-dur]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        app.calc.duration = b.getAttribute('data-tide-dur');
        saveLocal(); renderCalculator(); renderTidesAndClosures();
      }});
    }});
    document.getElementById('calc-flight-select').addEventListener('change', function (e) {{
      app.calc.flightId = e.target.value; saveLocal(); renderCalculator();
    }});
    document.getElementById('calc-car-select').addEventListener('change', function (e) {{
      app.calc.carId = e.target.value; saveLocal(); renderCalculator();
    }});
    document.getElementById('calc-stay-select').addEventListener('change', function (e) {{
      app.calc.stayId = e.target.value; saveLocal(); renderCalculator();
    }});
    document.getElementById('tide-window-select').addEventListener('change', function (e) {{
      app.calc.windowId = e.target.value; saveLocal(); renderTidesAndClosures();
    }});
    document.querySelectorAll('[data-weather-mode]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        app.weatherMode = b.getAttribute('data-weather-mode');
        renderTidesAndClosures();
      }});
    }});
    document.querySelectorAll('[data-map-day]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        app.mapDay = b.getAttribute('data-map-day');
        renderTidesAndClosures();
      }});
    }});
    document.getElementById('map-engine-toggle-btn').addEventListener('click', function () {{
      routeMapCtrl.toggleEngine();
    }});
    document.getElementById('itinerary-body').addEventListener('click', function (e) {{
      var btn = e.target.closest('[data-focus-node]');
      if (!btn) return;
      app.mapDay = btn.getAttribute('data-focus-day') || 'all';
      renderTidesAndClosures(btn.getAttribute('data-focus-node'));
      var mapCard = document.getElementById('route-map-card');
      if (mapCard && typeof mapCard.scrollIntoView === 'function') {{
        mapCard.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }}
    }});
    document.querySelectorAll('[data-track-filter]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        app.trackFilter = b.getAttribute('data-track-filter'); renderCalculator();
      }});
    }});
    document.getElementById('stays-grid').addEventListener('click', function (e) {{
      var btn = e.target.closest('[data-pick-stay]');
      if (!btn) return;
      app.calc.stayId = btn.getAttribute('data-pick-stay');
      saveLocal(); renderCalculator();
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }});
    document.getElementById('color-swatches').addEventListener('click', function (e) {{
      var sw = e.target.closest('[data-swatch-idx]');
      if (!sw) return;
      app.selectedColorIdx = Number(sw.getAttribute('data-swatch-idx')) || 0;
      renderColorSwatches();
    }});
    document.getElementById('join-friend-btn').addEventListener('click', joinOrUpdateFriend);
    document.getElementById('new-friend-nick').addEventListener('keydown', function (e) {{
      if (e.key === 'Enter') {{ e.preventDefault(); joinOrUpdateFriend(); }}
    }});
    document.getElementById('voter-tabs-container').addEventListener('click', function (e) {{
      var btn = e.target.closest('[data-voter]');
      if (!btn) return;
      app.activeVoter = btn.getAttribute('data-voter');
      saveLocal(); renderVoteForm();
    }});
    document.getElementById('tools-toggle-btn').addEventListener('click', function () {{
      var drawer = document.getElementById('voter-tools-drawer');
      if (!drawer) return;
      var open = drawer.classList.toggle('is-open');
      this.setAttribute('aria-expanded', open ? 'true' : 'false');
    }});
    document.getElementById('vote-form').addEventListener('change', function (e) {{
      var inp = e.target;
      if (!inp || !inp.getAttribute('data-qid')) return;
      if (!hasActiveVoter()) {{
        renderVoteForm();
        promptJoinFirst();
        return;
      }}
      var v = ensureVoter(app.activeVoter);
      var qid = inp.getAttribute('data-qid');
      var mode = inp.getAttribute('data-mode');
      var mkey = inp.getAttribute('data-mkey');
      if (mode === 'single') {{
        v.votes[qid] = inp.value;
      }} else {{
        var arr = Array.isArray(v.multiPicks[mkey]) ? v.multiPicks[mkey].slice() : [];
        var idx = arr.indexOf(inp.value);
        if (inp.checked && idx === -1) arr.push(inp.value);
        if (!inp.checked && idx !== -1) arr.splice(idx, 1);
        v.multiPicks[mkey] = arr;
      }}
      v.updatedAt = Date.now();
      saveLocal(); renderVoterBar(); renderConsensus(); updateVoteProgress(v);
      syncMgr.schedulePush(app.activeVoter, v);
    }});
    document.getElementById('vote-form').addEventListener('click', function (e) {{
      if (hasActiveVoter()) return;
      if (e.target && e.target.closest && e.target.closest('.vote-opt, input[data-qid]')) {{
        e.preventDefault();
        promptJoinFirst();
      }}
    }});
    document.getElementById('reset-active-voter-btn').addEventListener('click', function () {{
      if (!hasActiveVoter()) {{ promptJoinFirst(); return; }}
      var cur = ensureVoter(app.activeVoter);
      var name = getVoterDisplayName(app.activeVoter);
      if (!window.confirm('確定要清空「' + name + '」的所有投票選擇嗎？（不會影響其他成員）')) return;
      var keepColor = cur && cur.votes && cur.votes._color ? cur.votes._color : undefined;
      var nextVotes = {{}};
      if (keepColor !== undefined) nextVotes._color = keepColor;
      app.voters[app.activeVoter] = {{ votes: nextVotes, multiPicks: {{}}, nickname: name, updatedAt: Date.now() }};
      saveLocal(); renderVoteForm(); renderConsensus();
      syncMgr.schedulePush(app.activeVoter, app.voters[app.activeVoter]);
      showToast('已清空「' + name + '」的投票');
    }});
    document.getElementById('manual-sync-btn').addEventListener('click', function () {{ syncMgr.pullNow(true); }});
    document.getElementById('apply-sync-cfg-btn').addEventListener('click', function () {{
      syncMgr.configure({{
        endpoint: document.getElementById('sync-endpoint-input').value,
        room: document.getElementById('sync-room-input').value
      }});
    }});
    document.getElementById('offline-sync-btn').addEventListener('click', function () {{ syncMgr.disconnect(); }});
    document.getElementById('packing-checklist-box').addEventListener('change', function (e) {{
      var inp = e.target;
      var cid = inp && inp.getAttribute('data-chk-id');
      if (!cid) return;
      var patch = {{}};
      patch[cid] = {{ checked: inp.checked, updatedAt: Date.now() }};
      app.checklist[cid] = patch[cid];
      saveLocal();
      syncMgr.schedulePush(null, null, {{ checklist: patch }});
    }});
    var heroShareBtn = document.getElementById('hero-share-btn');
    if (heroShareBtn) {{
      heroShareBtn.addEventListener('click', function () {{
        var base = location.href.split('?')[0].split('#')[0];
        var p = syncMgr.buildSyncParams();
        var url = base + (p ? '?' + p : '');
        var hfb = document.getElementById('hero-share-fb');
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(url).then(function () {{
            if (hfb) hfb.textContent = '已複製共用網址！';
            flashCopyBtn(heroShareBtn, '已複製網址');
            showToast('已複製共用網址，可直接貼到群組！');
          }}).catch(function () {{
            if (hfb) hfb.textContent = url;
            flashCopyBtn(heroShareBtn, '已複製網址');
          }});
        }} else {{
          if (hfb) hfb.textContent = url;
          flashCopyBtn(heroShareBtn, '已複製網址');
        }}
      }});
    }}
    var copySummaryBtn = document.getElementById('copy-summary-btn');
    if (copySummaryBtn) {{
      copySummaryBtn.addEventListener('click', function () {{
        var outEl = document.getElementById('summary-output');
        var txt = outEl ? outEl.value : '';
        copyText(txt, '已複製 LINE 群組摘要！', this, '已複製摘要');
      }});
    }}
    var shareSummaryBtn = document.getElementById('share-summary-btn');
    if (shareSummaryBtn && navigator.share) {{
      shareSummaryBtn.hidden = false;
      shareSummaryBtn.addEventListener('click', function () {{
        var outEl = document.getElementById('summary-output');
        var txt = outEl ? outEl.value : '';
        navigator.share({{ title: '2027 寒假澎湖慢旅揪團進度', text: txt }}).catch(function () {{}});
      }});
    }}
    document.getElementById('copy-room-url-btn').addEventListener('click', function () {{
      var base = location.href.split('?')[0].split('#')[0];
      var p = syncMgr.buildSyncParams();
      copyText(base + (p ? '?' + p : ''), '已複製共用同步網址，可直接貼到群組', this, '已複製共用網址');
    }});
    document.getElementById('copy-voter-url-btn').addEventListener('click', function () {{
      if (!hasActiveVoter()) {{ promptJoinFirst(); return; }}
      var base = location.href.split('?')[0].split('#')[0];
      var p = syncMgr.buildSyncParams();
      var url = base + '?as=' + encodeURIComponent(app.activeVoter) + (p ? '&' + p : '');
      copyText(url, '已複製「' + getVoterDisplayName(app.activeVoter) + '」專屬網址', this, '已複製成員直連');
    }});
    document.getElementById('copy-relay-url-btn').addEventListener('click', function () {{
      var base = location.href.split('?')[0].split('#')[0];
      var encoded = btoa(unescape(encodeURIComponent(JSON.stringify({{ voters: app.voters }}))));
      copyText(base + '?snap=' + encodeURIComponent(encoded), '已複製離線快照接力網址', this, '已複製快照網址');
    }});
    document.getElementById('download-dynamic-ics-btn').addEventListener('click', function () {{
      var w = DATA.windows.find(function (x) {{ return x.id === app.calc.windowId; }}) || DATA.windows[0];
      var f = DATA.flights.find(function (x) {{ return x.id === app.calc.flightId; }}) || DATA.flights[0];
      var c = DATA.carConfigs.find(function (x) {{ return x.id === app.calc.carId; }}) || DATA.carConfigs[0];
      var s = DATA.stays.find(function (x) {{ return x.id === app.calc.stayId; }}) || DATA.stays[0];
      var dates = app.calc.duration === '3d2n' ? w.dates3d2n : w.dates4d3n;
      window.PenghuTools.downloadIcs({{
        dates: dates,
        flightLabel: f.name + ' (' + f.outbound + ')',
        carLabel: c.name,
        stayName: s.name,
        tideNote: '本梯次奎壁山推薦：' + w.bestKuibishanDay,
        kuibishanPeriod: w.kuibishanPeriod
      }}, 'penghu-2027-' + w.id + '-' + app.calc.duration + '.ics');
    }});

    loadLocal();
    initSelects();
    renderCalculator();
    renderTidesAndClosures();
    renderVoteForm();
    renderConsensus();
    renderChecklist();
    renderShareQr();

    updateTabIndicator();
    window.addEventListener('resize', updateTabIndicator);
    if (document.fonts && document.fonts.ready) {{
      document.fonts.ready.then(updateTabIndicator);
    }}
    var heroEl = document.querySelector('.hero[data-enter]');
    if (heroEl && !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) {{
      requestAnimationFrame(function () {{
        document.documentElement.classList.add('m-enter-done');
        heroEl.classList.add('is-entering');
        setTimeout(function () {{ heroEl.classList.remove('is-entering'); }}, 1100);
      }});
    }} else {{
      document.documentElement.classList.add('m-enter-done');
    }}
  }})();</script>
</body>
</html>
"""


def main() -> int:
    repo_dir = Path(__file__).resolve().parent.parent
    default_canonical = repo_dir.parent / "preplan-draft" / "00-budget-canonical.json"
    if not default_canonical.is_file():
        sync_canonical = repo_dir.parent / "penghu-project-sync" / "preplan-draft" / "00-budget-canonical.json"
        if sync_canonical.is_file():
            default_canonical = sync_canonical
    default_route_data = repo_dir / "scripts" / "v17-route-map-data.json"

    parser = argparse.ArgumentParser(description="Build Penghu 2027 static site from canonical + route JSON")
    parser.add_argument("--canonical", default=str(default_canonical), help="Path to 00-budget-canonical.json")
    parser.add_argument("--route-data", default=str(default_route_data), help="Path to v17-route-map-data.json")
    args = parser.parse_args()

    canonical_path = Path(args.canonical).resolve()
    if not canonical_path.is_file():
        print(f"ERROR: Canonical JSON not found: {canonical_path}", file=sys.stderr)
        return 1

    route_path = Path(args.route_data).resolve()
    if not route_path.is_file():
        print(f"ERROR: Route map JSON not found: {route_path}", file=sys.stderr)
        return 1

    canonical = json.loads(canonical_path.read_text(encoding="utf-8"))
    canonical = apply_canonical_text_fixes(canonical)
    route_data = json.loads(route_path.read_text(encoding="utf-8"))
    (repo_dir / "index.html").write_text(render_html(canonical, route_data), encoding="utf-8")
    (repo_dir / "penghu-2027-3d2n.ics").write_text(build_static_ics(canonical, "3d2n"), encoding="utf-8")
    (repo_dir / "penghu-2027-4d3n.ics").write_text(build_static_ics(canonical, "4d3n"), encoding="utf-8")
    generate_images(repo_dir, canonical)

    print("BUILD_OK:", repo_dir / "index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
