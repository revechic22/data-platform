// Parse text a user copied from their own Naver Map / KakaoMap saved list (PC web) into places.
// The address is the anchor: every saved place shows one, and its shape is predictable.

const PROVINCES = [
  '서울특별시', '부산광역시', '대구광역시', '인천광역시', '광주광역시', '대전광역시', '울산광역시', '세종특별자치시',
  '경기도', '강원특별자치도', '강원도', '충청북도', '충청남도', '전북특별자치도', '전라북도', '전라남도', '경상북도', '경상남도', '제주특별자치도',
  '서울', '부산', '대구', '인천', '광주', '대전', '울산', '세종', '경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주',
];
// Province + at least one more admin unit, then the rest of the line.
const ADDRESS_RE = new RegExp(
  `(?:^|[\\s·•|,])((?:${PROVINCES.join('|')})\\s+\\S+(?:시|군|구|읍|면|동|로|길|리)(?:\\s+[^\\n]*)?)$`
);

// Words Naver/Kakao put around a place that are not part of its name.
const STATUS = ['오늘 휴무', '영업 종료', '영업 전', '영업 중', '곧 영업 종료', '곧 영업 시작', '브레이크타임', '휴무', '24시간 영업', '정보 없음'];
const NOISE_LINE = /^(예약|쿠폰|톡톡|주문|배달|포장|N\s*Pay|네이버페이|리뷰\s*[\d,]+|방문자\s*리뷰.*|블로그\s*리뷰.*|별점.*|[\d.]+\s*km|사진|메모|편집|공유|길찾기|출발|도착|저장|저장됨|더보기|\d+\/\d+|[·•|]+)$/;

/** Clean one line: drop status words and separators that sit before an address. */
function stripStatus(s) {
  let t = s;
  for (const w of STATUS) t = t.split(w).join(' ');
  return t.replace(/\s*[·•|]\s*/g, ' ').replace(/\s+/g, ' ').trim();
}

/**
 * @param {string} text  what the user pasted
 * @returns {{items: {title:string, address:string, raw:string}[], skipped: string[]}}
 */
export function parseSavedText(text) {
  const lines = (text || '').replace(/\r/g, '').split('\n').map(l => l.replace(/\u00a0/g, ' ').trim()).filter(Boolean);
  const items = [];
  const skipped = [];
  let pending = []; // lines seen since the last address

  for (const line of lines) {
    const m = ADDRESS_RE.exec(line);
    if (m) {
      const address = m[1].replace(/\s+/g, ' ').trim();
      const before = stripStatus(line.slice(0, m.index + (m[0].length - m[1].length)));
      const titleParts = [...pending, before].map(stripStatus).filter(x => x && !NOISE_LINE.test(x));
      if (titleParts.length) {
        // When name and category arrive on separate lines, the name comes first.
        items.push({
          title: titleParts[0],
          categoryGuess: titleParts.slice(1).join(' '),
          address,
          raw: [...pending, line].join(' / '),
        });
      } else {
        skipped.push(line);
      }
      pending = [];
    } else if (!NOISE_LINE.test(line) && stripStatus(line)) {
      pending.push(line);
      if (pending.length > 4) skipped.push(pending.shift()); // stray text that never met an address
    }
  }
  skipped.push(...pending);
  return { items, skipped };
}

/** Key that stays the same when the same place is pasted twice (different chunks, status text). */
export function placeKey(item) {
  return `${(item.title || '').replace(/\s+/g, '')}|${(item.address || '').replace(/\s+/g, '')}`;
}

const squash = s => (s || '').replace(/\s+/g, '');

/** Same place if the address matches and one name starts with the other (a category may be stuck to it). */
export function samePlace(a, b) {
  if (squash(a.address) !== squash(b.address)) return false;
  const x = squash(a.title), y = squash(b.title);
  return x.startsWith(y) || y.startsWith(x);
}

/** Merge new items into an existing list without duplicates. Returns {list, added}. */
export function mergeItems(list, incoming) {
  const out = [...list];
  let added = 0;
  for (const it of incoming) {
    if (!out.some(o => samePlace(o, it))) { out.push(it); added++; }
  }
  return { list: out, added };
}

/** 시/도 + 시/군/구, used for "only places near X" filtering and for the AI table. */
export function region(address) {
  const parts = (address || '').split(' ');
  return parts.slice(0, 2).join(' ');
}

/** Markdown table a person can paste into Claude or another assistant. */
export function toAiTable(listName, items) {
  const esc = s => String(s || '').replace(/\|/g, '/');
  const rows = items.map((it, i) => `| ${i + 1} | ${esc(it.name || it.title)} | ${esc(it.category || it.categoryGuess)} | ${esc(region(it.address))} | ${esc(it.address)} |`);
  return [
    `# 내 저장 장소: ${listName || '목록'} (${items.length}곳)`,
    '',
    '| # | 이름 | 분류 | 지역 | 주소 |',
    '|---|---|---|---|---|',
    ...rows,
  ].join('\n');
}

/** CSV for Google My Maps import ("Name", "Address" columns; Google geocodes the address itself). */
export function toMyMapsCsv(items) {
  const q = s => `"${String(s || '').replace(/"/g, '""')}"`;
  return ['Name,Category,Address', ...items.map(it => [q(it.name || it.title), q(it.category || it.categoryGuess), q(it.address)].join(','))].join('\n');
}
