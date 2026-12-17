import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseCsv, parseInput, nameFromGoogleUrl, areaHints, rankCandidates, fallbackQueries, applyListRegion } from '../public/match.js';

test('parseCsv handles quotes, commas and newlines', () => {
  const rows = parseCsv('Title,Note,URL\n"Cafe, Onion","line1\nline2",https://x\n');
  assert.deepEqual(rows, [['Title', 'Note', 'URL'], ['Cafe, Onion', 'line1\nline2', 'https://x']]);
});

test('nameFromGoogleUrl reads place and search URLs', () => {
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/place/London+Bagel+Museum/@37.57,126.98,17z'), 'London Bagel Museum');
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/search/Gwangjang%20Market/data=!4m2'), 'Gwangjang Market');
  assert.equal(nameFromGoogleUrl('https://maps.app.goo.gl/abc'), null);
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/search/37.5,126.9'), null);
});

test('parseInput reads a Takeout CSV and falls back to the URL name', () => {
  const csv = '﻿Title,Note,URL,Tags,Comment\nGyeongbokgung Palace,,https://www.google.com/maps/place/x,,\n,Hongdae,https://www.google.com/maps/place/Ugly+Bakery/@1,2,3z,,\n';
  assert.deepEqual(parseInput(csv), [
    { name: 'Gyeongbokgung Palace', note: '' },
    { name: 'Ugly Bakery', note: 'Hongdae' },
  ]);
});

test('parseInput reads pasted lines and drops duplicates', () => {
  assert.deepEqual(parseInput('Gwangjang Market\n\ngwangjang market\nhttps://www.google.com/maps/place/N+Seoul+Tower/@1,2'), [
    { name: 'Gwangjang Market', note: '' },
    { name: 'N Seoul Tower', note: '', url: 'https://www.google.com/maps/place/N+Seoul+Tower/@1,2' },
  ]);
});

test('areaHints maps English area words to Korean districts', () => {
  assert.deepEqual(areaHints('Starbucks Hongdae'), ['마포구']);
  assert.deepEqual(areaHints('somewhere'), []);
});

const doc = (id, place_name, address_name) => ({ id, place_name, address_name, road_address_name: '', category_name: 'a > b' });

test('rankCandidates prefers the branch in the hinted district', () => {
  const r = rankCandidates({ name: 'Starbucks Hongdae', note: '' }, [
    doc('1', '스타벅스 강남점', '서울 강남구 역삼동'),
    doc('2', '스타벅스 홍대점', '서울 마포구 서교동'),
  ]);
  assert.equal(r.best.id, '2');
  assert.equal(r.confidence, 'high');
  assert.ok(r.best.naverUrl.includes(encodeURIComponent('서울 마포구 스타벅스 홍대점')));
});

test('rankCandidates flags close calls for the user to check', () => {
  const r = rankCandidates({ name: 'Some Cafe', note: '' }, [doc('1', '카페A', '서울 중구'), doc('2', '카페B', '서울 중구')]);
  assert.equal(r.confidence, 'check');
  assert.equal(r.candidates.length, 2);
});

test('rankCandidates reports no match', () => {
  assert.equal(rankCandidates({ name: 'x' }, []).confidence, 'none');
});

test('fallbackQueries drops generic words, then area words, then trims to two words', () => {
  assert.deepEqual(fallbackQueries('Olive Young Myeongdong Flagship'), ['Olive Young Myeongdong', 'Olive Young']);
  assert.deepEqual(fallbackQueries('London Bagel Museum Anguk'), ['London Bagel Museum', 'London Bagel']);
  assert.deepEqual(fallbackQueries('Gwangjang'), []);
});

const sight = (id, place_name, address_name, category_name = '여행 > 관광,명소') => ({ id, place_name, address_name, road_address_name: '', category_name, category_group_code: '' });

test('rankCandidates prefers the sight over a restaurant named after it', () => {
  const r = rankCandidates({ name: 'Lotte World' }, [
    doc('1', '롯데마트 월드타워점', '서울 송파구 신천동 29'),
    doc('2', '롯데월드몰', '서울 송파구 신천동 29'),
    sight('3', '롯데월드 어드벤처', '서울 송파구 잠실동 40-1'),
  ]);
  assert.equal(r.best.name, '롯데월드 어드벤처');
});

test('rankCandidates prefers the place itself over a spot inside it, and trusts that', () => {
  const r = rankCandidates({ name: 'Bulguksa Temple' }, [
    sight('1', '불국사 다보탑', '경북 경주시 진현동 15'),
    sight('2', '불국사', '경북 경주시 진현동 15'),
  ]);
  assert.equal(r.best.name, '불국사');
  const g = rankCandidates({ name: 'Gyeongbokgung Palace' }, [
    sight('1', '경복궁', '서울 종로구 세종로 1-1'), doc('2', '경복궁 주차장', '서울 종로구 세종로 1-1'),
  ]);
  assert.equal(g.confidence, 'high');
});

test('a lone result from a shortened retry needs evidence before it is trusted', () => {
  const r = rankCandidates({ name: 'Hangang Banpo Bridge Moonlight Rainbow Fountain', viaFallback: true }, [doc('1', '팀항공여행사', '대전 유성구 봉명동 1')]);
  assert.equal(r.confidence, 'check');
  const ok = rankCandidates({ name: 'London Bagel Museum Anguk', viaFallback: true }, [doc('1', '런던베이글뮤지엄 안국', '서울 종로구 계동 146')]);
  assert.equal(ok.confidence, 'high');
});

test('applyListRegion prefers a candidate in the region of the rest of the list', () => {
  const p = (name, address) => ({ name, address });
  const seoul = { confidence: 'high', best: p('a', '서울 중구 1'), candidates: [] };
  const amb = { confidence: 'check', best: p('봉은사', '강원특별자치도 원주시 1'), candidates: [p('봉은사', '강원특별자치도 원주시 1'), p('봉은사', '서울 강남구 1')] };
  const out = applyListRegion([seoul, seoul, seoul, amb]);
  assert.equal(out[3].best.address, '서울 강남구 1');
  assert.equal(out[3].confidence, 'check');
});
