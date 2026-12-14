/**
 * 2027 寒假澎湖慢旅（4–6 人團｜3D2N & 4D3N）｜雲端即時投票同步 Web App (Google Apps Script)
 *
 * 部署 3 步驟：
 * 1. 前往 https://script.google.com/ 建立新專案（或於 Google 試算表「擴充功能 -> Apps Script」開啟）。
 * 2. 將本檔全部程式碼貼入 Code.gs 並儲存。
 * 3. 點右上角「部署 -> 新增部署作業」，類型選「網頁應用程式」：
 *    - 執行身分：我
 *    - 誰可以存取：所有人
 *    預設房間代碼為 penghu2027，亦可共用既有端點搭配 ?room=penghu2027。
 */

var SHEET_TAB_NAME = 'Penghu2027Votes';
var DEFAULT_ROOM_ID = 'penghu2027';
var ROOM_ID_REGEX = /^[a-zA-Z0-9_-]{2,40}$/;
var VOTER_ID_REGEX = /^[a-zA-Z0-9_-]{1,32}$/;
var PROP_KEY_PREFIX = 'penghu_sync_room_v2_';

function doGet(e) {
  var lock = null;
  try {
    var rawRoom = (e && e.parameter && typeof e.parameter.room !== 'undefined') ? e.parameter.room : '';
    var roomRes = validateRoomId_(rawRoom);
    if (!roomRes.ok) {
      return jsonOutput_({ ok: false, error: roomRes.error });
    }
    var room = roomRes.room;

    lock = LockService.getScriptLock();
    lock.waitLock(10000);

    var state = loadRoomState_(room);
    return jsonOutput_({
      ok: true,
      room: room,
      serverTime: Date.now(),
      voters: state.voters,
      checklist: state.checklist,
      calcConfig: state.calcConfig,
      calcUpdatedAt: state.calcUpdatedAt
    });
  } catch (err) {
    return jsonOutput_({ ok: false, error: String(err && err.message ? err.message : err) });
  } finally {
    if (lock) {
      try {
        lock.releaseLock();
      } catch (ignore) {}
    }
  }
}

function doPost(e) {
  var lock = null;
  try {
    if (!e || !e.postData || typeof e.postData.contents !== 'string' || !e.postData.contents.trim()) {
      return jsonOutput_({ ok: false, error: 'Missing POST JSON body' });
    }

    var body;
    try {
      body = JSON.parse(e.postData.contents);
    } catch (parseErr) {
      return jsonOutput_({ ok: false, error: 'Invalid JSON body' });
    }

    if (!body || typeof body !== 'object' || Array.isArray(body)) {
      return jsonOutput_({ ok: false, error: 'POST payload must be a JSON object' });
    }

    var rawRoom = (typeof body.room !== 'undefined' && body.room !== null && String(body.room).trim() !== '')
      ? body.room
      : ((e.parameter && typeof e.parameter.room !== 'undefined') ? e.parameter.room : '');
    var roomRes = validateRoomId_(rawRoom);
    if (!roomRes.ok) {
      return jsonOutput_({ ok: false, error: roomRes.error });
    }
    var room = roomRes.room;

    lock = LockService.getScriptLock();
    lock.waitLock(10000);

    var state = loadRoomState_(room);
    var changed = false;

    var singleVoterId = typeof body.voterId === 'string' ? body.voterId.trim() : '';
    if (singleVoterId && VOTER_ID_REGEX.test(singleVoterId)) {
      var singleSlice = body.voter || body.voterSlice || null;
      if (!singleSlice && (body.votes || body.multiPicks || body.availWindows || typeof body.nickname === 'string')) {
        singleSlice = {
          votes: body.votes,
          multiPicks: body.multiPicks,
          availWindows: body.availWindows,
          nickname: body.nickname,
          updatedAt: body.updatedAt
        };
      }
      if (singleSlice && mergeVoterSlice_(state.voters, singleVoterId, singleSlice)) {
        changed = true;
      }
    }

    if (body.voters && typeof body.voters === 'object' && !Array.isArray(body.voters)) {
      var vKeys = Object.keys(body.voters);
      for (var i = 0; i < vKeys.length; i++) {
        var vid = String(vKeys[i]).trim();
        if (VOTER_ID_REGEX.test(vid) && body.voters[vid]) {
          if (mergeVoterSlice_(state.voters, vid, body.voters[vid])) {
            changed = true;
          }
        }
      }
    }

    if (body.checklist && typeof body.checklist === 'object' && !Array.isArray(body.checklist)) {
      if (mergeChecklist_(state.checklist, body.checklist)) {
        changed = true;
      }
    }

    if (body.calcConfig && typeof body.calcConfig === 'object' && !Array.isArray(body.calcConfig)) {
      var incCalcTs = toFiniteNumber_(body.calcUpdatedAt, 0);
      var exCalcTs = state.calcConfig ? toFiniteNumber_(state.calcUpdatedAt, 0) : -1;
      if (incCalcTs >= exCalcTs) {
        state.calcConfig = sanitizePlainObject_(body.calcConfig);
        state.calcUpdatedAt = incCalcTs;
        changed = true;
      }
    }

    if (changed) {
      saveRoomState_(room, state);
    }

    return jsonOutput_({
      ok: true,
      room: room,
      serverTime: Date.now(),
      voters: state.voters,
      checklist: state.checklist,
      calcConfig: state.calcConfig,
      calcUpdatedAt: state.calcUpdatedAt
    });
  } catch (err) {
    return jsonOutput_({ ok: false, error: String(err && err.message ? err.message : err) });
  } finally {
    if (lock) {
      try {
        lock.releaseLock();
      } catch (ignore) {}
    }
  }
}

