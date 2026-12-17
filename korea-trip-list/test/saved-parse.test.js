import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseSavedText, mergeItems, region, toAiTable, toMyMapsCsv } from '../public/saved-parse.js';

// Shapes a copy from the Naver Map PC saved list may take. Built from what the list shows on screen;
// replace with a real paste once one is available.
const SEPARATE_LINES = `천미분식
종합분식
오늘 휴무
·
경기도 이천시 중리동 183-3 1층
운봉산장
육류,고기요리
영업 종료
서울특별시 동작구 노량진동 310-99
서연 양꼬치 양갈비
예약
양꼬치
영업 전
경기도 성남시 분당구 야탑동 386-2 1층`;

const JOINED = `천미분식 종합분식
오늘 휴무 · 경기도 이천시 중리동 183-3 1층
운봉산장 육류,고기요리
영업 종료 · 서울특별시 동작구 노량진동 310-99`;

test('separate lines: name first, category kept, status and badges dropped', () => {
  const { items } = parseSavedText(SEPARATE_LINES);
  assert.deepEqual(items.map(i => [i.title, i.categoryGuess, i.address]), [
    ['천미분식', '종합분식', '경기도 이천시 중리동 183-3 1층'],
    ['운봉산장', '육류,고기요리', '서울특별시 동작구 노량진동 310-99'],
    ['서연 양꼬치 양갈비', '양꼬치', '경기도 성남시 분당구 야탑동 386-2 1층'],
  ]);
});

test('status and address on one line', () => {
  const { items } = parseSavedText(JOINED);
  assert.equal(items.length, 2);
  assert.equal(items[0].title, '천미분식 종합분식');
  assert.equal(items[0].address, '경기도 이천시 중리동 183-3 1층');
  assert.equal(items[1].address, '서울특별시 동작구 노량진동 310-99');
});

test('names that start with a city word are not taken for addresses', () => {
  const { items } = parseSavedText('부산 돼지국밥\n한식\n부산광역시 해운대구 우동 1-1');
  assert.equal(items.length, 1);
  assert.equal(items[0].title, '부산 돼지국밥');
});

test('merging two overlapping pastes keeps one copy of each place', () => {
  const a = parseSavedText(SEPARATE_LINES).items;
  const b = parseSavedText(JOINED.replace('천미분식 종합분식', '천미분식')).items;
  const first = mergeItems([], a);
  const second = mergeItems(first.list, b);
  assert.equal(first.added, 3);
  assert.equal(second.added, 0);
});

test('two different shops in the same building both stay', () => {
  const { items } = parseSavedText('카페 A\n서울특별시 중구 명동 1\n분식 B\n서울특별시 중구 명동 1');
  assert.equal(mergeItems([], items).added, 2);
});

test('outputs: region, AI table and My Maps CSV', () => {
  const { items } = parseSavedText(SEPARATE_LINES);
  assert.equal(region(items[2].address), '경기도 성남시');
  const md = toAiTable('어른들', items);
  assert.ok(md.startsWith('# 내 저장 장소: 어른들 (3곳)'));
  assert.ok(md.includes('| 1 | 천미분식 | 종합분식 | 경기도 이천시 |'));
  const csv = toMyMapsCsv(items);
  assert.equal(csv.split('\n')[0], 'Name,Category,Address');
  assert.ok(csv.includes('"운봉산장","육류,고기요리","서울특별시 동작구 노량진동 310-99"'));
});

// Real text copied on a phone from a Naver Map share link (pages.map.naver.com), 2026-12-17.
import { readFileSync } from 'node:fs';
import { parseHeader, splitDoubledName } from '../public/saved-parse.js';
const SHARE = readFileSync(new URL('./fixtures/naver-share-mobile-2026-12-17.txt', import.meta.url), 'utf8');

test('mobile share page: every place, name/category/address split', () => {
  const { items, skipped } = parseSavedText(SHARE);
  assert.equal(items.length, 20);
  assert.deepEqual(skipped, []);
  assert.deepEqual([items[1].title, items[1].categoryGuess, items[1].address],
    ['야탑 골목족발포차', '족발,보쌈', '경기도 성남시 분당구 야탑동 373-2 101호']);
  assert.deepEqual([items[5].title, items[5].categoryGuess], ['동해막국수', '막국수']);
  assert.equal(items[0].address, '경기도 의왕시 내손동 46-2 1층');
});

test('mobile share page header gives list name and count', () => {
  assert.deepEqual(parseHeader(SHARE), { expected: 364, listName: '아이와 갈만한 식당' });
});

test('splitDoubledName takes the longest repeat', () => {
  assert.deepEqual(splitDoubledName('도도도도카페도도도도카페카페'), { title: '도도도도카페', category: '카페' });
  assert.equal(splitDoubledName('그냥 한 줄'), null);
});

test('mobile share page, 100 places copied in one go', () => {
  const full = readFileSync(new URL('./fixtures/naver-share-mobile-full-2026-12-17.txt', import.meta.url), 'utf8');
  const { items, skipped } = parseSavedText(full);
  assert.equal(items.length, 100);
  assert.deepEqual(skipped, []);
  const gom = items.find(i => i.title === '곰만두'); // no status line before the address
  assert.equal(gom.address, '경기도 의왕시 삼동 115-1');
  // the 20 from the first copy merge without duplicates
  assert.equal(mergeItems(parseSavedText(SHARE).items, items).added, 80);
});
