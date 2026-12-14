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
    draw.text((72, 258), "3天2夜 vs 4天3夜｜互動試算 × 奎壁山潮汐 × 雲端投票", font=f_sub, fill="#FDE68A")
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


def render_html(canonical: dict[str, Any]) -> str:
    meta = canonical["meta"]
    site_url = html.escape(meta["siteUrl"])
    endpoint = html.escape(meta["appsScriptEndpoint"])
    room = html.escape(meta["defaultRoom"])
    canonical_json = json.dumps(canonical, ensure_ascii=False).replace("</", "<\\/")

    # Pre-render static fallback stay list & vote form HTML so even no-JS readers see complete content
    stays_static_cards = []
    for s in canonical["stays"]:
        elev = "有電梯" if s["elevator"] else "無電梯"
        p4 = round(s["nightlyTotalBySize"]["4"] / 4)
        p5 = round(s["nightlyTotalBySize"]["5"] / 5)
        p6 = round(s["nightlyTotalBySize"]["6"] / 6)
        stays_static_cards.append(
            f'<article class="stay-card" data-track="{html.escape(s["track"])}" data-stay-id="{html.escape(s["id"])}">'
            f'<div class="stay-head"><span class="badge badge-track">{html.escape(s["trackLabel"])}</span>'
            f'<span class="badge badge-tier">{html.escape(s["tier"])}</span></div>'
            f'<h3>{html.escape(s["name"])}</h3>'
            f'<p class="stay-meta">{html.escape(s["heating"])} ・ {elev} ・ {html.escape(s["parking"])}</p>'
            f'<p class="stay-price tabular">4人 <strong>NT${p4:,}</strong> / 5人 <strong>NT${p5:,}</strong> / 6人 <strong>NT${p6:,}</strong> <small>人/晚</small></p>'
            f'<p class="stay-note">{html.escape(s["note"])}</p>'
            f'<div class="stay-links">'
            f'<a href="{html.escape(s["mapsUrl"])}" target="_blank" rel="noopener">地圖</a>'
            f'<a href="tel:{html.escape(s["phone"])}">電話 {html.escape(s["phone"])}</a>'
            f'<button type="button" class="btn-pick-stay" data-pick-stay="{html.escape(s["id"])}">套用至試算器</button>'
            f'</div></article>'
        )

    vote_blocks = []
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
        vote_blocks.append(
            f'<fieldset class="vote-q" data-qid="{q_id}">'
            f'<legend>{html.escape(q["title"])}</legend>'
            f'<div class="vote-opts">{"".join(opts_html)}</div>'
            f'</fieldset>'
        )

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
    @media (max-width: 640px) {{
      .card {{ padding: 14px; }}
      .budget-big {{ font-size: 1.65rem; }}
      .tide-table, .budget-table {{ font-size: 13px; }}
      .tab-bar {{ display: grid; grid-template-columns: 1fr 1fr; width: 100%; overflow: visible; }}
      .tab-btn {{ text-align: center; padding: 8px 6px; font-size: 13px; }}
    }}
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
      <p class="hero-sub">單一真實資料表驅動：即時切換 4 / 5 / 6 人車宿分攤、對齊 2027 年 1–2 月奎壁山摩西分海官方潮汐與週一～週日餐廳公休，6 位旅伴在各自手機勾選即自動同步至房間 <code>{room}</code>。</p>
    </div>
  </header>

  <nav class="sticky-nav" aria-label="主導覽">
    <div class="nav-inner">
      <div class="tab-bar" role="tablist">
        <button class="tab-btn" role="tab" id="tab-overview" aria-selected="true" aria-controls="panel-overview" data-tab="overview">1. 企劃與試算</button>
        <button class="tab-btn" role="tab" id="tab-tides" aria-selected="false" aria-controls="panel-tides" data-tab="tides">2. 潮汐・公休・行程</button>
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
        <strong>冬季澎湖規劃紅線已鎖定：</strong>① 每年 10 月中～3 月底<strong>嘉義布袋港客輪全面停航</strong>，全案採<strong>嘉義機場（CYI）立榮航空直飛（16:25 去 / 15:10 回）</strong>，台中（RMQ）/ 高雄（KHH）作 4–6 人餘位備援；② 避開 <code>02/03–02/11</code> 春節管制期並錯開屏東海生館候選梯次；③ 寒假東北季風強（體感 10–13°C），島內一律<strong>租汽車</strong>保暖。
      </div>

      <article class="card">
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

        <table class="budget-table tabular">
          <thead><tr><th>費用項目</th><th>明細說明</th><th style="text-align:right">每人金額</th></tr></thead>
          <tbody id="calc-breakdown-body"></tbody>
        </table>
      </article>

      <article class="card">
        <h2>三大住宿賽道實查總覽（11 家冬季實營）</h2>
        <p class="section-desc">所有旅宿皆已排除冬季停業店家；5–6 人推薦特別留意「好漫行旅包棟」客廳防風聚會或市區大金暖氣電梯旅宿。</p>
        <div class="seg-row" id="stay-track-filters" style="margin-bottom:14px">
          <button type="button" class="filter-btn active" data-track-filter="all">全部 11 家</button>
          <button type="button" class="filter-btn" data-track-filter="city">賽道 1｜馬公市區</button>
          <button type="button" class="filter-btn" data-track-filter="south">賽道 2｜山水南環＆包棟</button>
          <button type="button" class="filter-btn" data-track-filter="north">賽道 3｜湖西白沙西嶼</button>
        </div>
        <div class="grid-3" id="stays-grid">
          {"".join(stays_static_cards)}
        </div>
      </article>
    </section>

    <!-- PANEL 2: TIDES, CLOSURES & ITINERARY -->
    <section id="panel-tides" class="panel" role="tabpanel" aria-labelledby="tab-tides" hidden>
      <article class="card">
        <h2>梯次連動｜奎壁山官方潮汐 × 餐廳週休引擎</h2>
        <p class="section-desc">點選任一候選梯次與天數，立即對齊澎管處 116 年 1–2 月官方潮汐表與週一～週日公休警戒。</p>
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
        <div id="tide-window-summary" class="alert-box"></div>
        <div style="overflow-x:auto">
          <table class="tide-table tabular">
            <thead><tr><th>日期</th><th>滿潮</th><th>乾潮</th><th>官方安全通行時段</th><th>CYI 行程建議</th></tr></thead>
            <tbody id="tide-table-body"></tbody>
          </table>
        </div>
      </article>

      <article class="card">
        <h2 id="itinerary-title">動態慢旅時間軸（依所選梯次潮汐自動編排）</h2>
        <div id="itinerary-body"></div>
      </article>

      <article class="card">
        <h2>澎湖冬季實營美食、咖啡與強風備案（即時公休偵測）</h2>
        <div class="alert-box alert-danger">
          <strong>冬季停業排雷：</strong>① <strong>玉冠嫩仙草</strong>（11–2 月冬休放寒假）已排除，改排冬季有開的<strong>紫玉仙草</strong>；② <strong>澎湖龜雞蛋糕</strong>停業不納入；③ 西嶼<strong>清心飲食店</strong>冬季週一～五無晚餐（僅開午餐 11:00–14:00），且僅收現金。
        </div>
        <div id="spots-closure-list"></div>
      </article>
    </section>

    <!-- PANEL 3: MULTI-VOTER VOTE -->
    <section id="panel-vote" class="panel" role="tabpanel" aria-labelledby="tab-vote" hidden>
      <article class="card">
        <h2>跨手機雲端即時投票（支援最多 6 位旅伴）</h2>
        <p class="section-desc">已內建自動同步（預設房間 <code>{room}</code>），每位旅伴點選自己的席次後勾選，系統每 10 秒及切回頁面自動與雲端合併。</p>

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

        <details id="sync-advanced-details" style="margin-bottom:14px;padding:10px 12px;background:var(--surface-alt);border-radius:10px">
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

        <form id="vote-form">
          {"".join(vote_blocks)}
        </form>
      </article>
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
    </section>
  </main>

  <script id="canonical-data" type="application/json">{canonical_json}</script>
  <script>{QR_JS_BLOCK}</script>
  <script>{SYNC_JS_BLOCK}</script>
  <script>(function () {{
    'use strict';
    document.documentElement.classList.add('js-ready');
    var DATA = JSON.parse(document.getElementById('canonical-data').textContent);
    var DEFAULT_ENDPOINT = DATA.meta.appsScriptEndpoint;
    var DEFAULT_ROOM = DATA.meta.defaultRoom || 'penghu2027';
    var LOCAL_STATE_KEY = 'penghu_2027_app_state_v1';
    var VOTER_IDS = ['v1', 'v2', 'v3', 'v4', 'v5', 'v6'];
    var DEFAULT_NAMES = {{ v1: '成員 1', v2: '成員 2', v3: '成員 3', v4: '成員 4', v5: '成員 5', v6: '成員 6' }};
    var WEEKDAY_ZH = ['日', '一', '二', '三', '四', '五', '六'];

    var app = {{
      activeTab: 'overview',
      activeVoter: 'v1',
      calc: {{ size: 4, duration: '3d2n', flightId: 'cyi', carId: 'c1_suv4', stayId: 'S03', windowId: 'winA' }},
      voters: {{}},
      checklist: {{}},
      trackFilter: 'all'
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
        o.value = c.id; o.textContent = c.shortLabel + '（' + fmtNtd(c.dailyRate) + '/日）';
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

      var warnBox = document.getElementById('calc-car-warning');
      if (car.fitSizes.indexOf(sz) === -1) {{
        warnBox.hidden = false;
        warnBox.textContent = sz >= 5
          ? '⚠️ 5–6 人同行無法擠進 1 台 5 人座車（且 7 人座 Sienta 滿載無行李箱空間），請切換為「1 台 9 人座商旅」或「2 台 5 人座雙車」。'
          : '💡 目前為 4 人團，建議選「1 台 5 人座 SUV」每人車資最省（9 人座或雙車費用較高）。';
      }} else {{
        warnBox.hidden = true;
      }}

      var nights = dur === '3d2n' ? 2 : 3;
      var calDays = dur === '3d2n' ? 3 : 4;
      var carDays = flight.carDaysByDuration[dur];
      var flightPer = flight.roundTripFare;
      var mainlandTotal = car.mainlandCars * (calDays * flight.mainlandParkingPerCarPerDay + flight.mainlandFuelPerCar);
      var mainlandPer = mainlandTotal / sz;
      var phCarTotal = carDays * car.dailyRate + (car.fuelByCarDays[String(carDays)] || 500);
      var phCarPer = phCarTotal / sz;
      var stayTotal = stay.nightlyTotalBySize[String(sz)] * nights;
      var stayPer = stayTotal / sz;
      var diningPer = DATA.meta.diningTotalByDuration[dur];
      var totalPer = Math.round(flightPer + mainlandPer + phCarPer + stayPer + diningPer);
      var groupTotal = totalPer * sz;

      document.getElementById('calc-summary-tag').textContent =
        sz + ' 人團 × ' + (dur === '3d2n' ? '3天2夜（' + nights + '晚）' : '4天3夜（' + nights + '晚）') + ' × ' + flight.shortLabel;
      document.getElementById('calc-per-person').innerHTML =
        fmtNtd(totalPer) + ' <span style="font-size:1rem;font-weight:600">/ 人</span>';
      document.getElementById('calc-group-total').textContent = fmtNtd(groupTotal);

      var rows = [
        ['機票來回（' + flight.shortLabel + '）', flight.outbound + ' / ' + flight.inbound, fmtNtd(flightPer)],
        ['台灣本島車資＋機場停車', car.mainlandCars + ' 車共 ' + calDays + ' 日停車＋虎尾嘉義油資 ' + fmtNtd(mainlandTotal), fmtNtd(Math.round(mainlandPer))],
        ['澎湖租汽車＋油資', car.shortLabel + '（計 ' + carDays + ' 日）合計 ' + fmtNtd(phCarTotal), fmtNtd(Math.round(phCarPer))],
        ['住宿（' + stay.name + '）', stay.roomConfigBySize[String(sz)] + ' × ' + nights + ' 晚 = ' + fmtNtd(stayTotal), fmtNtd(Math.round(stayPer))],
        ['澎湖餐飲咖啡＆小吃抓估', dur === '3d2n' ? '3天2夜美食＋咖啡抓估' : '4天3夜美食＋咖啡抓估', fmtNtd(diningPer)]
      ];
      document.getElementById('calc-breakdown-body').innerHTML = rows.map(function (r) {{
        return '<tr><td><strong>' + r[0] + '</strong></td><td style="color:var(--ink-muted)">' + r[1] + '</td><td>' + r[2] + '</td></tr>';
      }}).join('');

      document.querySelectorAll('.stay-card').forEach(function (el) {{
        var sid = el.getAttribute('data-stay-id');
        var tr = el.getAttribute('data-track');
        el.classList.toggle('selected', sid === stay.id);
        el.style.display = (app.trackFilter === 'all' || app.trackFilter === tr) ? '' : 'none';
      }});
      document.querySelectorAll('[data-track-filter]').forEach(function (b) {{
        b.classList.toggle('active', b.getAttribute('data-track-filter') === app.trackFilter);
      }});
    }}

    function renderTidesAndClosures() {{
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
        '<span style="color:var(--ink-muted)">海生館撞期檢核：' + w.kentingConflict + '</span>';

      var tBody = document.getElementById('tide-table-body');
      tBody.innerHTML = dates.map(function (dIso, idx) {{
        var t = DATA.tides[dIso];
        var isPrime = (idx === 1 || (dur === '4d3n' && idx === 2));
        return '<tr class="' + (isPrime ? 'tide-row-prime' : '') + '">' +
          '<td>' + dIso + '（' + t.weekdayZh + '）<br><small style="color:var(--ink-muted)">農曆 ' + t.lunar + '</small></td>' +
          '<td>' + t.high + '</td><td>' + t.low + '</td>' +
          '<td><strong>' + t.openWindow + '</strong></td><td>' + t.cyiNote + '</td></tr>';
      }}).join('');

      var itTitle = document.getElementById('itinerary-title');
      var itBody = document.getElementById('itinerary-body');
      itTitle.textContent = (dur === '3d2n' ? '3 天 2 夜' : '4 天 3 夜') + ' 慢旅時間軸（' + (w.kuibishanPeriod === 'morning' ? '上午場分海動線' : '下午場分海動線') + '）';

      var daysHtml = [];
      daysHtml.push('<div class="timeline-day"><h3>Day 1（' + dates[0] + ' 週' + DATA.tides[dates[0]].weekdayZh + '）｜虎尾→嘉義→飛抵馬公＆晚餐</h3>' +
        '<p>15:00 虎尾/嘉義出發赴 CYI → 16:25 立榮 B7-8661 起飛 → 17:00 抵馬公取汽車 → 旅宿 Check-in → 市區晚餐（阿華漁村/鮮食堂/來福海鮮或包棟聚會）＋ 紫玉仙草／劉正港檸檬汁。</p></div>');

      if (dur === '3d2n') {{
        var d2Tide = DATA.tides[dates[1]].openWindow;
        if (w.kuibishanPeriod === 'morning') {{
          daysHtml.push('<div class="timeline-day"><h3>Day 2（' + dates[1] + ' 週' + DATA.tides[dates[1]].weekdayZh + '）｜奎壁山早場分海 → 林投咖啡 → 北環西嶼</h3>' +
            '<p>08:00 文康早餐 → <strong>奎壁山摩西分海（官方開放 ' + d2Tide + '）</strong> → 及林春咖啡館（避風林海景）→ 中午跨海赴美東芳或西嶼清心飲食店 → 下午二崁杏仁茶＋大菓葉柱狀玄武岩＋跨海大橋 → 晚間回馬公海鮮餐。</p></div>');
        }} else {{
          daysHtml.push('<div class="timeline-day"><h3>Day 2（' + dates[1] + ' 週' + DATA.tides[dates[1]].weekdayZh + '）｜北環西嶼慢遊 → 奎壁山下午場分海</h3>' +
            '<p>08:00 文康早餐（北新橋牛雜湯＋鐘記燒餅）→ 跨海大橋／二崁杏仁茶／大菓葉玄武岩 → 午餐清心飲食店或美東芳 → <strong>奎壁山摩西分海（官方開放 ' + d2Tide + '）</strong> → 及林春咖啡館避風熱飲 → 晚間市區蒸鍋／合菜。</p></div>');
        }}
      }} else {{
        daysHtml.push('<div class="timeline-day"><h3>Day 2（' + dates[1] + ' 週' + DATA.tides[dates[1]].weekdayZh + '）｜北環＋西嶼深度慢遊</h3>' +
          '<p>08:30 文康早餐 → 澎湖水族館（室內避風看餵食秀）→ 美東芳牛肉麵或清心飲食店（11:00–14:00）→ 二崁聚落喝熱杏仁茶 → 大菓葉柱狀玄武岩 → 漁翁島燈塔／外垵三仙塔夕陽 → 回馬公晚餐。</p></div>');
        daysHtml.push('<div class="timeline-day"><h3>Day 3（' + dates[2] + ' 週' + DATA.tides[dates[2]].weekdayZh + '）｜奎壁山摩西分海 → 及林春 → 南環沙灘放空</h3>' +
          '<p>睡到自然醒 → <strong>奎壁山摩西分海（官方開放 ' + DATA.tides[dates[2]].openWindow + '）</strong> → 及林春咖啡館 → 南環隘門沙灘＋山水沙灘＋風櫃洞 → 回包棟／海景房放空看海。</p></div>');
      }}
      var lastD = dates[dates.length - 1];
      daysHtml.push('<div class="timeline-day"><h3>Day ' + dates.length + '（' + lastD + ' 週' + DATA.tides[lastD].weekdayZh + '）｜市區老街古蹟 → 採買伴手禮 → 15:10 返嘉義</h3>' +
        '<p>08:30 早餐 → 篤行十村（沿菊書店）＋中央老街／天后宮（或 4D3N 進澎湖生活博物館）→ 午餐馬路益燒肉飯／阿豹香腸攤 → 14:00 機場還車 → 15:10 立榮 B7-8662 返抵嘉義。</p></div>');
      itBody.innerHTML = daysHtml.join('');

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

    function switchTab(tabId) {{
      app.activeTab = tabId;
      document.querySelectorAll('.tab-btn').forEach(function (b) {{
        b.setAttribute('aria-selected', String(b.getAttribute('data-tab') === tabId));
      }});
      document.querySelectorAll('.panel').forEach(function (p) {{
        p.hidden = (p.id !== 'panel-' + tabId);
      }});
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
      saveLocal(); renderVoterBar(); renderConsensus();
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
      saveLocal(); renderVoterBar(); renderConsensus();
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

    parser = argparse.ArgumentParser(description="Build Penghu 2027 static site from canonical JSON")
    parser.add_argument("--canonical", default=str(default_canonical), help="Path to 00-budget-canonical.json")
    args = parser.parse_args()

    canonical_path = Path(args.canonical).resolve()
    if not canonical_path.is_file():
        print(f"ERROR: Canonical JSON not found: {canonical_path}", file=sys.stderr)
        return 1

    canonical = json.loads(canonical_path.read_text(encoding="utf-8"))
    (repo_dir / "index.html").write_text(render_html(canonical), encoding="utf-8")
    (repo_dir / "penghu-2027-3d2n.ics").write_text(build_static_ics(canonical, "3d2n"), encoding="utf-8")
    (repo_dir / "penghu-2027-4d3n.ics").write_text(build_static_ics(canonical, "4d3n"), encoding="utf-8")
    generate_images(repo_dir, canonical)

    print("BUILD_OK:", repo_dir / "index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