function validateRoomId_(rawRoom) {
  if (rawRoom === null || typeof rawRoom === 'undefined') {
    return { ok: true, room: DEFAULT_ROOM_ID };
  }
  var s = String(rawRoom).trim();
  if (!s) {
    return { ok: true, room: DEFAULT_ROOM_ID };
  }
  if (!ROOM_ID_REGEX.test(s)) {
    return { ok: false, error: 'Invalid room ID (must match ^[a-zA-Z0-9_-]{2,40}$)' };
  }
  return { ok: true, room: s };
}

function mergeVoterSlice_(votersMap, voterId, rawSlice) {
  if (!rawSlice || typeof rawSlice !== 'object' || Array.isArray(rawSlice)) {
    return false;
  }
  var incoming = normalizeVoterSlice_(rawSlice);
  var existing = votersMap[voterId];
  var existingTs = existing ? toFiniteNumber_(existing.updatedAt, 0) : -1;
  if (incoming.updatedAt < existingTs) {
    return false;
  }
  votersMap[voterId] = incoming;
  return true;
}

function normalizeVoterSlice_(raw) {
  var votes = {};
  if (raw.votes && typeof raw.votes === 'object' && !Array.isArray(raw.votes)) {
    var voteKeys = Object.keys(raw.votes);
    for (var i = 0; i < voteKeys.length; i++) {
      var k = voteKeys[i];
      var val = raw.votes[k];
      if (typeof val === 'string' && val) {
        votes[k] = val;
      }
    }
  }

  var multiPicks = {};
  if (raw.multiPicks && typeof raw.multiPicks === 'object' && !Array.isArray(raw.multiPicks)) {
    var mpKeys = Object.keys(raw.multiPicks);
    for (var j = 0; j < mpKeys.length; j++) {
      var mk = mpKeys[j];
      if (Array.isArray(raw.multiPicks[mk])) {
        multiPicks[mk] = uniqueStrings_(raw.multiPicks[mk]);
      }
    }
  }

  if (Array.isArray(raw.availWindows)) {
    var legacyWin = uniqueStrings_(raw.availWindows);
    if (!Array.isArray(multiPicks.window) || multiPicks.window.length === 0) {
      multiPicks.window = legacyWin;
    } else if (legacyWin.length > 0) {
      multiPicks.window = uniqueStrings_(multiPicks.window.concat(legacyWin));
    }
  }

  var nickname = typeof raw.nickname === 'string' ? raw.nickname.trim().slice(0, 32) : '';
  var updatedAt = toFiniteNumber_(raw.updatedAt, 0);

  return {
    votes: votes,
    multiPicks: multiPicks,
    nickname: nickname,
    updatedAt: updatedAt
  };
}

function mergeChecklist_(checklistMap, incomingChecklist) {
  var updated = false;
  var keys = Object.keys(incomingChecklist);
  for (var i = 0; i < keys.length; i++) {
    var itemId = String(keys[i]).trim();
    if (!itemId) continue;
    var rawItem = incomingChecklist[keys[i]];
    var incChecked;
    var incTs;
    if (rawItem && typeof rawItem === 'object' && !Array.isArray(rawItem)) {
      incChecked = Boolean(rawItem.checked);
      incTs = toFiniteNumber_(rawItem.updatedAt, 0);
    } else {
      incChecked = Boolean(rawItem);
      incTs = 0;
    }
    var exItem = checklistMap[itemId];
    var exTs = exItem ? toFiniteNumber_(exItem.updatedAt, 0) : -1;
    if (!exItem || incTs >= exTs) {
      checklistMap[itemId] = {
        checked: incChecked,
        updatedAt: incTs
      };
      updated = true;
    }
  }
  return updated;
}

