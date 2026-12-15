#!/usr/bin/env python3
"""Single-JSON-source static site, ICS, and visual asset generator for 2027 Penghu Trip."""

from __future__ import annotations

import argparse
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

V17_CSS_BLOCK = r"""
    .table-scroll { overflow-x: auto; max-width: 100%; -webkit-overflow-scrolling: touch; }
    .stay-card.is-top3 { border-color: #99F6E4; background: linear-gradient(180deg, #FFFFFF 0%, #F7FCFB 100%); }
    .badge-top3 { background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
    .stay-tagline { margin: 0; font-size: 13.5px; font-weight: 700; color: var(--teal); }
    .stay-v16-box {
      background: var(--surface-alt); border-radius: 10px; padding: 9px 11px;
      font-size: 12.8px; color: var(--ink); line-height: 1.5; display: grid; gap: 4px;
    }
    .stay-v16-box strong { color: var(--slate); }
    .v16-details { padding: 14px 18px; }
    .v16-details > summary {
      list-style: none; display: flex; align-items: center; gap: 10px;
      font-size: 1.06rem; font-weight: 800; color: var(--ink); min-height: 44px; cursor: pointer;
    }
    .v16-details > summary::-webkit-details-marker { display: none; }
    .v16-details > summary::before {
      content: "▸"; display: inline-flex; align-items: center; justify-content: center;
      width: 24px; height: 24px; border-radius: 999px; background: var(--teal-soft); color: var(--teal);
      font-size: 14px; flex-shrink: 0; transition: transform 0.2s ease;
    }
    .v16-details[open] > summary::before { transform: rotate(90deg); }
    .v16-details-body { padding-top: 12px; border-top: 1px solid var(--border); margin-top: 10px; display: grid; gap: 12px; }
    .v16-mini-card {
      border: 1px solid var(--border); border-radius: 10px; padding: 12px;
      background: #fff; display: grid; gap: 5px; font-size: 13.5px;
    }
    .v16-mini-card h3 { margin: 0; font-size: 1rem; color: var(--slate); }
    .v16-chip-row { display: flex; flex-wrap: wrap; gap: 8px; }
    .v16-chip {
      background: var(--surface-alt); border: 1px solid var(--border);
      border-radius: 8px; padding: 6px 10px; font-size: 13px; font-weight: 600;
    }
    .route-toolbar {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-bottom: 12px;
    }
    .weather-toggle {
      display: inline-flex; flex-wrap: wrap; gap: 6px; padding: 4px;
      background: var(--surface-alt); border-radius: 12px; border: 1px solid var(--border);
    }
    .weather-btn {
      min-height: 44px; padding: 8px 14px; border-radius: 9px; border: 0;
      background: transparent; color: var(--ink); font-size: 14px; font-weight: 700; cursor: pointer;
    }
    .weather-btn.active[data-weather-mode="sunny"] { background: #D97706; color: #fff; }
    .weather-btn.active[data-weather-mode="windy"] { background: #1E293B; color: #fff; }
    .day-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .day-pill {
      min-height: 44px; padding: 8px 13px; border-radius: 999px;
      border: 1px solid var(--border); background: #fff; color: var(--ink);
      font-size: 13.5px; font-weight: 700; cursor: pointer;
    }
    .day-pill.active { background: var(--teal); border-color: var(--teal); color: #fff; }
    .zone-legend { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; font-size: 12.5px; align-items: center; }
    .zone-pill {
      display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px;
      border-radius: 999px; font-weight: 700; border: 1px solid rgba(24,34,48,0.1);
    }
    .zone-dot { width: 10px; height: 10px; border-radius: 999px; display: inline-block; flex-shrink: 0; }
    .route-map-stage {
      position: relative; isolation: isolate; z-index: 1;
      width: 100%; height: clamp(360px, 56vh, 520px);
      border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
      background: #E0F2FE;
    }
    #route-leaflet-map { width: 100%; height: 100%; }
    .svg-map-wrap {
      width: 100%; height: 100%; position: relative; display: flex;
      align-items: center; justify-content: center;
      background: linear-gradient(180deg, #E0F2FE 0%, #ECFEFF 100%);
    }
    .svg-map-wrap[hidden], #route-leaflet-map[hidden] { display: none; }
    .route-svg { width: 100%; height: 100%; display: block; touch-action: manipulation; }
    .svg-stop-btn { cursor: pointer; }
    .svg-popup-card {
      position: absolute; left: 10px; right: 10px; bottom: 10px; z-index: 20;
      background: rgba(255,255,255,0.97); border: 1px solid var(--border);
      border-radius: 12px; padding: 12px 14px; box-shadow: 0 8px 24px rgba(15,23,42,0.16);
      font-size: 13.5px; max-height: 55%; overflow-y: auto;
    }
    .svg-popup-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 4px; }
    .svg-popup-close {
      min-width: 36px; min-height: 36px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--surface-alt); font-weight: 700; cursor: pointer; flex-shrink: 0;
    }
    .leaflet-div-pin { background: transparent; border: 0; }
    .map-pin-badge {
      width: 28px; height: 28px; border-radius: 999px; color: #fff;
      display: flex; align-items: center; justify-content: center;
      font-weight: 800; font-size: 13px; border: 2px solid #fff;
      box-shadow: 0 2px 6px rgba(15,23,42,0.35);
    }
    .map-pin-hub {
      padding: 2px 7px; border-radius: 999px; background: #1E293B; color: #fff;
      font-size: 11px; font-weight: 700; border: 2px solid #fff; white-space: nowrap;
      box-shadow: 0 2px 6px rgba(15,23,42,0.3); display: inline-flex; align-items: center; gap: 3px;
    }
    .map-pin-hub-sm {
      width: 24px; height: 24px; border-radius: 999px; background: #334155; color: #fff;
      font-size: 12px; font-weight: 700; border: 2px solid #fff;
      box-shadow: 0 2px 6px rgba(15,23,42,0.3); display: flex; align-items: center; justify-content: center;
    }
    .map-day-bar {
      margin-top: 12px; padding: 12px 14px; border-radius: 12px;
      background: var(--surface-alt); border: 1px solid var(--border);
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    }
    .timeline-day-head {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 8px; margin-bottom: 6px;
    }
    .stop-list { display: grid; gap: 8px; margin-top: 10px; }
    .stop-item {
      display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-start; justify-content: space-between;
      padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: #fff;
    }
    .stop-main { display: flex; gap: 10px; align-items: flex-start; flex: 1; min-width: min(100%, 220px); }
    .stop-num-badge {
      width: 28px; height: 28px; border-radius: 999px; color: #fff; font-weight: 800; font-size: 13px;
      display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px;
    }
    .stop-actions { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .mini-btn {
      min-height: 38px; padding: 6px 10px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--surface-alt); color: var(--ink); text-decoration: none;
      font-size: 12.5px; font-weight: 700; cursor: pointer; display: inline-flex; align-items: center; gap: 4px;
    }
    .sticky-nav { z-index: 100; }
    a, button, summary, input, select { outline-offset: 2px; }
    a:focus-visible, button:focus-visible, summary:focus-visible, input:focus-visible, select:focus-visible {
      outline: 3px solid #D97706;
    }
    .grid-2 { grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); }
    .grid-3 { grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); }
    @media (prefers-reduced-motion: reduce) {
      .v16-details > summary::before { transition: none; }
    }
    @media (max-width: 640px) {
      .v16-details { padding: 12px 14px; }
      .route-map-stage { height: 360px; }
      .weather-toggle { width: 100%; }
      .weather-btn { flex: 1; text-align: center; padding: 8px 8px; font-size: 13px; }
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
        engineToggleBtn.textContent = preferSvg ? '🗺️ 切回實景圖磚' : '🧭 切換離線向量圖';
      }

      if (ensureLeaflet()) {
        if (enginePillEl) {
          enginePillEl.textContent = '🌐 Leaflet 實景路線圖（離線自動降級向量圖）';
          enginePillEl.className = 'sync-badge';
        }
        renderLeaflet(days, activeDays, activeDates, selectedDay, focusNodeId);
      } else {
        if (enginePillEl) {
          enginePillEl.textContent = hasLeafletLib ? '🧭 離線向量路線圖模式' : '🧭 離線向量路線圖（無需網路）';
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


def generate_images(out_dir: Path, canonical: dict[str, Any]) -> None:
    """Generate og-cover.jpg (1200x630) and apple-touch-icon.png (180x180)."""
    # 1. OG Cover (1200x630) - Penghu Basalt Slate + Coastal Horizon + Amber Sun
    img = Image.new("RGB", (1200, 630), "#152230")
    draw = ImageDraw.Draw(img)

    # Stylized basalt columns on the right
    cols = [
        (790, 290, 845, 630, "#1E3044"),
        (850, 230, 912, 630, "#233950"),
        (918, 175, 985, 630, "#2A4560"),
        (992, 245, 1052, 630, "#20364D"),
        (1058, 315, 1120, 630, "#1B2D40"),
        (1126, 360, 1200, 630, "#182738"),
    ]
    for x1, y1, x2, y2, color in cols:
        draw.rectangle([x1, y1, x2, y2], fill=color)
        draw.rectangle([x1, y1, x2, y1 + 8], fill="#385B7C")

    # Ocean horizon band & warm sand wave
    draw.rectangle([0, 490, 1200, 630], fill="#0F766E")
    draw.rectangle([0, 560, 1200, 630], fill="#FAF7F2")
    # Warm sun circle
    draw.ellipse([960, 82, 1086, 208], fill="#D97706")

    f_badge = load_font(26, bold=True)
    f_title = load_font(68, bold=True)
    f_sub = load_font(34, bold=True)
    f_meta = load_font(26, bold=False)

    # Pill badge (measured dynamically so text never overflows)
    badge_txt = "2027 寒假避春節・4–6 人慢旅企劃"
    bx0, by0, bx1, by1 = draw.textbbox((98, 84), badge_txt, font=f_badge)
    draw.rounded_rectangle([72, 74, bx1 + 28, by1 + 14], radius=24, fill="#0F766E")
    draw.text((98, 84), badge_txt, font=f_badge, fill="#FAF7F2")

    draw.text((72, 162), "澎湖冬日慢旅決策網", font=f_title, fill="#FAF7F2")
    draw.text((72, 258), "3天2夜 vs 4天3夜｜互動路線地圖 × 晴雨切換 × 雲端投票", font=f_sub, fill="#FDE68A")
    draw.text((72, 336), "嘉義 CYI 立榮直飛（布袋港冬季停航）｜租汽車避東北季風", font=f_meta, fill="#CBD5E1")
    draw.text((72, 382), "11 家冬日實營旅宿三賽道・週一～週日公休引擎・room=penghu2027", font=f_meta, fill="#94A3B8")
    draw.text((72, 578), canonical["meta"]["siteUrl"], font=f_meta, fill="#182230")

    img.save(out_dir / "og-cover.jpg", "JPEG", quality=92)

    # 2. Apple Touch Icon (180x180)
    icon = Image.new("RGB", (180, 180), "#152230")
    idraw = ImageDraw.Draw(icon)
    idraw.ellipse([104, 24, 152, 72], fill="#D97706")
    idraw.rectangle([0, 118, 180, 180], fill="#0F766E")
    idraw.rectangle([0, 148, 180, 180], fill="#FAF7F2")
    f_icon_big = load_font(54, bold=True)
    f_icon_sm = load_font(20, bold=True)
    idraw.text((22, 34), "澎湖", font=f_icon_big, fill="#FAF7F2")
    idraw.text((24, 122), "2027 冬旅", font=f_icon_sm, fill="#FAF7F2")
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


def render_html(canonical: dict[str, Any], route_data: dict[str, Any]) -> str:
    meta = canonical["meta"]
    site_url = html.escape(meta["siteUrl"])
    endpoint = html.escape(meta["appsScriptEndpoint"])
    room = html.escape(meta["defaultRoom"])
    canonical_json = json.dumps(canonical, ensure_ascii=False).replace("</", "<\\/")
    route_json = json.dumps(route_data, ensure_ascii=False).replace("</", "<\\/")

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
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>2027 寒假澎湖慢旅｜4–6 人團 3D2N &amp; 4D3N 決策投票網</title>
  <meta name="description" content="2027 寒假避春節澎湖慢旅（4–6人｜3天2夜/4天3夜）：嘉義 CYI 直飛、租汽車防冬風、奎壁山官方潮汐、週一至週日公休引擎與 6 人即時雲端同步投票。" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="2027 寒假澎湖慢旅｜4–6 人雙天數互動投票網" />
  <meta property="og:description" content="即時試算 4/5/6 人費用、對照 2027 年 1–2 月奎壁山官方潮汐與餐廳公休，跨手機即時同步共識！" />
  <meta property="og:url" content="{site_url}" />
  <meta property="og:image" content="{site_url}og-cover.jpg" />
  <link rel="apple-touch-icon" href="apple-touch-icon.png" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.min.css" crossorigin="" />
  <style>
    :root {{
      --bg: #FAF7F2;
      --surface: #FFFFFF;
      --surface-alt: #F3EDE3;
      --ink: #182230;
      --ink-muted: #526071;
      --border: #E4DDD2;
      --teal: #0F766E;
      --teal-soft: #E6F4F1;
      --amber: #B45309;
      --amber-soft: #FEF3C7;
      --rose: #BE123C;
      --rose-soft: #FFE4E6;
      --slate: #1E293B;
      --radius: 14px;
      --shadow: 0 2px 10px rgba(24, 34, 48, 0.06);
    }}
    * {{ box-sizing: border-box; }}
    html {{ -webkit-text-size-adjust: 100%; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", system-ui, -apple-system, sans-serif;
      line-height: 1.58;
      overflow-x: hidden;
    }}
    .tabular {{ font-variant-numeric: tabular-nums; }}
    .wrap {{ max-width: 1100px; margin: 0 auto; padding: 0 16px 64px; }}
    .no-js-banner {{
      background: var(--amber-soft); color: #78350F; padding: 10px 16px;
      font-size: 14px; text-align: center; border-bottom: 1px solid #FDE68A;
    }}
    .js-ready .no-js-banner {{ display: none; }}
    .hero {{
      background: linear-gradient(135deg, #162231 0%, #1F364D 62%, #0F766E 100%);
      color: #FAF7F2; padding: 28px 16px 24px; border-bottom: 4px solid #D97706;
    }}
    .hero-inner {{ max-width: 1100px; margin: 0 auto; }}
    .hero-pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .hero-pill {{
      background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.22);
      padding: 4px 12px; border-radius: 999px; font-size: 13px; color: #FDE68A;
    }}
    .hero h1 {{ margin: 0 0 8px; font-size: clamp(1.5rem, 4vw, 2.25rem); line-height: 1.25; }}
    .hero-sub {{ margin: 0; color: #E2E8F0; font-size: 15px; max-width: 760px; }}
    .hero-cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; }}
    .hero-cta {{
      min-height: 44px; padding: 10px 16px; border-radius: 10px;
      font-size: 14.5px; font-weight: 800; cursor: pointer;
      border: 1px solid rgba(255,255,255,0.28);
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    }}
    .hero-cta-primary {{ background: #F59E0B; color: #182230; border-color: #F59E0B; }}
    .hero-cta-accent {{ background: #FFFFFF; color: #0F766E; border-color: #FFFFFF; }}
    .hero-cta-ghost {{ background: rgba(255,255,255,0.12); color: #FAF7F2; }}
    .sticky-nav {{
      position: sticky; top: 0; z-index: 40;
      background: rgba(250, 247, 242, 0.96); backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border); padding: 8px 12px;
    }}
    .nav-inner {{
      max-width: 1100px; margin: 0 auto;
      display: flex; gap: 8px; align-items: center; justify-content: space-between; flex-wrap: wrap;
    }}
    .tab-bar {{ display: flex; gap: 6px; overflow-x: auto; max-width: 100%; padding-bottom: 2px; }}
    .tab-btn {{
      min-height: 44px; padding: 8px 14px; border-radius: 999px;
      border: 1px solid var(--border); background: var(--surface); color: var(--ink);
      font-size: 14px; font-weight: 700; cursor: pointer; white-space: nowrap;
      transition: none;
    }}
    .tab-btn[aria-selected="true"] {{
      background: var(--teal); color: #fff; border-color: var(--teal);
    }}
    .sync-badge {{
      display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600;
      padding: 6px 12px; border-radius: 999px; background: var(--teal-soft); color: var(--teal);
    }}
    .sync-badge.error {{ background: var(--rose-soft); color: var(--rose); }}
    .sync-badge.offline {{ background: var(--surface-alt); color: var(--ink-muted); }}
    .panel {{ padding-top: 20px; }}
    .panel[hidden] {{ display: none; }}
    #calc-card, #route-map-card, #vote-progress-box {{ scroll-margin-top: 78px; }}
    .card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 18px; margin-bottom: 18px; box-shadow: var(--shadow);
    }}
    .card h2 {{ margin: 0 0 8px; font-size: 1.25rem; color: var(--ink); }}
    .section-desc {{ margin: 0 0 14px; color: var(--ink-muted); font-size: 14px; }}
    .alert-box {{
      background: var(--amber-soft); border-left: 4px solid var(--amber);
      padding: 12px 14px; border-radius: 8px; font-size: 14px; margin-bottom: 16px;
    }}
    .alert-danger {{ background: var(--rose-soft); border-left-color: var(--rose); color: #881337; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }}
    .ctrl-group {{ margin-bottom: 14px; }}
    .ctrl-label {{ display: block; font-size: 13px; font-weight: 700; color: var(--ink-muted); margin-bottom: 6px; }}
    .seg-row {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .seg-btn, .filter-btn {{
      min-height: 44px; padding: 8px 14px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--surface); color: var(--ink);
      font-size: 14px; font-weight: 600; cursor: pointer;
    }}
    .seg-btn.active, .filter-btn.active {{
      background: var(--slate); color: #fff; border-color: var(--slate);
    }}
    select.ui-select, input.sync-input {{
      width: 100%; min-height: 44px; padding: 10px 12px; border-radius: 10px;
      border: 1px solid var(--border); background: #fff; color: var(--ink); font-size: 15px;
    }}
    .budget-hero {{
      background: linear-gradient(135deg, #ECFDF8 0%, #FFFBEB 100%);
      border: 1px solid #B7E4D8; border-radius: 12px; padding: 16px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
      margin: 14px 0;
    }}
    .budget-big {{ font-size: 2rem; font-weight: 800; color: var(--teal); line-height: 1.1; }}
    .budget-table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    .budget-table th, .budget-table td {{
      padding: 9px 8px; border-bottom: 1px solid var(--border); text-align: left;
    }}
    .budget-table td:last-child {{ text-align: right; font-weight: 700; }}
    .stay-card {{
      border: 1px solid var(--border); border-radius: 12px; padding: 15px;
      background: var(--surface); display: flex; flex-direction: column; gap: 8px;
    }}
    .stay-card.selected {{ border: 2px solid var(--teal); background: #F4FBF9; }}
    .stay-head {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .badge {{
      display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 12px; font-weight: 700;
    }}
    .badge-track {{ background: var(--teal-soft); color: var(--teal); }}
    .badge-tier {{ background: var(--surface-alt); color: var(--ink); }}
    .badge-ok {{ background: #DCFCE7; color: #166534; }}
    .badge-warn {{ background: var(--rose-soft); color: var(--rose); }}
    .stay-card h3 {{ margin: 0; font-size: 1.08rem; }}
    .stay-meta, .stay-note {{ margin: 0; font-size: 13.5px; color: var(--ink-muted); }}
    .stay-price {{ margin: 0; font-size: 14px; color: var(--ink); }}
    .stay-links {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: auto; padding-top: 6px; }}
    .stay-links a, .btn-pick-stay, .action-btn {{
      min-height: 44px; display: inline-flex; align-items: center; justify-content: center;
      padding: 8px 13px; border-radius: 10px; border: 1px solid var(--border);
      background: var(--surface-alt); color: var(--ink); text-decoration: none;
      font-size: 13.5px; font-weight: 700; cursor: pointer;
    }}
    .action-btn.primary {{ background: var(--teal); border-color: var(--teal); color: #fff; }}
    .action-btn.danger {{ background: var(--rose-soft); border-color: #FECDD3; color: var(--rose); }}
    .btn-pick-stay {{ background: var(--teal-soft); border-color: #99F6E4; color: var(--teal); }}
    .tide-table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    .tide-table th, .tide-table td {{ padding: 9px 8px; border-bottom: 1px solid var(--border); text-align: left; }}
    .tide-row-prime {{ background: #ECFDF8; font-weight: 700; }}
    .timeline-day {{ border-left: 3px solid var(--teal); padding-left: 14px; margin-bottom: 16px; }}
    .timeline-day h3 {{ margin: 0 0 6px; font-size: 1.06rem; }}
    .spot-row {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start;
      gap: 8px; padding: 10px 0; border-bottom: 1px solid var(--border);
    }}
    .voter-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .voter-pill {{
      min-height: 44px; padding: 8px 14px; border-radius: 999px;
      border: 1px solid var(--border); background: #fff; font-weight: 700; font-size: 14px; cursor: pointer;
    }}
    .voter-pill.active {{ background: var(--teal); border-color: var(--teal); color: #fff; }}
    .vote-q {{ border: 1px solid var(--border); border-radius: 12px; padding: 14px; margin: 0 0 14px; }}
    .vote-q legend {{ font-weight: 800; padding: 0 6px; font-size: 15px; }}
    .vote-opts {{ display: grid; gap: 8px; margin-top: 8px; }}
    .vote-opt {{
      display: flex; align-items: flex-start; gap: 10px; min-height: 44px;
      padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; cursor: pointer;
      background: #fff; font-size: 14.5px;
    }}
    .vote-opt input {{ width: 20px; height: 20px; margin-top: 2px; flex-shrink: 0; accent-color: var(--teal); }}
    .vote-opt:has(input:checked) {{ border-color: var(--teal); background: var(--teal-soft); font-weight: 600; }}
    .chk-row {{
      display: flex; align-items: flex-start; gap: 10px; min-height: 44px; padding: 8px 10px;
      border-bottom: 1px solid var(--border); cursor: pointer; font-size: 14.5px;
    }}
    .chk-row input {{ width: 20px; height: 20px; margin-top: 2px; flex-shrink: 0; accent-color: var(--teal); }}
    .pack-group h4 {{ margin: 14px 0 6px; color: var(--teal); font-size: 15px; }}
    .qr-wrap {{ max-width: 210px; margin: 12px auto; padding: 10px; background: #fff; border: 1px solid var(--border); border-radius: 12px; }}
    .qr-svg {{ width: 100%; height: auto; display: block; }}
    details summary {{ cursor: pointer; font-weight: 700; min-height: 44px; display: flex; align-items: center; }}
    .consensus-bar {{ height: 10px; background: var(--surface-alt); border-radius: 999px; overflow: hidden; margin-top: 4px; }}
    .consensus-fill {{ height: 100%; background: var(--teal); }}
    .tide-quick-bar {{
      background: var(--surface-alt); border: 1px solid var(--border); border-radius: 12px;
      padding: 12px 14px; margin-bottom: 14px;
    }}
    .tide-quick-bar .ctrl-group {{ margin-bottom: 0; }}
    .vote-progress-box {{
      background: var(--teal-soft); border: 1px solid #99F6E4; border-radius: 12px;
      padding: 12px 14px; margin-bottom: 14px;
    }}
    .vote-progress-head {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 8px; margin-bottom: 6px; font-size: 14px; font-weight: 800; color: var(--teal);
    }}
    .vote-optional-details {{
      border: 1px solid var(--border); border-radius: 12px; padding: 10px 14px;
      background: var(--bg); margin-top: 14px;
    }}
    .vote-optional-details summary {{ justify-content: space-between; gap: 10px; }}
    .vote-optional-body {{ margin-top: 12px; }}
    .opt-pill {{
      display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px;
      font-weight: 700; background: var(--surface-alt); color: var(--ink-muted); flex-shrink: 0;
    }}
    .opt-pill.has-picks {{ background: var(--teal-soft); color: var(--teal); }}
    .panel-next-bar {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 10px; background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 14px 16px; margin-top: 6px; box-shadow: var(--shadow);
    }}
    .panel-next-hint {{ font-size: 14px; color: var(--ink-muted); font-weight: 600; }}
    .panel-next-actions {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .mobile-bottom-nav {{ display: none; }}
    @media (max-width: 640px) {{
      .wrap {{ padding-bottom: calc(96px + env(safe-area-inset-bottom)); }}
      #calc-card, #route-map-card, #vote-progress-box {{ scroll-margin-top: 158px; }}
      .card {{ padding: 14px; }}
      .budget-big {{ font-size: 1.65rem; }}
      .tide-table, .budget-table {{ font-size: 13px; }}
      .tab-bar {{ display: grid; grid-template-columns: 1fr 1fr; width: 100%; overflow: visible; }}
      .tab-btn {{ text-align: center; padding: 8px 6px; font-size: 13px; }}
      .hero-cta-row {{ display: grid; grid-template-columns: 1fr; }}
      .hero-cta {{ width: 100%; }}
      .panel-next-bar {{ flex-direction: column; align-items: stretch; }}
      .panel-next-actions .action-btn {{ flex: 1 1 auto; }}
      .mobile-bottom-nav {{
        position: fixed; left: 0; right: 0; bottom: 0; z-index: 60;
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px;
        background: rgba(255, 255, 255, 0.97); backdrop-filter: blur(8px);
        border-top: 1px solid var(--border);
        padding: 6px 8px calc(6px + env(safe-area-inset-bottom));
        box-shadow: 0 -4px 14px rgba(24, 34, 48, 0.08);
      }}
      .mobile-nav-btn {{
        min-height: 44px; border: 0; border-radius: 10px; background: transparent;
        color: var(--ink-muted); font-size: 12px; font-weight: 700; cursor: pointer;
        display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px;
      }}
      .mobile-nav-btn.active {{ background: var(--teal-soft); color: var(--teal); }}
    }}
    {V17_CSS_BLOCK}
  </style>
</head>
<body>
  <div class="no-js-banner">
    目前為純靜態預覽模式（可能是在 iPhone「檔案」或雲端硬碟 App 內開啟）。若要啟用即時試算、動態公休與跨手機雲端投票，請改用 <strong>Safari</strong> 或電腦瀏覽器開啟線上網址。
  </div>

  <header class="hero">
    <div class="hero-inner">
      <div class="hero-pills">
        <span class="hero-pill">2027 寒假避春節（避開 02/03–02/11）</span>
        <span class="hero-pill">4–6 人團 × 3天2夜 / 4天3夜</span>
        <span class="hero-pill">嘉義 CYI 直飛馬公（布袋港停航）</span>
      </div>
      <h1>2027 澎湖冬日慢旅｜決策試算＆共識投票網</h1>
      <p class="hero-sub">虎尾／嘉義出發 35 分直飛馬公｜滑 2 分鐘看懂 4 區路線、算好人均花費、順手投下你方便的梯次與住宿！</p>
      <div class="hero-cta-row">
        <button type="button" class="hero-cta hero-cta-primary" data-jump-tab="tides" data-jump-target="route-map-card">🗺️ 看 4 區互動路線地圖</button>
        <button type="button" class="hero-cta hero-cta-accent" data-jump-tab="vote" data-jump-target="vote-progress-box">🗳️ 1 分鐘快速投票</button>
        <button type="button" class="hero-cta hero-cta-ghost" data-jump-tab="overview" data-jump-target="calc-card">📊 算 4–6 人預算</button>
      </div>
    </div>
  </header>

  <nav class="sticky-nav" aria-label="主導覽">
    <div class="nav-inner">
      <div class="tab-bar" role="tablist">
        <button class="tab-btn" role="tab" id="tab-overview" aria-selected="true" aria-controls="panel-overview" data-tab="overview">1. 企劃與試算</button>
        <button class="tab-btn" role="tab" id="tab-tides" aria-selected="false" aria-controls="panel-tides" data-tab="tides">2. 路線地圖・行程</button>
        <button class="tab-btn" role="tab" id="tab-vote" aria-selected="false" aria-controls="panel-vote" data-tab="vote">3. 我要投票（6人）</button>
        <button class="tab-btn" role="tab" id="tab-consensus" aria-selected="false" aria-controls="panel-consensus" data-tab="consensus">4. 共識＆行李清單</button>
      </div>
      <div id="sync-status-pill" class="sync-badge">連線同步中（{room}）</div>
    </div>
  </nav>

  <main class="wrap">
    <!-- PANEL 1: OVERVIEW & LIVE CALCULATOR -->
    <section id="panel-overview" class="panel" role="tabpanel" aria-labelledby="tab-overview">
      <div class="alert-box">
        <strong>冬季澎湖規劃紅線已鎖定：</strong>① 每年 10 月中～3 月底<strong>嘉義布袋港客輪全面停航</strong>，全案採<strong>嘉義機場（CYI）立榮航空直飛（16:25 去 / 15:10 回）</strong>，台中（RMQ）/ 高雄（KHH）作 4–6 人餘位備援；② 避開 <code>02/03–02/11</code> 春節管制期（不用錯開海生館，1 月底 <code>01/26–02/01</code> 黃金梯次全面開放）；③ 寒假東北季風強（體感 10–13°C），島內<strong>優先推薦租汽車</strong>保暖（試算與投票亦提供機車選項，點選可見完整冬風安全與行李限制說明）。
      </div>

      <article class="card" id="calc-card">
        <h2>即時費用試算器（4 / 5 / 6 人 × 3D2N / 4D3N）</h2>
        <p class="section-desc">切換下方條件，立即顯示每人分攤與整團預算（機票採立榮公開全額表；訂位搶到早鳥優惠只會更省）。</p>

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
              <button type="button" class="seg-btn active" data-calc-dur="3d2n">3 天 2 夜（主案）</button>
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
            <label class="ctrl-label" for="calc-car-select">澎湖租汽車配置</label>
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
            <div style="font-size:1.35rem;font-weight:800" id="calc-group-total">NT$ 35,600</div>
          </div>
        </div>

        <div class="table-scroll">
          <table class="budget-table tabular">
            <thead><tr><th>費用項目</th><th>明細說明</th><th style="text-align:right">每人金額</th></tr></thead>
            <tbody id="calc-breakdown-body"></tbody>
          </table>
        </div>
      </article>

      <article class="card">
        <h2>三大住宿賽道實查總覽（11 家冬季實營）</h2>
        <p class="section-desc">所有旅宿皆已排除冬季停業店家；已整合 v1.6 Top 3 秒選（<strong>S05 好漫行旅／S01 澎澄飯店／S06 朗朗山水</strong>）與各家床型、暖氣及訂前電話檢核。</p>
        <div class="seg-row" id="stay-track-filters" style="margin-bottom:14px">
          <button type="button" class="filter-btn active" data-track-filter="top3">🏆 只看 Top 3 秒選</button>
          <button type="button" class="filter-btn" data-track-filter="all">顯示全部 11 家</button>
          <button type="button" class="filter-btn" data-track-filter="city">賽道 1｜馬公市區</button>
          <button type="button" class="filter-btn" data-track-filter="south">賽道 2｜山水南環＆包棟</button>
          <button type="button" class="filter-btn" data-track-filter="north">賽道 3｜湖西白沙西嶼</button>
        </div>
        <div class="grid-3" id="stays-grid">
          {"".join(stays_static_cards)}
        </div>
      </article>

      <details class="card v16-details" id="v16-car-rental-details">
        <summary>🚗 4 家馬公機場車行比價（祥發／博明／六合／中興樂夏＋AVIS 備援・排除 7 人座 Sienta）</summary>
        <div class="v16-details-body">
          <div class="alert-box alert-danger" style="margin:0">
            <strong>⚠️ 車型紅線：</strong>{html.escape(car_v.get("exclusionWarning", ""))}
          </div>
          <div class="alert-box" style="margin:0">
            <strong>🛡️ 保險與冬風提醒：</strong>{html.escape(car_v.get("insuranceTip", ""))}
          </div>
          <div class="v16-chip-row">{car_rate_chips}</div>
          <div class="grid-2">{"".join(car_vendor_cards)}</div>
        </div>
      </details>

      <details class="card v16-details" id="v16-baggage-details">
        <summary>🧳 立榮 10kg 託運＋7kg 手提＆伴手禮不超重攻略（黑糖糕 vs 干貝醬宅配）</summary>
        <div class="v16-details-body">
          <div class="v16-mini-card">
            <div><strong>✈️ 執飛機型：</strong>{html.escape(bag_v.get("aircraft", ""))}</div>
            <div><strong>🧳 免費託運：</strong>{html.escape(bag_v.get("checkedLimit", ""))}</div>
            <div><strong>🎒 免費手提：</strong>{html.escape(bag_v.get("carryOnLimit", ""))}</div>
            <div><strong>⚖️ 超重費率：</strong>{html.escape(bag_v.get("excessFee", ""))}</div>
          </div>
          <div class="alert-box" style="margin:0">
            <strong>打包不超重守則：</strong>
            <ul style="margin:6px 0 0;padding-left:20px">{bag_rules_li}</ul>
          </div>
          <div class="grid-3">{"".join(souvenir_cards)}</div>
        </div>
      </details>

      <div class="panel-next-bar">
        <span class="panel-next-hint">看完人均預算與 Top 3 旅宿了？接下來看實際路線怎麼跑：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="tides">🗺️ 下一步：看 4 區互動路線地圖 →</button>
          <button type="button" class="action-btn" data-jump-tab="vote">🗳️ 直接去投票</button>
        </div>
      </div>
    </section>

    <!-- PANEL 2: TIDES, CLOSURES & ITINERARY -->
    <section id="panel-tides" class="panel" role="tabpanel" aria-labelledby="tab-tides" hidden>
      <article class="card" id="route-map-card">
        <div class="tide-quick-bar">
          <div class="grid-2">
            <div class="ctrl-group">
              <label class="ctrl-label" for="tide-window-select">選擇候選梯次（皆避開 02/03–02/11 春節管制）</label>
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
            <h2 style="margin:0 0 4px">互動路線地圖＆晴雨切換</h2>
            <p class="section-desc" style="margin:0">依所選梯次與天數繪製分區動線（<code>✈️ MZG</code>、<code>🅿️</code> 市區停車場、<code>①②③④</code> 順序站點），離線或無網路時自動切換為向量澎湖地圖。</p>
          </div>
          <div id="map-engine-pill" class="sync-badge offline">🧭 載入路線地圖中...</div>
        </div>

        <div class="route-toolbar">
          <div class="weather-toggle" id="weather-mode-toggle" role="group" aria-label="晴雨行程模式切換">
            <button type="button" class="weather-btn active" data-weather-mode="sunny" aria-pressed="true">☀️ 晴天戶外版</button>
            <button type="button" class="weather-btn" data-weather-mode="windy" aria-pressed="false">💨 強風／雨天備案</button>
          </div>
          <button type="button" id="map-engine-toggle-btn" class="mini-btn" hidden>🧭 切換離線向量圖</button>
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
          <span class="zone-pill" style="background:#F1F5F9;color:#334155">✈️ MZG ／ 🅿️ 市區停車場</span>
        </div>

        <div class="route-map-stage">
          <div id="route-leaflet-map" hidden></div>
          <div id="route-svg-map" class="svg-map-wrap"></div>
        </div>

        <div id="map-day-action-bar" class="map-day-bar"></div>
      </article>

      <article class="card" id="itinerary-card">
        <div class="route-toolbar" style="margin-bottom:8px">
          <h2 id="itinerary-title" style="margin:0">動態慢旅時間軸（依所選梯次潮汐自動編排）</h2>
          <div class="weather-toggle" role="group" aria-label="時間軸晴雨切換">
            <button type="button" class="weather-btn active" data-weather-mode="sunny" aria-pressed="true">☀️ 晴天戶外版</button>
            <button type="button" class="weather-btn" data-weather-mode="windy" aria-pressed="false">💨 強風／雨天備案</button>
          </div>
        </div>
        <div id="itinerary-body"></div>
      </article>

      <article class="card">
        <h2>梯次連動｜奎壁山官方潮汐 × 餐廳週休引擎</h2>
        <p class="section-desc">點選上方候選梯次與天數，立即對齊澎管處 116 年 1–2 月官方潮汐表與週一～週日公休警戒。</p>
        <div id="tide-window-summary" class="alert-box"></div>
        <div style="overflow-x:auto">
          <table class="tide-table tabular">
            <thead><tr><th>日期</th><th>滿潮</th><th>乾潮</th><th>官方安全通行時段</th><th>CYI 行程建議</th></tr></thead>
            <tbody id="tide-table-body"></tbody>
          </table>
        </div>
      </article>

      <article class="card">
        <h2>澎湖冬季實營美食、咖啡與強風備案（即時公休偵測）</h2>
        <div class="alert-box alert-danger">
          <strong>冬季停業排雷：</strong>① <strong>玉冠嫩仙草</strong>（11–2 月冬休放寒假）已排除，改排冬季有開的<strong>紫玉仙草</strong>；② <strong>澎湖龜雞蛋糕</strong>停業不納入；③ 西嶼<strong>清心飲食店</strong>冬季週一～五無晚餐（僅開午餐 11:00–14:00），且僅收現金。
        </div>
        <div id="spots-closure-list"></div>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">看懂每日動線與晴雨備案了嗎？馬上投下你的梯次與住宿偏好：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="vote">🗳️ 看懂行程了！1 分鐘快速投票 →</button>
        </div>
      </div>
    </section>

    <!-- PANEL 3: MULTI-VOTER VOTE -->
    <section id="panel-vote" class="panel" role="tabpanel" aria-labelledby="tab-vote" hidden>
      <article class="card">
        <h2>跨手機雲端即時投票（支援最多 6 位旅伴）</h2>
        <p class="section-desc">先點選你的席次並輸入暱稱，填完下方「<strong>核心 4 題</strong>」即完成投票，系統每 10 秒自動同步至房間 <code>{room}</code>。</p>

        <div class="voter-bar" id="voter-selector-bar"></div>
        <div class="grid-2" style="margin-bottom:14px">
          <div>
            <label class="ctrl-label" for="voter-nickname-input">目前身分顯示暱稱</label>
            <input id="voter-nickname-input" class="sync-input" type="text" maxlength="20" placeholder="例如：主駕虎尾 / 女友嘉義 / 小明" />
          </div>
          <div style="display:flex;align-items:flex-end;gap:8px;flex-wrap:wrap">
            <button type="button" id="manual-sync-btn" class="action-btn primary">↻ 立即雲端同步</button>
            <button type="button" id="reset-active-voter-btn" class="action-btn danger">↺ 清空目前身分投票</button>
          </div>
        </div>

        <div id="vote-progress-box" class="vote-progress-box">
          <div class="vote-progress-head">
            <span id="vote-progress-text">核心 4 題進度：0 / 4 題（約 1 分鐘完成）</span>
            <button type="button" class="mini-btn" id="vote-done-jump-btn" data-jump-tab="consensus" hidden>👀 查看大家共識排行 →</button>
          </div>
          <div class="consensus-bar"><div class="consensus-fill" id="vote-progress-fill" style="width:0%"></div></div>
        </div>

        <form id="vote-form">
          {"".join(core_vote_blocks)}
          <details class="vote-optional-details" id="vote-optional-details">
            <summary>
              <span>🍽️ 進階偏好與飲食忌口（選填：必吃美食／過敏忌口／雨天備案）</span>
              <span id="vote-opt-badge" class="opt-pill">選填</span>
            </summary>
            <div class="vote-optional-body">
              {"".join(opt_vote_blocks)}
            </div>
          </details>
        </form>

        <details id="sync-advanced-details" style="margin-top:16px;padding:10px 12px;background:var(--surface-alt);border-radius:10px">
          <summary>⚙️ 進階雲端同步設定（預設已連線房間 {room}）</summary>
          <div class="grid-2" style="margin-top:10px">
            <div>
              <label class="ctrl-label" for="sync-endpoint-input">Apps Script Web App 網址</label>
              <input id="sync-endpoint-input" class="sync-input" type="url" value="{endpoint}" />
            </div>
            <div>
              <label class="ctrl-label" for="sync-room-input">房間代碼（2–40 碼）</label>
              <input id="sync-room-input" class="sync-input" type="text" maxlength="40" value="{room}" />
            </div>
          </div>
          <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap">
            <button type="button" id="apply-sync-cfg-btn" class="action-btn primary">套用並同步</button>
            <button type="button" id="offline-sync-btn" class="action-btn">切換為單機離線</button>
          </div>
        </details>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">勾選後已自動即時儲存，來看看大家的交集排行：</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="consensus">📊 下一步：看大家即時共識排行 →</button>
        </div>
      </div>
    </section>

    <!-- PANEL 4: CONSENSUS, BOOKING TIMELINE, ICS & CHECKLIST -->
    <section id="panel-consensus" class="panel" role="tabpanel" aria-labelledby="tab-consensus" hidden>
      <article class="card">
        <h2>大家選了什麼？即時共識＆共同交集排行榜</h2>
        <div id="consensus-diet-alert" class="alert-box" hidden></div>
        <div id="consensus-voters-summary" class="grid-3" style="margin-bottom:14px"></div>
        <div id="consensus-leaderboard"></div>
      </article>

      <article class="card">
        <h2>傳給旅伴一起填＆離線 QR Code</h2>
        <p class="section-desc">複製共用網址或指定某位成員的專屬連結貼到 LINE 群組，掃描 QR 也可直接進入同一房間。</p>
        <div class="seg-row" id="share-actions-row">
          <button type="button" id="copy-room-url-btn" class="action-btn primary">🔗 複製共用投票網址</button>
          <button type="button" id="copy-voter-url-btn" class="action-btn">👤 複製目前成員直連</button>
          <button type="button" id="copy-relay-url-btn" class="action-btn">📦 複製離線快照網址</button>
        </div>
        <div id="copy-feedback" style="font-size:13px;color:var(--teal);margin-top:6px;min-height:20px"></div>
        <div class="qr-wrap" id="qr-container"></div>
      </article>

      <article class="card" id="phased-booking-card">
        <h2>分階段搶訂提醒與行事曆匯出（.ics）</h2>
        <p class="section-desc">以基準日 <code>2026/12/15</code> 推算：1 月梯次（A / C）<strong>已開放訂位</strong>；2 月年後梯次（B：`02/15–02/18`）將於 <strong>2026/12/17–12/20 每日 08:00</strong> 開搶！</p>
        <ol style="padding-left:20px;margin:0 0 14px;font-size:14.5px">
          <li><strong>T0（即日起～12/20）</strong>：鎖定人數、天數與梯次 → 立刻搶訂立榮 <strong>嘉義 CYI ⇄ 馬公 MZG</strong>（每日僅 1 班 70 座，若售罄切換台中 RMQ / 高雄 KHH）。</li>
          <li><strong>T1（訂完機票當天）</strong>：下訂 4–6 人旅宿／包棟（確認<strong>暖氣與天候取消條款</strong>）＋ 預訂馬公機場汽車（9 人座數量稀少優先訂）。</li>
          <li><strong>T2（出發前 2–3 週）</strong>：LINE 預約阿華漁村（<code>@733bhsme</code>）、來福海鮮或鮮食堂；備註全熟／不吃牛需求。</li>
          <li><strong>T3（出發前 72 小時）</strong>：核對中央氣象署風力預報與澎管處奎壁山公告；提醒全員攜帶<strong>身分證正本＆防風連帽外套</strong>。</li>
        </ol>
        <div class="seg-row">
          <button type="button" id="download-dynamic-ics-btn" class="action-btn primary">📅 下載目前試算梯次 .ics 行事曆</button>
          <a class="action-btn" href="penghu-2027-3d2n.ics" download>⬇ 3天2夜範本 .ics</a>
          <a class="action-btn" href="penghu-2027-4d3n.ics" download>⬇ 4天3夜範本 .ics</a>
        </div>
      </article>

      <article class="card">
        <h2>冬日澎湖防風打包＆行前共用檢查清單（跨手機同步）</h2>
        <p class="section-desc">勾選後自動同步至房間 <code>{room}</code>，出發前誰帶了什麼一目了然。（重要備註：請備妥耳塞＋眼罩防海風聲與機上小憩。）</p>
        <div id="packing-checklist-box">
          {"".join(pack_html)}
        </div>
      </article>

      <div class="panel-next-bar">
        <span class="panel-next-hint">想再確認每天路線與晴雨備案，或調整分攤人數？</span>
        <div class="panel-next-actions">
          <button type="button" class="action-btn primary" data-jump-tab="tides">🗺️ 回到互動路線地圖</button>
          <button type="button" class="action-btn" data-jump-tab="overview">📊 回試算＆旅宿</button>
        </div>
      </div>
    </section>
  </main>

  <nav class="mobile-bottom-nav" aria-label="手機快捷導覽">
    <button type="button" class="mobile-nav-btn active" data-mobile-tab="overview" aria-current="page"><span>📊</span><span>試算</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="tides"><span>🗺️</span><span>地圖</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="vote"><span>🗳️</span><span>投票</span></button>
    <button type="button" class="mobile-nav-btn" data-mobile-tab="consensus"><span>✅</span><span>共識</span></button>
  </nav>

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
    var VOTER_IDS = ['v1', 'v2', 'v3', 'v4', 'v5', 'v6'];
    var DEFAULT_NAMES = {{ v1: '成員 1', v2: '成員 2', v3: '成員 3', v4: '成員 4', v5: '成員 5', v6: '成員 6' }};
    var WEEKDAY_ZH = ['日', '一', '二', '三', '四', '五', '六'];
    var CIRCLED_NUMS = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩', '⑪', '⑫'];

    var app = {{
      activeTab: 'overview',
      activeVoter: 'v1',
      calc: {{ size: 4, duration: '3d2n', flightId: 'cyi', carId: 'c1_suv4', stayId: 'S03', windowId: 'winA' }},
      voters: {{}},
      checklist: {{}},
      trackFilter: 'top3',
      weatherMode: 'sunny',
      mapDay: 'all'
    }};

    function loadLocal() {{
      try {{
        var raw = localStorage.getItem(LOCAL_STATE_KEY);
        if (raw) {{
          var p = JSON.parse(raw);
          if (p && typeof p === 'object') {{
            if (p.calc) Object.assign(app.calc, p.calc);
            if (p.voters) app.voters = p.voters;
            if (p.checklist) app.checklist = p.checklist;
            if (p.activeVoter && VOTER_IDS.indexOf(p.activeVoter) !== -1) app.activeVoter = p.activeVoter;
          }}
        }}
      }} catch (e) {{}}
      try {{
        var qs = new URLSearchParams(location.search || '');
        var asV = qs.get('as') || qs.get('voter');
        if (asV && VOTER_IDS.indexOf(asV) !== -1) app.activeVoter = asV;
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
          activeVoter: app.activeVoter, calc: app.calc, voters: app.voters, checklist: app.checklist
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
          pill.textContent = '已同步 ' + st.room + (t ? '（' + t + '）' : '');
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
      if (!app.voters[vid]) app.voters[vid] = {{ votes: {{}}, multiPicks: {{}}, nickname: DEFAULT_NAMES[vid], updatedAt: 0 }};
      return app.voters[vid];
    }}

    function renderVoterBar() {{
      var bar = document.getElementById('voter-selector-bar');
      bar.innerHTML = VOTER_IDS.map(function (vid) {{
        var v = app.voters[vid];
        var label = (v && v.nickname) ? v.nickname : DEFAULT_NAMES[vid];
        var count = v ? (Object.keys(v.votes || {{}}).length + Object.keys(v.multiPicks || {{}}).filter(function (k) {{ return (v.multiPicks[k] || []).length > 0; }}).length) : 0;
        return '<button type="button" class="voter-pill' + (vid === app.activeVoter ? ' active' : '') + '" data-voter="' + vid + '">' +
          label + (count > 0 ? ' ✓' : '') + '</button>';
      }}).join('');
      var cur = ensureVoter(app.activeVoter);
      document.getElementById('voter-nickname-input').value = cur.nickname || DEFAULT_NAMES[app.activeVoter];
    }}

    function updateVoteProgress(v) {{
      var coreCount = 0;
      if (v.votes && v.votes.q_party) coreCount += 1;
      if (v.votes && v.votes.q_duration) coreCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.window) && v.multiPicks.window.length > 0) coreCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.stay) && v.multiPicks.stay.length > 0) coreCount += 1;
      var optCount = 0;
      if (v.multiPicks && Array.isArray(v.multiPicks.food) && v.multiPicks.food.length > 0) optCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.diet) && v.multiPicks.diet.length > 0) optCount += 1;
      if (v.multiPicks && Array.isArray(v.multiPicks.backup) && v.multiPicks.backup.length > 0) optCount += 1;
      var pct = Math.round((coreCount / 4) * 100);
      var txtEl = document.getElementById('vote-progress-text');
      var fillEl = document.getElementById('vote-progress-fill');
      var jumpEl = document.getElementById('vote-done-jump-btn');
      var optBadge = document.getElementById('vote-opt-badge');
      if (txtEl) {{
        txtEl.textContent = coreCount === 4
          ? '✅ 核心 4 題已完成（4 / 4）！可繼續選填下方偏好或直接看共識'
          : '核心 4 題進度：' + coreCount + ' / 4 題（約 1 分鐘完成）';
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

    function renderVoteForm() {{
      renderVoterBar();
      var v = ensureVoter(app.activeVoter);
      document.querySelectorAll('#vote-form input[data-qid]').forEach(function (inp) {{
        var qid = inp.getAttribute('data-qid');
        var mode = inp.getAttribute('data-mode');
        var mkey = inp.getAttribute('data-mkey');
        if (mode === 'single') inp.checked = (v.votes && v.votes[qid] === inp.value);
        else {{
          var arr = (v.multiPicks && v.multiPicks[mkey]) ? v.multiPicks[mkey] : [];
          inp.checked = arr.indexOf(inp.value) !== -1;
        }}
      }});
      updateVoteProgress(v);
    }}

    function renderConsensus() {{
      var activeList = VOTER_IDS.filter(function (vid) {{
        var v = app.voters[vid];
        if (!v) return false;
        var hasSingle = v.votes && Object.keys(v.votes).length > 0;
        var hasMulti = v.multiPicks && Object.keys(v.multiPicks).some(function (k) {{ return (v.multiPicks[k] || []).length > 0; }});
        return hasSingle || hasMulti;
      }});

      var sumEl = document.getElementById('consensus-voters-summary');
      if (!activeList.length) {{
        sumEl.innerHTML = '<div class="alert-box" style="grid-column:1/-1">尚無成員提交投票，請先到「3. 我要投票」勾選你的選項。</div>';
        document.getElementById('consensus-leaderboard').innerHTML = '';
        document.getElementById('consensus-diet-alert').hidden = true;
        return;
      }}

      function optLabel(qid, oid) {{
        var q = DATA.voteQuestions.find(function (x) {{ return x.id === qid; }});
        var o = q && q.options.find(function (x) {{ return x.id === oid; }});
        return o ? o.label.split('（')[0].split('｜')[0] : oid;
      }}

      sumEl.innerHTML = activeList.map(function (vid) {{
        var v = app.voters[vid];
        var name = v.nickname || DEFAULT_NAMES[vid];
        var wins = (v.multiPicks && v.multiPicks.window && v.multiPicks.window.length)
          ? v.multiPicks.window.map(function (wid) {{ return optLabel('q_window', wid); }}).join('、')
          : '未選梯次';
        var pTxt = (v.votes && v.votes.q_party) ? optLabel('q_party', v.votes.q_party) : '未選';
        var dTxt = (v.votes && v.votes.q_duration) ? optLabel('q_duration', v.votes.q_duration) : '未選';
        return '<div class="stay-card"><strong>' + name + '</strong><small>人數偏好：' + pTxt +
          '<br>天數：' + dTxt + '<br>可配合梯次：' + wins + '</small></div>';
      }}).join('');

      // Check dietary warnings across all voters
      var dietAlerts = [];
      activeList.forEach(function (vid) {{
        var v = app.voters[vid], name = v.nickname || DEFAULT_NAMES[vid];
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

      var lbHtml = [];
      DATA.voteQuestions.forEach(function (q) {{
        if (q.id === 'q_dietary') return;
        var counts = {{}};
        q.options.forEach(function (o) {{ counts[o.id] = 0; }});
        activeList.forEach(function (vid) {{
          var v = app.voters[vid];
          if (q.mode === 'single') {{
            var picked = v.votes && v.votes[q.id];
            if (picked && counts.hasOwnProperty(picked)) counts[picked] += 1;
          }} else {{
            var arr = (v.multiPicks && v.multiPicks[q.multiKey]) || [];
            arr.forEach(function (oid) {{ if (counts.hasOwnProperty(oid)) counts[oid] += 1; }});
          }}
        }});
        var ranked = q.options.slice().sort(function (a, b) {{ return counts[b.id] - counts[a.id]; }}).slice(0, 3);
        lbHtml.push('<div style="margin-bottom:14px"><strong>' + q.title + '</strong>' +
          ranked.map(function (o) {{
            var c = counts[o.id], pct = Math.round((c / activeList.length) * 100);
            return '<div style="margin-top:6px"><div style="display:flex;justify-content:space-between;font-size:13.5px"><span>' + o.label + '</span><strong>' + c + '/' + activeList.length + ' 票</strong></div>' +
              '<div class="consensus-bar"><div class="consensus-fill" style="width:' + pct + '%"></div></div></div>';
          }}).join('') + '</div>');
      }});
      document.getElementById('consensus-leaderboard').innerHTML = lbHtml.join('');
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

    function switchTab(tabId, scrollTargetId) {{
      app.activeTab = tabId;
      document.querySelectorAll('.tab-btn').forEach(function (b) {{
        b.setAttribute('aria-selected', String(b.getAttribute('data-tab') === tabId));
      }});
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

    function copyText(txt, msg) {{
      var fb = document.getElementById('copy-feedback');
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(txt).then(function () {{ fb.textContent = msg; }}).catch(function () {{ fb.textContent = txt; }});
      }} else {{ fb.textContent = msg + '：' + txt; }}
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
        switchTab(t, target ? target : null);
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
    document.getElementById('voter-selector-bar').addEventListener('click', function (e) {{
      var btn = e.target.closest('[data-voter]');
      if (!btn) return;
      app.activeVoter = btn.getAttribute('data-voter');
      saveLocal(); renderVoteForm();
    }});
    document.getElementById('voter-nickname-input').addEventListener('input', function (e) {{
      var v = ensureVoter(app.activeVoter);
      v.nickname = e.target.value.trim().slice(0, 20) || DEFAULT_NAMES[app.activeVoter];
      v.updatedAt = Date.now();
      saveLocal(); renderVoterBar(); renderConsensus(); updateVoteProgress(v);
      syncMgr.schedulePush(app.activeVoter, v);
    }});
    document.getElementById('vote-form').addEventListener('change', function (e) {{
      var inp = e.target;
      if (!inp || !inp.getAttribute('data-qid')) return;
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
    document.getElementById('reset-active-voter-btn').addEventListener('click', function () {{
      var cur = ensureVoter(app.activeVoter);
      var name = cur.nickname || DEFAULT_NAMES[app.activeVoter];
      if (!window.confirm('確定要清空「' + name + '」的所有投票選擇嗎？（不會影響其他成員）')) return;
      app.voters[app.activeVoter] = {{ votes: {{}}, multiPicks: {{}}, nickname: name, updatedAt: Date.now() }};
      saveLocal(); renderVoteForm(); renderConsensus();
      syncMgr.schedulePush(app.activeVoter, app.voters[app.activeVoter]);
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
    document.getElementById('copy-room-url-btn').addEventListener('click', function () {{
      var base = location.href.split('?')[0].split('#')[0];
      var p = syncMgr.buildSyncParams();
      copyText(base + (p ? '?' + p : ''), '✅ 已複製共用同步網址，可直接貼到群組');
    }});
    document.getElementById('copy-voter-url-btn').addEventListener('click', function () {{
      var base = location.href.split('?')[0].split('#')[0];
      var p = syncMgr.buildSyncParams();
      var url = base + '?as=' + encodeURIComponent(app.activeVoter) + (p ? '&' + p : '');
      copyText(url, '✅ 已複製「' + (ensureVoter(app.activeVoter).nickname || app.activeVoter) + '」專屬網址');
    }});
    document.getElementById('copy-relay-url-btn').addEventListener('click', function () {{
      var base = location.href.split('?')[0].split('#')[0];
      var encoded = btoa(unescape(encodeURIComponent(JSON.stringify({{ voters: app.voters }}))));
      copyText(base + '?snap=' + encodeURIComponent(encoded), '✅ 已複製離線快照接力網址');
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
  }})();</script>
</body>
</html>
"""


def main() -> int:
    repo_dir = Path(__file__).resolve().parent.parent
    default_canonical = repo_dir.parent / "preplan-draft" / "00-budget-canonical.json"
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
    route_data = json.loads(route_path.read_text(encoding="utf-8"))
    (repo_dir / "index.html").write_text(render_html(canonical, route_data), encoding="utf-8")
    (repo_dir / "penghu-2027-3d2n.ics").write_text(build_static_ics(canonical, "3d2n"), encoding="utf-8")
    (repo_dir / "penghu-2027-4d3n.ics").write_text(build_static_ics(canonical, "4d3n"), encoding="utf-8")
    generate_images(repo_dir, canonical)

    print("BUILD_OK:", repo_dir / "index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