function uniqueStrings_(arr) {
  var out = [];
  var seen = {};
  for (var i = 0; i < arr.length; i++) {
    var s = String(arr[i] === null || typeof arr[i] === 'undefined' ? '' : arr[i]).trim();
    if (s && !Object.prototype.hasOwnProperty.call(seen, s)) {
      seen[s] = true;
      out.push(s);
    }
  }
  return out;
}

function sanitizePlainObject_(obj) {
  var out = {};
  var keys = Object.keys(obj);
  for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    var v = obj[k];
    if (typeof v !== 'function' && typeof v !== 'undefined') {
      out[k] = v;
    }
  }
  return out;
}

function toFiniteNumber_(val, fallback) {
  var n = Number(val);
  return (typeof val !== 'undefined' && val !== null && val !== '' && isFinite(n)) ? n : fallback;
}

function emptyRoomState_() {
  return {
    voters: {},
    checklist: {},
    calcConfig: null,
    calcUpdatedAt: 0
  };
}

function parseRoomState_(rawJson) {
  if (!rawJson || typeof rawJson !== 'string') {
    return emptyRoomState_();
  }
  try {
    var parsed = JSON.parse(rawJson);
    if (!parsed || typeof parsed !== 'object') {
      return emptyRoomState_();
    }
    var voters = {};
    if (parsed.voters && typeof parsed.voters === 'object' && !Array.isArray(parsed.voters)) {
      var vKeys = Object.keys(parsed.voters);
      for (var i = 0; i < vKeys.length; i++) {
        var vid = vKeys[i];
        if (parsed.voters[vid] && typeof parsed.voters[vid] === 'object') {
          voters[vid] = normalizeVoterSlice_(parsed.voters[vid]);
        }
      }
    }
    var checklist = {};
    if (parsed.checklist && typeof parsed.checklist === 'object' && !Array.isArray(parsed.checklist)) {
      mergeChecklist_(checklist, parsed.checklist);
    }
    var calcConfig = (parsed.calcConfig && typeof parsed.calcConfig === 'object' && !Array.isArray(parsed.calcConfig))
      ? parsed.calcConfig
      : null;
    var calcUpdatedAt = toFiniteNumber_(parsed.calcUpdatedAt, 0);
    return {
      voters: voters,
      checklist: checklist,
      calcConfig: calcConfig,
      calcUpdatedAt: calcUpdatedAt
    };
  } catch (e) {
    return emptyRoomState_();
  }
}

function getTargetSheet_() {
  try {
    if (typeof SpreadsheetApp !== 'undefined' && SpreadsheetApp && typeof SpreadsheetApp.getActiveSpreadsheet === 'function') {
      var ss = SpreadsheetApp.getActiveSpreadsheet();
      if (ss) {
        var sheet = ss.getSheetByName(SHEET_TAB_NAME);
        if (!sheet) {
          sheet = ss.insertSheet(SHEET_TAB_NAME);
        }
        if (sheet.getLastRow() === 0) {
          sheet.appendRow(['room', 'payload_json', 'updated_at']);
        }
        return sheet;
      }
    }
  } catch (ignore) {}
  return null;
}

function loadRoomState_(room) {
  var sheet = getTargetSheet_();
  if (sheet) {
    var values = sheet.getDataRange().getValues();
    for (var i = 1; i < values.length; i++) {
      if (String(values[i][0]) === room) {
        return parseRoomState_(String(values[i][1] || ''));
      }
    }
    return emptyRoomState_();
  }

  var props = PropertiesService.getScriptProperties();
  var raw = props.getProperty(PROP_KEY_PREFIX + room);
  return parseRoomState_(raw);
}

function saveRoomState_(room, state) {
  var jsonStr = JSON.stringify({
    voters: state.voters,
    checklist: state.checklist,
    calcConfig: state.calcConfig,
    calcUpdatedAt: state.calcUpdatedAt
  });
  var nowIso = new Date().toISOString();

  var sheet = getTargetSheet_();
  if (sheet) {
    var values = sheet.getDataRange().getValues();
    var targetRow = -1;
    for (var i = 1; i < values.length; i++) {
      if (String(values[i][0]) === room) {
        targetRow = i + 1;
        break;
      }
    }
    if (targetRow > 0) {
      sheet.getRange(targetRow, 1, 1, 3).setValues([[room, jsonStr, nowIso]]);
    } else {
      sheet.appendRow([room, jsonStr, nowIso]);
    }
    if (typeof SpreadsheetApp !== 'undefined' && typeof SpreadsheetApp.flush === 'function') {
      SpreadsheetApp.flush();
    }
    return;
  }

  var props = PropertiesService.getScriptProperties();
  props.setProperty(PROP_KEY_PREFIX + room, jsonStr);
}

function jsonOutput_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
